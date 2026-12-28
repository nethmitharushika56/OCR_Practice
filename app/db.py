"""SQLite storage for candidate records that a person has checked."""
import json
import os
import sqlite3
from contextlib import closing

from .schema import Candidate

SCHEMA = """
CREATE TABLE IF NOT EXISTS candidates (
  id INTEGER PRIMARY KEY, first_name TEXT, last_name TEXT, email TEXT, contact_number TEXT, address TEXT, town TEXT,
  linkedin TEXT, industry TEXT, summary TEXT, total_years REAL, education TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS jobs (
  id INTEGER PRIMARY KEY, candidate_id INTEGER NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
  title TEXT, company TEXT, start TEXT, "end" TEXT, description TEXT);
CREATE TABLE IF NOT EXISTS skills (
  candidate_id INTEGER NOT NULL REFERENCES candidates(id) ON DELETE CASCADE, name TEXT NOT NULL, kind TEXT NOT NULL);
"""
COLS = ["first_name", "last_name", "email", "contact_number", "address", "town", "linkedin", "industry", "summary"]


def connect() -> sqlite3.Connection:
    db = sqlite3.connect(os.getenv("CV_DB", "candidates.db"))
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(SCHEMA)
    return db


def save(c: Candidate, years: float) -> int:
    with closing(connect()) as db, db:
        cur = db.execute(
            f"INSERT INTO candidates ({', '.join(COLS)}, total_years, education) VALUES ({', '.join('?' * (len(COLS) + 2))})",
            [getattr(c, k) for k in COLS] + [years, json.dumps([e.model_dump() for e in c.education])])
        cid = cur.lastrowid
        db.executemany('INSERT INTO jobs (candidate_id, title, company, start, "end", description) VALUES (?, ?, ?, ?, ?, ?)',
                       [(cid, j.title, j.company, j.start, j.end, j.description) for j in c.experience])
        db.executemany("INSERT INTO skills VALUES (?, ?, ?)",
                       [(cid, s, "technical") for s in c.technical_skills] + [(cid, s, "professional") for s in c.professional_skills])
        return cid


def search(q: str = "") -> list[dict]:
    like = "%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
    with closing(connect()) as db:
        rows = db.execute(
            """SELECT c.id, c.first_name, c.last_name, c.email, c.town, c.industry, c.total_years,
                      (SELECT group_concat(name, ', ') FROM skills WHERE candidate_id = c.id) AS skills
               FROM candidates c
               WHERE coalesce(c.first_name, '') || ' ' || coalesce(c.last_name, '') LIKE ? ESCAPE '\\'
                  OR EXISTS (SELECT 1 FROM skills s WHERE s.candidate_id = c.id AND s.name LIKE ? ESCAPE '\\')
                  OR EXISTS (SELECT 1 FROM jobs j WHERE j.candidate_id = c.id AND j.title LIKE ? ESCAPE '\\')
               ORDER BY c.id DESC LIMIT 200""", (like, like, like)).fetchall()
        return [dict(r) for r in rows]


def delete(cid: int) -> bool:
    with closing(connect()) as db, db:
        return db.execute("DELETE FROM candidates WHERE id = ?", (cid,)).rowcount > 0
