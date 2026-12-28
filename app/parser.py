"""Offline extraction: find the candidate's details with rules, no AI service."""
import re
from datetime import date
from difflib import SequenceMatcher

from .reader import Line
from .schema import Candidate, Education, Experience

HEADINGS = {
    "summary": ["summary", "profile", "professional summary", "personal profile", "personal statement", "about me",
                "career objective", "objective", "professional profile", "career summary", "executive summary", "about"],
    "experience": ["experience", "work experience", "employment", "employment history", "work history",
                   "professional experience", "career history", "relevant experience", "employment experience"],
    "education": ["education", "education and training", "academic background", "qualifications", "academic history",
                  "education and qualifications", "academic qualifications", "educational background"],
    "skills": ["skills", "technical skills", "key skills", "core skills", "core competencies", "skills and tools",
               "professional skills", "soft skills", "skills and expertise", "areas of expertise", "competencies", "it skills"],
    "contact": ["contact", "contact details", "contact information", "personal details", "personal information", "details"],
    "other": ["references", "referees", "languages", "interests", "hobbies", "hobbies and interests", "certifications",
              "certificates", "awards", "projects", "publications", "volunteering", "volunteer experience", "achievements",
              "training", "courses", "memberships", "licences", "additional information", "interests and hobbies"],
}
HEADING_OF = {h: k for k, hs in HEADINGS.items() for h in hs}

TITLE_WORDS = set("""engineer developer manager assistant analyst administrator accountant nurse teacher lecturer tutor
consultant officer director supervisor coordinator specialist technician designer executive representative associate intern
trainee chef cook waiter waitress receptionist driver clerk secretary architect scientist researcher recruiter auditor
bookkeeper cashier agent advisor adviser lead head programmer tester writer editor electrician plumber carpenter mechanic
operator controller planner buyer partner paralegal solicitor lawyer pharmacist therapist carer barista bartender
housekeeper apprentice foreman surveyor instructor trainer practitioner matron dealer strategist owner founder president
volunteer porter merchandiser salesperson sister midwife doctor physician dentist""".split())
COMPANY_WORDS = set("""ltd limited plc inc llc gmbh group company co corporation corp hospital university school college bank
hotel clinic agency solutions services systems technologies partners council trust restaurant studio labs consulting
industries holdings academy institute foundation logistics store stores centre center""".split())
QUAL = re.compile(r"\b(b\.?\s?sc|m\.?\s?sc|b\.?a|m\.?a|b\.?eng|m\.?eng|b\.?\s?tech|m\.?\s?tech|bca|mca|bba|mphil|b\.?com|b\.?ed|m\.?ed|mba|llb|llm|ph\.?\s?d|hnd|hnc|btec|"
                  r"bachelor'?s?|master'?s?|doctorate|diploma|certificate|degree|a[- ]levels?|o[- ]levels?|gcses?|nvq|pgce|"
                  r"high school|foundation course|postgraduate|acca|aat)\b", re.I)
INSTITUTE = re.compile(r"\b(university|college|school|institute|academy|polytechnic|universit\w+|sixth form|mcast|conservatoire)\b", re.I)

MONTHS = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}
_MON = r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sept?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
_POINT = rf"(?:{_MON}\.?,?\s*['’]?(?:19|20)\d\d|(?:0?[1-9]|1[0-2])\s?[/.]\s?(?:19|20)\d\d|(?:19|20)\d\d)"
_NOW = r"(?:present|current(?:ly)?|now|ongoing|to date|date|today)"
RANGE = re.compile(rf"\(?\b({_POINT})\s*(?:-|–|—|―|~|to|until|till)+\s*({_POINT}|{_NOW})\b\)?", re.I)
SINCE = re.compile(rf"\(?\b(?:since|from)\s+({_POINT})\b\)?", re.I)

