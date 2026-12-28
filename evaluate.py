"""Score the offline engine against the invented CVs.

  python evaluate.py dev|holdout|final [--show] [--no-clean] [--kinds=phone,noisy]
"""
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from difflib import SequenceMatcher
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "samples"))
from cvs import DEV, FINAL, HOLDOUT  # noqa: E402
from render import KINDS, pdf_bytes, scan  # noqa: E402

from app.pipeline import process  # noqa: E402

TODAY = date(2026, 12, 28)
FIELDS = ["name", "email", "phone", "address", "town", "linkedin", "titles", "companies", "years",
          "quals", "schools", "skills", "industry"]


def same(a, b, level=0.9):
    return SequenceMatcher(None, (a or "").lower().strip(" ."), (b or "").lower().strip(" .")).ratio() >= level


def f1(got, want):
    left, hit = list(got), 0
    for w in want:
        if m := next((g for g in left if same(g, w)), None):
            left.remove(m)
            hit += 1
    return 2 * hit / (len(got) + len(want)) if got or want else 1.0


def score(r, t):
    c = r.candidate
    digits = lambda s: re.sub(r"\D", "", s or "")
    exact = lambda a, b: float((a or "").lower() == (b or "").lower())
    return dict(
        name=exact(f"{c.first_name} {c.last_name}", t["name"]), email=exact(c.email, t["email"]),
        phone=float(digits(c.contact_number) == digits(t["phone"])), address=float(same(c.address, t["address"])),
        town=exact(c.town, t["town"]), linkedin=exact(c.linkedin, t["linkedin"]),
        titles=f1([j.title for j in c.experience if j.title], t["titles"]),
        companies=f1([j.company for j in c.experience if j.company], t["companies"]),
        years=float(abs(r.total_years_experience - t["years"]) <= 0.5),
        quals=f1([e.qualification for e in c.education if e.qualification], t["quals"]),
        schools=f1([e.institution for e in c.education if e.institution], t["schools"]),
        skills=f1(c.technical_skills + c.professional_skills, t["skills"]), industry=exact(c.industry, t["industry"]))


def run(job):
    name, cv, kind, clean = job
    data = pdf_bytes(cv)
    if kind != "digital":
        data = scan(data, kind)
    t0 = time.perf_counter()
    try:
        r = process(data, today=TODAY, clean=clean)
        return name, kind, score(r, cv["truth"]), time.perf_counter() - t0, r
    except ValueError as e:
        return name, kind, dict.fromkeys(FIELDS, 0.0), time.perf_counter() - t0, str(e)


def main():
    which, show, clean = sys.argv[1], "--show" in sys.argv, "--no-clean" not in sys.argv
    cvs = {"dev": DEV, "holdout": HOLDOUT, "final": FINAL}[which]
    only = next((a[8:].split(",") for a in sys.argv if a.startswith("--kinds=")), None)
    kinds = only or ["digital"] + KINDS
    jobs = [(n, cv, k, clean) for n, cv in cvs.items() for k in kinds]
    with ThreadPoolExecutor(5) as pool:
        results = list(pool.map(run, jobs))
    mean = lambda xs: sum(xs) / len(xs)
    table = {k: {f: mean([s[f] for _, kk, s, _, _ in results if kk == k]) for f in FIELDS} for k in kinds}
    print(f"{which}, image clean-up {'on' if clean else 'off'}, {len(cvs)} CVs")
    print(f"{'':10}" + "".join(f"{f[:8]:>9}" for f in FIELDS) + f"{'ALL':>8}{'sec':>7}")
    for k in kinds:
        secs = mean([t for _, kk, _, t, _ in results if kk == k])
        print(f"{k:10}" + "".join(f"{table[k][f]:9.0%}" for f in FIELDS) + f"{mean(table[k].values()):8.1%}{secs:7.2f}")
    if show:
        for n, k, s, _, r in results:
            bad = [f for f in FIELDS if s[f] < 1]
            if bad and not isinstance(r, str):
                c = r.candidate
                got = dict(name=(c.first_name, c.last_name), email=c.email, phone=c.contact_number, address=c.address, town=c.town,
                           linkedin=c.linkedin, titles=[j.title for j in c.experience], companies=[j.company for j in c.experience],
                           years=r.total_years_experience, quals=[e.qualification for e in c.education],
                           schools=[e.institution for e in c.education], skills=c.technical_skills + c.professional_skills, industry=c.industry)
                print(n, k, {f: got[f] for f in bad})
            elif isinstance(r, str):
                print(n, k, "ERROR", r)
    if only:
        return  # a partial run does not replace the saved results
    out = Path("results")
    out.mkdir(exist_ok=True)
    tag = f"{which}{'' if clean else '_no_clean'}"
    (out / f"{tag}.json").write_text(json.dumps({k: {**{f: round(v, 3) for f, v in table[k].items()}, "all": round(mean(table[k].values()), 3)} for k in kinds}, indent=1))


if __name__ == "__main__":
    main()
