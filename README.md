# CV reader

Reads digital and scanned CVs (PDF, PNG, JPG, TIFF, WEBP), then shows extracted candidate details for review before saving.

The backend uses Python and FastAPI. PyPDF2 extracts text from digital PDFs. PyMuPDF renders scanned PDF pages, and the Tesseract program runs OCR on those pages and uploaded images. Offline rules find candidate fields. No GPT or vision model is connected.

## Set up

Needs Python 3.12 and [Tesseract](https://tesseract-ocr.github.io/tessdoc/Installation.html) with English installed and available on `PATH`.

Run these commands from the `cv-reader-source` folder. The virtual environment is created beside this `cv-reader` folder:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r .\cv-reader\requirements.txt
```

## Run

From `cv-reader-source`, start the app with:

```powershell
cd .\cv-reader
..\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8010
```

Open <http://localhost:8010> for the page, or <http://localhost:8010/docs> to try the API. Leave the terminal running while using the app. `samples/render.py` writes example CVs to `samples/out`; all are invented people.

## How it works

| File | Job |
| --- | --- |
| `app/reader.py` | PyPDF2 extracts digital PDF text. PyMuPDF renders scanned PDF pages; Tesseract OCR reads scans and uploaded images |
| `app/parser.py` | Finds the fields with rules, offline |
| `app/pipeline.py` | Joins the steps, works out years of experience, adds warnings |
| `app/db.py` | Stores checked candidates in SQLite (`candidates.db`) |
| `app/main.py` | FastAPI service and page |

Pillow and NumPy help clean scanned images before OCR. Tesseract is a separate program, not a Python package.

## API

| Request | Result |
| --- | --- |
| `POST /api/cv/parse` | Reads a CV sent as form field `file`. Stores nothing |
| `POST /api/candidates` | Saves a checked candidate |
| `GET /api/candidates?q=python` | Searches by name, skill or job title |
| `DELETE /api/candidates/{id}` | Deletes a candidate |

## Test

```powershell
..\.venv\Scripts\python.exe -m pytest
..\.venv\Scripts\python.exe evaluate.py final --show
```

`results/final_first_run.txt` holds the scores quoted in the report.

## Limits

- English only. Handwriting is not supported.
- The rules know common CV headings and job titles. Unusual wording or layouts can be missed.
- There is no login. Keep it on your own computer until access control is added.