# OCR sometimes puts a space after a dot or around the @.
EMAIL = re.compile(r"(?:(?<![\w.])[a-z0-9]+\.\s(?=[a-z0-9.+-]+\s?@))?[\w.+-]+\s?@\s?[\w-]+(?:\.\s?[a-z][\w-]+)+")
LINKEDIN = re.compile(r"(?:https?://)?(?:[a-z]{2,3}\.)?l[il1]nked[il1]n\.com/ ?(?:in|pub)/ ?[\w%-]+/?", re.I)
PHONE = re.compile(r"(?<![\w/])(?:\+|00)?\(?\d[\d\s().-]{6,18}\d(?!\w)")
BULLET = re.compile(r"^\s*(?:[•●▪◦‣■□►»«*¢°·○]|[-–—](?=\s)|[eo](?=\s+[A-Z]))\s*")
LABEL = r"(?:home |postal |current )?address|location|residence"

SOFT_TERMS = ["communication", "teamwork", "team work", "leadership", "problem solving", "problem-solving", "time management",
              "organisation", "organization", "adaptability", "creativity", "negotiation", "presentation", "customer service",
              "attention to detail", "critical thinking", "multitasking", "mentoring", "collaboration", "coaching", "planning",
              "decision making", "empathy", "conflict resolution", "stakeholder management", "public speaking",
              "people management", "interpersonal", "flexibility", "patient care", "classroom management", "team player"]
TECH_TERMS = ["Python", "Java", "JavaScript", "TypeScript", "C#", "C++", "PHP", "SQL", "MySQL", "PostgreSQL", "MongoDB",
              "React", "Angular", "Node.js", "Django", "FastAPI", "Docker", "Kubernetes", "AWS", "Azure", "Git", "Linux",
              "Excel", "Power BI", "Tableau", "SAP", "Sage", "QuickBooks", "Xero", "AutoCAD", "Photoshop", "Illustrator",
              "Figma", "Salesforce", "HubSpot", "Google Analytics", "SEO", "Machine Learning", "Microsoft Office"]

INDUSTRIES = {
    "Information Technology": "software developer programmer python java javascript cloud devops database web it api backend frontend data",
    "Finance and Accounting": "accountant accounting audit auditor finance financial tax payroll ledger bookkeeping bookkeeper bank banking invoices vat",
    "Healthcare": "nurse nursing patient patients clinical hospital ward medical healthcare carer pharmacist midwife",
    "Education": "teacher teaching school pupils students classroom curriculum lecturer tutor lesson lessons",
    "Hospitality and Tourism": "hotel chef kitchen restaurant guest guests waiter bar barista hospitality food tourism menu",
    "Retail and Sales": "sales retail store cashier merchandising shop stock buyer revenue customers",
    "Construction and Engineering": "construction site civil structural electrician plumber autocad surveyor building mechanical contractor",
    "Marketing and Media": "marketing brand seo campaign campaigns social content media advertising copywriter",
    "Human Resources": "recruitment recruiter hr onboarding talent payroll hiring interviews",
    "Logistics and Transport": "logistics warehouse driver transport delivery forklift supply freight fleet",
    "Legal": "legal solicitor lawyer paralegal litigation contracts law",
}


def words(s: str) -> list[str]:
    return re.findall(r"[a-zA-Z][\w+#'.]*", s)


def ratio(a: str, b: str) -> float:
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def heading(text: str) -> str | None:
    t = BULLET.sub("", text).strip(" :|_-–—.").strip()
    if re.fullmatch(r"(?:\w ){3,}\w", t):  # S K I L L S
        t = t.replace(" ", "")
    t = re.sub(r"\s+", " ", t.lower().replace("&", "and"))
    if not t or len(t) > 36 or any(c.isdigit() for c in t):
        return None
    if t in HEADING_OF:
        return HEADING_OF[t]
    close = max(HEADING_OF, key=lambda h: ratio(h, t))
    return HEADING_OF[close] if len(t) > 5 and ratio(close, t) >= 0.9 else None


