"""File bytes in, checked candidate record out."""
from datetime import date

from .parser import parse, total_years
from .reader import read_cv
from .schema import PageInfo, ParseResult

LOW_CONFIDENCE = 80


def process(data: bytes, today: date | None = None, clean: bool = True) -> ParseResult:
    pages = read_cv(data, clean)
    lines = [l for p in pages for l in p.lines]
    text = "\n".join(l.text for l in lines)
    c = parse(lines)

    warnings = []
    for p in pages:
        if p.source == "ocr" and (p.confidence or 0) < LOW_CONFIDENCE:
            warnings.append(f"Page {p.number} was hard to read (OCR confidence {p.confidence:.0f}%). Check it against the CV.")
    missing = [label for label, v in [
        ("name", c.first_name and c.last_name), ("email", c.email), ("contact number", c.contact_number),
        ("address", c.address), ("education", c.education), ("work experience", c.experience),
        ("skills", c.technical_skills or c.professional_skills)] if not v]
    if missing:
        warnings.append("Not found: " + ", ".join(missing) + ".")
    if any(not j.title or not j.company for j in c.experience):
        warnings.append("A job is missing its title or company.")
    return ParseResult(
        engine="rules", candidate=c, total_years_experience=total_years(c.experience, today),
        previous_positions=list(dict.fromkeys(j.title for j in c.experience if j.title)),
        pages=[PageInfo(page=p.number, source=p.source, confidence=p.confidence) for p in pages],
        warnings=warnings, raw_text=text)
