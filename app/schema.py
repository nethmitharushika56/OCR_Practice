"""The structured candidate record: the fields listed in the project introduction."""
from typing import Literal, Optional
from pydantic import BaseModel, Field


class Education(BaseModel):
    qualification: Optional[str] = None
    institution: Optional[str] = None
    start: Optional[str] = None
    end: Optional[str] = None


class Experience(BaseModel):
    title: Optional[str] = None
    company: Optional[str] = None
    start: Optional[str] = Field(None, description="YYYY-MM or YYYY")
    end: Optional[str] = Field(None, description="YYYY-MM, YYYY or 'present'")
    description: Optional[str] = None


class Candidate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    contact_number: Optional[str] = None
    address: Optional[str] = None
    town: Optional[str] = None
    linkedin: Optional[str] = None
    industry: Optional[str] = None
    technical_skills: list[str]
    professional_skills: list[str]
    education: list[Education]
    experience: list[Experience]
    summary: Optional[str] = None


class PageInfo(BaseModel):
    page: int
    source: Literal["text", "ocr"]
    confidence: Optional[float] = None  # mean OCR word confidence, 0-100


class ParseResult(BaseModel):
    engine: Literal["rules"]
    candidate: Candidate
    total_years_experience: float
    previous_positions: list[str]
    pages: list[PageInfo]
    warnings: list[str]
    raw_text: str