def split_sections(lines: list[Line]) -> dict[str, list[Line]]:
    out: dict[str, list[Line]] = {"header": []}
    current = "header"
    for ln in lines:
        if kind := heading(ln.text):
            current = kind
            out.setdefault(current, [])
            continue
        m = re.match(r"^\W*([A-Za-z &]{4,28}):\s*(\S.*)$", ln.text)  # "Skills: Python, SQL" on one line
        if m and heading(m.group(1)) in ("skills", "other", "summary") and current != "skills":
            kind = heading(m.group(1))
            out.setdefault(kind, []).append(Line(m.group(2), ln.x0, ln.y0, ln.x1, ln.y1, ln.size, ln.page))
            if kind != "summary":
                continue
            current = kind
            continue
        out[current].append(ln)
    return out


# ---------- dates ----------

def parse_point(s: str) -> str:
    s = s.lower().strip()
    if re.fullmatch(_NOW, s):
        return "present"
    year = re.search(r"(?:19|20)\d\d", s).group()
    if m := re.match(r"([a-z]{3})", s):
        return f"{year}-{MONTHS[m.group(1)]:02d}"
    if m := re.match(r"(\d{1,2})\s?[/.]", s):
        return f"{year}-{int(m.group(1)):02d}"
    return year


def total_years(jobs: list[Experience], today: date | None = None) -> float:
    """Years worked, counting overlapping jobs once."""
    today = today or date.today()
    now = today.year * 12 + today.month - 1
    spans = []
    for j in jobs:
        if not j.start or not re.match(r"\d{4}", j.start):
            continue
        y, _, m = j.start.partition("-")
        start = int(y) * 12 + (int(m) - 1 if m else 0)
        if (j.end or "").lower() == "present":
            end = now + 1
        elif j.end and re.match(r"\d{4}", j.end):
            y, _, m = j.end.partition("-")
            end = int(y) * 12 + (int(m) if m else 0)
            if not m and end <= start:  # "2019 - 2019"
                end = start + 6
        else:
            continue
        end = min(end, now + 1)
        if end > start:
            spans.append((start, end))
    months, reach = 0, 0
    for start, end in sorted(spans):
        months += max(0, end - max(start, reach))
        reach = max(reach, end)
    return round(months / 12, 1)


# ---------- personal details ----------

def find_name(lines: list[Line], email: str | None) -> tuple[str | None, str | None]:
    for ln in lines[:15]:
        if m := re.match(r"^\s*(?:full )?name\s*[:|]+\s*([A-Za-z][\w'’. -]+)", ln.text, re.I):
            return _split_name(m.group(1))
    first_page = [l for l in lines if l.page == 1]
    best, best_score = None, 0.0
    big = max((l.size for l in first_page), default=1)
    for i, ln in enumerate(first_page):
        for piece in ln.text.split("|"):
            t = re.sub(r"^(?:curriculum vitae|resume|résumé|cv)\s*(?:of|[-–—:])*\s*", "", piece.strip(), flags=re.I)
            w = t.split()
            if not 2 <= len(w) <= 5 or re.search(r"[\d@:/]", t) or heading(t):
                continue
            if not all(re.fullmatch(r"[^\W\d_][\w'’.-]*", x) for x in w) or not all(x[0].isupper() for x in w if len(x) > 3):
                continue
            low = {x.lower().strip(".") for x in w}
            if low & TITLE_WORDS or low & COMPANY_WORDS or {"curriculum", "vitae"} & low:
                continue
            score = ln.size / big + max(0, 0.4 - 0.04 * i)
            if email and any(len(x) > 2 and x.lower() in email.split("@")[0].lower() for x in w):
                score += 0.5
            if score > best_score:
                best, best_score = t, score
    return _split_name(best) if best else (None, None)


def _split_name(name: str) -> tuple[str | None, str | None]:
    w = [x for x in name.strip(" .,").split() if x.lower().strip(".") not in {"mr", "mrs", "ms", "miss", "dr"}]
    w = [x.title() if x.isupper() and len(x) > 2 else x for x in w]
    if not w:
        return None, None
    cut = 1
    for i in range(1, len(w)):  # keep "de", "van", "Mc" style surnames whole
        if w[i].lower() in {"de", "van", "von", "der", "da", "di", "el", "al", "bin", "la", "le"}:
            cut = i
            break
    else:
        cut = max(1, len(w) - 1)
    return " ".join(w[:cut]), " ".join(w[cut:]) or None


