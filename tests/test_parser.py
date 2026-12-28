from datetime import date

import pytest

from app.parser import EMAIL, find_phone, heading, parse, parse_point, total_years, town_of
from app.reader import Line
from app.schema import Experience

TODAY = date(2026, 12, 28)


def lines(text):
    return [Line(t, 50, i * 15, 50 + 5 * len(t), i * 15 + 11, 11) for i, t in enumerate(text.strip().split("\n"))]


def job(start, end):
    return Experience(start=start, end=end)


@pytest.mark.parametrize("jobs, years", [
    ([job("2020-01", "2020-12")], 1.0),
    ([job("2020-01", "2021-12"), job("2021-01", "2022-12")], 3.0),  # overlap counted once
    ([job("2018", "2020")], 2.0),
    ([job("2026-01", "present")], 1.0),
    ([job("2025-01", "2030-01")], 2.0),  # a future end date stops at today
    ([job("2022-01", "2020-01")], 0.0),
    ([job(None, None)], 0.0),
])
def test_total_years(jobs, years):
    assert total_years(jobs, TODAY) == years


@pytest.mark.parametrize("raw, want", [("March 2021", "2021-03"), ("04/2019", "2019-04"), ("2017", "2017"), ("Current", "present")])
def test_dates(raw, want):
    assert parse_point(raw) == want


@pytest.mark.parametrize("raw, want", [
    ("Email: a.b@example.com", "a.b@example.com"), ("amina. yusuf @example. com", "amina.yusuf@example.com")])
def test_email_with_ocr_spaces(raw, want):
    assert EMAIL.search(raw).group().replace(" ", "") == want


def test_phone_is_not_a_date_range():
    assert find_phone("2015 - 2019") is None
    assert find_phone("Tel: 01632 960 733") == "01632 960 733"


def test_heading():
    assert heading("WORK EXPERIENCE:") == "experience"
    assert heading("S K I L L S") == "skills"
    assert heading("Work Experlence") == "experience"  # an OCR slip
    assert heading("Built skills reports for the team") is None


@pytest.mark.parametrize("address, town", [("8 Mill Lane, Leeds, LS1 4AB", "Leeds"), ("Sliema, Malta", "Sliema"), ("Portland, OR", "Portland")])
def test_town(address, town):
    assert town_of(address) == town


def test_empty_cv_does_not_crash():
    c = parse(lines("hello"))
    assert c.email is None and c.experience == [] and c.education == []


@pytest.mark.parametrize("full, first, last", [
    ("WEI LING TAN", "Wei Ling", "Tan"), ("Grace van der Merwe", "Grace", "van der Merwe"), ("Dr Maya Fernando", "Maya", "Fernando")])
def test_names_keep_every_part(full, first, last):
    c = parse(lines(f"{full}\nwork@example.com"))
    assert (c.first_name, c.last_name) == (first, last)


def test_wrapped_postcode_is_kept():
    c = parse(lines("Liam Osborne\nCONTACT\nAddress: 8 Mill Lane, Leeds, LS1\n4AB\nliam@example.com"))
    assert c.address == "8 Mill Lane, Leeds, LS1 4AB" and c.town == "Leeds"
