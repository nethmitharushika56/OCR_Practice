"""Turn a CV file (PDF or image) into ordered text lines.

Each PDF page uses its own text layer when it has one; otherwise the page is
rendered to an image, cleaned up and read with Tesseract OCR.
"""
import csv
import io
import os
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

import numpy as np
import pymupdf
from PyPDF2 import PdfReader
from PIL import Image, ImageFilter, ImageOps

MAX_PAGES = 10
OCR_DPI = 300
OCR_TIMEOUT = 40  # seconds per page
MIN_TEXT_CHARS = 60
DATE_LIKE = re.compile(r"^\W*(?:[A-Za-z]{3,9}\.?\s+)?(?:\d{1,2}/)?(?:19|20)\d\d\b")


class ReadError(ValueError):
    """The file cannot be read; the message is safe to show to the user."""


@dataclass
class Line:
    text: str
    x0: float
    y0: float
    x1: float
    y1: float
    size: float
    page: int = 1


@dataclass
class Page:
    number: int
    source: str
    lines: list[Line]
    confidence: float | None = None


def tesseract_cmd() -> str | None:
    default = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    return os.getenv("TESSERACT_CMD") or shutil.which("tesseract") or (default if os.path.exists(default) else None)


# ---------- image clean-up ----------

def skew_angle(img: Image.Image, limit: float = 6.0) -> float:
    """Angle that makes text rows sharpest (projection-profile method)."""
    small = img.copy()
    small.thumbnail((900, 900))
    dx, dy = small.width // 20, small.height // 20  # page edges and shadows mislead the measure
    small = small.crop((dx, dy, small.width - dx, small.height - dy))
    ink = Image.fromarray(((np.asarray(small) < 140) * 255).astype("uint8"))

    def score(angle):
        rows = np.asarray(ink.rotate(angle, fillcolor=0), dtype=float).sum(axis=1)
        return ((rows[1:] - rows[:-1]) ** 2).sum()

    coarse = max(np.arange(-limit, limit + 0.1, 1.0), key=score)
    return float(max(np.arange(coarse - 0.8, coarse + 0.81, 0.2), key=score))