def find_phone(text: str) -> str | None:
    best = None
    for m in PHONE.finditer(text):
        raw = m.group().strip()
        digits = re.sub(r"\D", "", raw)
        if not 7 <= len(digits) <= 15 or RANGE.search(raw) or re.fullmatch(r"(?:19|20)\d\d\D+(?:19|20)\d\d", raw):
            continue
        before = text[max(0, m.start() - 14):m.start()].lower()
        score = 2 * bool(re.search(r"tel|phone|mob|contact|cell|\b[tmp]\W*$", before)) + raw.startswith(("+", "00")) + (len(digits) >= 9)
        if best is None or score > best[0]:
            best = (score, re.sub(r"\s+", " ", raw))
    return best[1] if best else None


def find_address(lines: list[Line]) -> tuple[str | None, str | None]:
    found = None
    for i, ln in enumerate(lines):
        if m := re.match(rf"^\W*(?:{LABEL})\s*[:|]*\s*(.*)$", ln.text, re.I):
            found = m.group(1).strip() or (lines[i + 1].text if i + 1 < len(lines) else "")
            following = lines[i + 1].text if m.group(1).strip() and i + 1 < len(lines) else ""
            # The address wrapped: it ended on a comma, or the next line is the rest of a postcode.
            if following and (found.endswith(",") or re.fullmatch(r"(?:[A-Z]{1,3}[ -]?)?\d[\dA-Z ]{1,7}", following.strip())):
                found += " " + following.strip()
            break
    if not found:
        for i, ln in enumerate(lines):
            for piece in re.split(r"\s*[|•·]\s*", ln.text):
                if EMAIL.search(piece) or "linkedin" in piece.lower() or "www." in piece or RANGE.search(piece):
                    continue
                parts = [p for p in piece.split(",") if p.strip()]
                if 2 <= len(parts) <= 6 and len(piece) < 110 and not piece.rstrip().endswith(".") \
                        and all(p.strip()[:1].isupper() or p.strip()[:1].isdigit() for p in parts) \
                        and not ({w.lower() for w in words(piece)} & TITLE_WORDS):
                    found = piece.strip()
                    if piece.rstrip().endswith(",") and i + 1 < len(lines):
                        found += " " + lines[i + 1].text
                    break
            if found:
                break
    if not found:
        return None, None
    found = re.split(r"\s*\|\s*", found)[0].strip(" ,")
    return found, town_of(found)


COUNTRIES = {"uk", "united kingdom", "england", "scotland", "wales", "ireland", "malta", "sri lanka", "india", "usa",
             "united states", "canada", "australia", "germany", "france", "italy", "spain", "netherlands", "new zealand",
             "singapore", "uae", "united arab emirates", "south africa", "portugal", "poland"}


def town_of(address: str) -> str | None:
    parts = [p.strip(" .") for p in address.split(",") if p.strip(" .")]
    while len(parts) > 1 and (parts[-1].lower() in COUNTRIES or re.fullmatch(r"[A-Z]{2,3}[ -]?\d[\w ]*|[\d ]+|[A-Z]{1,2}\d\w* ?\d\w\w|[A-Z]{2}", parts[-1])):
        parts.pop()
    if not parts:
        return None
    town = re.sub(r"\b(?:[A-Z]{1,2}\d\w*\s*\d[A-Z]{2}|[A-Z]{2,3}\s?\d{3,5}|\d{4,6})\b", "", parts[-1])
    return re.sub(r"\s+\d{1,2}$", "", town).strip() or None


# ---------- experience and education ----------

def _is_title(s: str) -> bool:
    return bool({w.lower().strip(".") for w in words(s)} & TITLE_WORDS)


def _is_company(s: str) -> bool:
    return bool({w.lower().strip(".") for w in words(s)} & COMPANY_WORDS)


