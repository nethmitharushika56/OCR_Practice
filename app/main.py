"""Web service: upload a CV, check what was read, save the candidate."""
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.responses import FileResponse

from . import db
from .parser import total_years
from .pipeline import process
from .reader import ReadError, tesseract_cmd
from .schema import Candidate, ParseResult

MAX_BYTES = 10 * 1024 * 1024
app = FastAPI(title="CV OCR", description="Reads digital and scanned CVs into structured candidate records.")


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(Path(__file__).parent / "static" / "index.html")


@app.get("/api/status")
def status():
    return {"ocr": bool(tesseract_cmd())}


@app.post("/api/cv/parse")
def parse_cv(file: UploadFile) -> ParseResult:
    """Read one CV. Nothing is stored; the file is discarded after reading."""
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "The file is larger than 10 MB.")
    try:
        return process(data)
    except ReadError as e:
        raise HTTPException(422, str(e)) from e


@app.post("/api/candidates", status_code=201)
def save_candidate(candidate: Candidate):
    years = total_years(candidate.experience)
    return {"id": db.save(candidate, years), "total_years_experience": years}


@app.get("/api/candidates")
def list_candidates(q: str = ""):
    return db.search(q)


@app.delete("/api/candidates/{candidate_id}", status_code=204)
def delete_candidate(candidate_id: int):
    if not db.delete(candidate_id):
        raise HTTPException(404, "No such candidate.")