def clean_image(img: Image.Image) -> Image.Image:
    """Grey, even lighting, light de-noise, straighten, white border."""
    grey = ImageOps.exif_transpose(img).convert("L")
    if max(grey.size) < 2000:  # low resolution: Tesseract wants roughly 300 DPI
        k = 3000 / max(grey.size)
        grey = grey.resize((int(grey.width * k), int(grey.height * k)), Image.LANCZOS)
    # Turn light-on-dark design panels into dark-on-light text. A panel is an area where most
    # pixels are dark; ordinary text, even dense text in shadow, is mostly background.
    tiny = grey.resize((max(1, grey.width // 8), max(1, grey.height // 8)), Image.BOX)
    dark = Image.fromarray(((np.asarray(tiny) < 80) * 255).astype("uint8"))
    mask = dark.filter(ImageFilter.BoxBlur(10)).point(lambda v: 255 if v > 128 else 0)
    mask = mask.filter(ImageFilter.MinFilter(25)).filter(ImageFilter.MaxFilter(25))
    if np.asarray(mask).mean() > 5:
        full = lambda m: np.asarray(m.resize(grey.size, Image.NEAREST)) > 0
        px = np.asarray(grey)
        px = np.where(full(mask), 255 - px, px)
        px[full(mask.filter(ImageFilter.MaxFilter(5))) & ~full(mask.filter(ImageFilter.MinFilter(5)))] = 255 - int(np.asarray(tiny).min())
        grey = Image.fromarray(px.astype("uint8"))
    # Divide by the local background (a median, so page edges stay sharp) to remove shadows and uneven light.
    tiny = grey.resize((max(1, grey.width // 8), max(1, grey.height // 8)))
    back = tiny.filter(ImageFilter.MedianFilter(31)).filter(ImageFilter.GaussianBlur(3)).resize(grey.size)
    a, b = np.asarray(grey, dtype=np.float32), np.asarray(back, dtype=np.float32)
    out = Image.fromarray(np.clip(a / np.maximum(b, 40) * 255, 0, 255).astype("uint8"))
    cx, cy = out.width // 2, out.height // 2
    sample = out.crop((max(0, cx - 500), max(0, cy - 500), cx + 500, cy + 500))
    noise = float(np.abs(np.asarray(sample, np.float32) - np.asarray(sample.filter(ImageFilter.MedianFilter(3)), np.float32)).mean())
    if noise > 3:
        out = out.filter(ImageFilter.MedianFilter(3))
    out = ImageOps.autocontrast(out, cutoff=1)
    angle = skew_angle(out)
    if abs(angle) >= 0.4:
        out = out.rotate(angle, resample=Image.BICUBIC, expand=True, fillcolor=255)
    return ImageOps.expand(out, border=20, fill=255)


# ---------- OCR ----------

def _tesseract(img: Image.Image, *args: str) -> str:
    cmd = tesseract_cmd()
    if not cmd:
        raise ReadError("This CV is scanned and needs Tesseract OCR, which is not installed.")
    buf = io.BytesIO()
    img.save(buf, "PNG", compress_level=1)
    env = {**os.environ, "OMP_THREAD_LIMIT": "1"}
    try:
        p = subprocess.run([cmd, "stdin", "stdout", "--dpi", "300", *args],
                           input=buf.getvalue(), capture_output=True, env=env, timeout=OCR_TIMEOUT)
    except subprocess.TimeoutExpired as e:
        raise ReadError("This page took too long to read. Try a clearer scan.") from e
    if p.returncode:
        raise ReadError("OCR failed on this page.")
    return p.stdout.decode("utf-8", "replace")


def ocr_lines(img: Image.Image) -> tuple[list[Line], float]:
    rows = csv.DictReader(io.StringIO(_tesseract(img, "--psm", "3", "-l", "eng", "tsv")),
                          delimiter="\t", quoting=csv.QUOTE_NONE)
    groups: dict[tuple, list[dict]] = {}
    confs: list[float] = []
    for r in rows:
        if r["level"] != "5" or not (r["text"] or "").strip():
            continue
        conf = float(r["conf"])
        if conf < 15:  # specks and decoration read as characters
            continue
        confs += [conf] * len(r["text"].strip())
        groups.setdefault((r["block_num"], r["par_num"], r["line_num"]), []).append(r)
    lines = []
    for words in groups.values():
        x0 = min(int(w["left"]) for w in words)
        y0 = min(int(w["top"]) for w in words)
        x1 = max(int(w["left"]) + int(w["width"]) for w in words)
        y1 = max(int(w["top"]) + int(w["height"]) for w in words)
        size = float(np.median([int(w["height"]) for w in words]))
        lines.append(Line(" ".join(w["text"].strip() for w in words), x0, y0, x1, y1, size))
    return lines, (sum(confs) / len(confs) if confs else 0.0)


def ocr_image(img: Image.Image, clean: bool = True) -> tuple[list[Line], float, Image.Image]:
    work = clean_image(img) if clean else img.convert("L")
    lines, conf = ocr_lines(work)
    if clean and conf < 70:  # maybe sideways or upside down
        try:
            m = re.search(r"Rotate: (\d+)", _tesseract(work, "--psm", "0"))
        except ReadError:
            m = None
        if m and m.group(1) != "0":
            turned = clean_image(work.rotate(-int(m.group(1)), expand=True, fillcolor=255))
            lines2, conf2 = ocr_lines(turned)
            if conf2 > conf:
                lines, conf, work = lines2, conf2, turned
    return lines, conf, work


# ---------- reading order ----------

def _join_rows(lines: list[Line]) -> list[Line]:
    """Join pieces that sit on the same row (a job title and its right-aligned dates)."""
    rows: list[list[Line]] = []
    for ln in sorted(lines, key=lambda l: (l.y0 + l.y1) / 2):
        mid = (ln.y0 + ln.y1) / 2
        if rows and rows[-1][0].y0 < mid < rows[-1][0].y1 and all(ln.x0 >= o.x1 or ln.x1 <= o.x0 for o in rows[-1]):
            rows[-1].append(ln)
        else:
            rows.append([ln])
    out = []
    for row in rows:
        row.sort(key=lambda l: l.x0)
        out.append(Line("  |  ".join(l.text for l in row), row[0].x0, min(l.y0 for l in row),
                        row[-1].x1, max(l.y1 for l in row), max(l.size for l in row)))
    return out


def order_lines(lines: list[Line], width: float) -> list[Line]:
    """Reading order for one- and two-column pages."""
    best = None
    for x in np.arange(0.22, 0.79, 0.01) * width:
        left = [l for l in lines if l.x1 <= x]
        right = [l for l in lines if l.x0 >= x]
        cross = len(lines) - len(left) - len(right)
        if len(left) < 6 or len(right) < 6 or cross > 0.15 * len(lines):
            continue
        if any(sum(bool(DATE_LIKE.match(l.text)) for l in side) > 0.5 * len(side) for side in (left, right)):
            continue  # a column of dates, not a column of text
        if best is None or cross < best[0]:
            best = (cross, x)
    if best is None:
        return _join_rows(lines)
    x, out, left, right = best[1], [], [], []

    def flush():
        out.extend(_join_rows(left) + _join_rows(right))
        left.clear()
        right.clear()

    for ln in sorted(lines, key=lambda l: l.y0):
        if ln.x1 <= x:
            left.append(ln)
        elif ln.x0 >= x:
            right.append(ln)
        else:
            flush()
            out.append(ln)
    flush()
    return out


# ---------- files ----------

def _pdf_text_lines(text: str) -> list[Line]:
    """Build ordered text lines from PyPDF2's extraction of a digital PDF page."""
    return [Line(row.strip(), 0, i * 12, 500, i * 12 + 12, 12)
            for i, row in enumerate(text.splitlines()) if row.strip()]


def _usable(lines: list[Line]) -> bool:
    """False when a page has no real text layer, or only a garbled one."""
    text = "".join(l.text for l in lines).replace(" ", "")
    if len(text) < MIN_TEXT_CHARS:
        return False
    return sum(c.isalnum() or c in ".,;:@/-+()&'|" for c in text) / len(text) > 0.8


def _ocr_page(number: int, img: Image.Image, clean: bool) -> Page:
    lines, conf, work = ocr_image(img, clean)
    return Page(number, "ocr", order_lines(lines, work.width), round(conf, 1))


def read_cv(data: bytes, clean: bool = True) -> list[Page]:
    if data[:5] == b"%PDF-" or b"%PDF-" in data[:1024]:
        try:
            pdf = PdfReader(io.BytesIO(data), strict=False)
            if pdf.is_encrypted:
                raise ReadError("This PDF is password protected.")
            if not 0 < len(pdf.pages) <= MAX_PAGES:
                raise ReadError(f"A CV must have between 1 and {MAX_PAGES} pages.")
            text_pages = [_pdf_text_lines(page.extract_text() or "") for page in pdf.pages]
            doc = pymupdf.open(stream=data, filetype="pdf")
        except ReadError:
            raise
        except Exception as e:
            raise ReadError("This PDF is damaged and cannot be opened.") from e
        with doc:
            if doc.needs_pass:
                raise ReadError("This PDF is password protected.")
            pages, scans = [], []
            for i, page in enumerate(doc, 1):
                lines = text_pages[i - 1]
                if _usable(lines):
                    pages.append(Page(i, "text", lines))
                else:
                    pix = page.get_pixmap(dpi=OCR_DPI, colorspace=pymupdf.csGRAY)
                    scans.append((i, Image.frombytes("L", (pix.width, pix.height), pix.samples)))
    else:
        try:
            img = Image.open(io.BytesIO(data))
            if img.format not in {"PNG", "JPEG", "TIFF", "WEBP"}:
                raise ReadError("Upload a PDF, PNG, JPG, TIFF or WEBP file.")
            img.load()
        except ReadError:
            raise
        except Exception as e:
            raise ReadError("Upload a PDF, PNG, JPG, TIFF or WEBP file.") from e
        pages, scans = [], [(1, img)]
    if scans:
        with ThreadPoolExecutor(min(4, len(scans))) as pool:
            pages += pool.map(lambda s: _ocr_page(s[0], s[1], clean), scans)
    pages.sort(key=lambda p: p.number)
    for p in pages:
        for ln in p.lines:
            ln.page = p.number
    if not any(p.lines for p in pages):
        raise ReadError("No text could be found in this file.")
    return pages