def _headerish(s: str) -> bool:
    s = s.strip()
    return bool(s) and not BULLET.match(s) and len(s.split()) <= 12 and not s.endswith((".", ";")) and (s[0].isupper() or s[0].isdigit())


def _pieces(s: str) -> list[str]:
    s = re.sub(r"\s+at\s+(?=[A-Z])|\s+@\s+", " | ", s)
    return [p.strip(" ,()-–—|") for p in re.split(r"\s*[|•·]\s*|\s+[-–—]\s+|,\s+", s) if p.strip(" ,()-–—|")]


def _take_range(s: str) -> tuple[str | None, str | None, str] | None:
    if m := RANGE.search(s):
        return parse_point(m.group(1)), parse_point(m.group(2)), (s[:m.start()] + " | " + s[m.end():])
    if m := SINCE.search(s):
        return parse_point(m.group(1)), "present", (s[:m.start()] + " | " + s[m.end():])
    return None


def find_experience(lines: list[Line]) -> list[Experience]:
    texts = [l.text.strip() for l in lines]
    dated = [(i, r) for i, t in enumerate(texts) if not BULLET.match(t) and (r := _take_range(t))]
    heads = []
    used = -1

    def level(j, i):  # an indented line is description, not a heading for the job
        return lines[j].x0 <= lines[i].x0 + 0.6 * lines[i].size

    for n, (i, (start, end, rest)) in enumerate(dated):
        pieces = _pieces(rest)
        first, last = i, i
        nxt = dated[n + 1][0] if n + 1 < len(dated) else len(texts)
        above = []
        for j in range(i - 1, max(used, i - 3), -1):
            if not _headerish(texts[j]) or not level(j, i):
                break
            above.insert(0, j)
        need_title, need_company = not any(map(_is_title, pieces)), len(pieces) < 2
        below = i + 1 if i + 1 < nxt and _headerish(texts[i + 1]) and level(i + 1, i) else None
        if need_title or need_company:
            up = [j for j in above if _is_title(texts[j])]
            below_title = below is not None and _is_title(texts[below])
            if need_title and up:
                first = up[-1]
                pieces = [p for j in range(first, i) for p in _pieces(texts[j])] + pieces
            elif need_title and below_title:
                last = below
                pieces += _pieces(texts[below])
                if len(pieces) < 2 and below + 1 < nxt and _headerish(texts[below + 1]) and level(below + 1, i):
                    last = below + 1
                    pieces += _pieces(texts[last])
            elif above and (not pieces or need_title):
                first = above[0] if not pieces else above[-1]
                pieces = [p for j in range(first, i) for p in _pieces(texts[j])] + pieces
            elif below is not None and len(texts[below].split()) <= 7:
                last = below
                pieces += _pieces(texts[below])
        used = last
        title = next((p for p in pieces if _is_title(p)), None)
        rest_p = [p for p in pieces if p is not title]
        company = next((p for p in rest_p if _is_company(p)), rest_p[0] if rest_p else None)
        if title is None and len(rest_p) > 1:
            title = next(p for p in rest_p if p is not company)
        heads.append((first, last, Experience(title=title, company=company, start=start, end=end)))
    for k, (_, last, job) in enumerate(heads):
        stop = heads[k + 1][0] if k + 1 < len(heads) else len(texts)
        job.description = " ".join(BULLET.sub("", t) for t in texts[last + 1:stop]) or None
    return [h[2] for h in heads]


def find_education(lines: list[Line]) -> list[Education]:
    out: list[Education] = []
    cur = Education()
    for ln in lines:
        text = BULLET.sub("", ln.text)
        dates = _take_range(text)
        single = None if dates else re.search(r"\(?\b((?:19|20)\d\d)\b\)?", text)
        rest = dates[2] if dates else (text.replace(single.group(), " | ") if single else text)
        chunks = [c.strip(" ,()-–—") for c in re.split(r"\s*[|•·]\s*|\s+[-–—]\s+|,\s+(?=[^,]*(?:University|College|School|Institute|Academy|Polytechnic))", rest)]
        got = False
        for c in filter(None, chunks):
            inst, qual = INSTITUTE.search(c), QUAL.search(c)
            if qual and not (inst and re.search(r"high school", c, re.I) and not re.search(r"diploma|certificate", c, re.I)):
                if cur.qualification:
                    out.append(cur)
                    cur = Education()
                cur.qualification, got = c, True
            elif inst:
                if cur.institution:
                    out.append(cur)
                    cur = Education()
                cur.institution, got = c.split(", ")[0], True
        if dates and not cur.end:
            cur.start, cur.end = dates[0], dates[1]
        elif single and (got or cur.qualification) and not cur.end:
            cur.end = single.group(1)
    if cur.qualification or cur.institution:
        out.append(cur)
    return out


