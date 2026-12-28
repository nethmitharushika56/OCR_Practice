import io
import sys
from pathlib import Path

import pymupdf
import pytest
from fastapi.testclient import TestClient
from PIL import Image

sys.path.insert(0, str(Path(__file__).parents[1] / "samples"))
from cvs import DEV  # noqa: E402
from render import pdf_bytes, scan  # noqa: E402

from app import reader  # noqa: E402
from app.main import MAX_BYTES, app  # noqa: E402
from app.pipeline import process  # noqa: E402

CV = pdf_bytes(DEV["dev1_classic"])


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("CV_DB", str(tmp_path / "t.db"))
    return TestClient(app)


def post(client, data, name="cv.pdf"):
    return client.post("/api/cv/parse", files={"file": (name, data)})


def test_digital_cv(client):
    r = post(client, CV)
    assert r.status_code == 200
    body = r.json()
    assert body["candidate"]["email"] == "maya.fernando@example.com"
    assert body["pages"] == [{"page": 1, "source": "text", "confidence": None}]
    assert body["previous_positions"] == ["Senior Software Engineer", "Software Engineer"]


def test_scanned_cv_uses_ocr(client):
    body = post(client, scan(CV, "clean")).json()
    assert body["pages"][0]["source"] == "ocr" and body["pages"][0]["confidence"] > 80
    assert body["candidate"]["last_name"] == "Fernando"


def test_bad_files_are_refused(client):
    assert post(client, b"not a cv").status_code == 422
    assert post(client, b"%PDF-1.7 broken").status_code == 422
    assert post(client, b"").status_code == 422
    assert post(client, b"0" * (MAX_BYTES + 1)).status_code == 413
    blank = pymupdf.open()
    blank.new_page()
    assert post(client, blank.tobytes()).status_code == 422
    locked = pymupdf.open(stream=CV, filetype="pdf").tobytes(encryption=pymupdf.PDF_ENCRYPT_AES_256, user_pw="x", owner_pw="y")
    assert "password" in post(client, locked).json()["detail"]
    many = pymupdf.open()
    for _ in range(11):
        many.new_page()
    assert post(client, many.tobytes()).status_code == 422


def test_ocr_timeout_is_a_clear_message(client, monkeypatch):
    monkeypatch.setattr(reader, "OCR_TIMEOUT", 0.01)
    r = post(client, scan(CV, "clean"))
    assert r.status_code == 422 and "too long" in r.json()["detail"]


def test_save_search_delete(client):
    cand = post(client, CV).json()["candidate"]
    cid = client.post("/api/candidates", json=cand).json()["id"]
    assert [c["id"] for c in client.get("/api/candidates", params={"q": "postgres"}).json()] == [cid]
    assert client.get("/api/candidates", params={"q": "%"}).json() == []  # a wildcard is plain text
    assert client.get("/api/candidates", params={"q": "' OR 1=1 --"}).json() == []
    assert client.delete(f"/api/candidates/{cid}").status_code == 204
    assert client.delete(f"/api/candidates/{cid}").status_code == 404
    assert client.get("/api/candidates").json() == []