# ---------- skills, industry, summary ----------

def find_skills(lines: list[Line], full_text: str) -> tuple[list[str], list[str]]:
    items = []
    for ln in lines:
        t = BULLET.sub("", ln.text)
        t = re.sub(r"^[A-Za-z &/]{3,28}:\s*", "", t)  # "Languages: Python, Java"
        items += re.split(r"\s*[,;|•·●▪]\s*|\s+/\s+", t)
    items = [re.sub(r"\s*\((?:basic|intermediate|advanced|expert|fluent)\)$", "", re.sub(r"^[^\w.]+|[^\w+#).]+$|_+$", "", i).strip(" ."), flags=re.I) for i in items]
    items = [i for i in items if 1 < len(i) <= 45 and len(i.split()) <= 5 or i in ("C", "R")]
    if not items:
        items = [t for t in TECH_TERMS + SOFT_TERMS if re.search(rf"(?<![\w]){re.escape(t)}(?![\w])", full_text, re.I)]
    seen, tech, soft = set(), [], []
    for i in items:
        if i.lower() in seen:
            continue
        seen.add(i.lower())
        (soft if any(t in i.lower() for t in SOFT_TERMS) else tech).append(i)
    return tech, soft


def find_industry(jobs: list[Experience], text: str) -> str | None:
    counts = {k: 0.0 for k in INDUSTRIES}
    titles = " ".join(f"{j.title or ''} {j.company or ''}" for j in jobs).lower()
    body = re.findall(r"[a-z]+", text.lower())
    title_words = re.findall(r"[a-z]+", titles)
    for name, keys in INDUSTRIES.items():
        ks = set(keys.split())
        counts[name] = sum(w in ks for w in body) + 4 * sum(w in ks for w in title_words)
    best = max(counts, key=counts.get)
    return best if counts[best] >= 3 else None


def parse(lines: list[Line]) -> Candidate:
    text = "\n".join(l.text for l in lines)
    s = split_sections(lines)
    personal = s["header"] + s.get("contact", [])
    m = EMAIL.search(text)
    email = m.group().replace(" ", "").strip(".-").lower() if m else None
    m = LINKEDIN.search(text)
    linkedin = re.sub(r"^https?://", "", m.group().replace(" ", ""), flags=re.I).rstrip("/") if m else None
    if linkedin:
        linkedin = re.sub(r"^www\.", "", linkedin, flags=re.I)
    if linkedin:
        linkedin = re.sub(r"l[il1]nked[il1]n", "linkedin", linkedin, flags=re.I)
    first, last = find_name(lines, email)
    contact_text = "\n".join(l.text for l in personal)
    address, town = find_address(personal)
    jobs = find_experience(s.get("experience", []))
    tech, soft = find_skills(s.get("skills", []), text)
    summary = " ".join(l.text for l in s.get("summary", [])).strip() or None
    if not summary:  # an unlabelled opening paragraph
        long = [l.text for l in s["header"] if len(l.text.split()) >= 8 and not EMAIL.search(l.text)]
        summary = " ".join(long) or None
    return Candidate(
        first_name=first, last_name=last, email=email,
        contact_number=find_phone(contact_text) or find_phone(text),
        address=address, town=town, linkedin=linkedin,
        industry=find_industry(jobs, text), technical_skills=tech, professional_skills=soft,
        education=find_education(s.get("education", [])), experience=jobs, summary=summary)
