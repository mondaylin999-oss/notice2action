import re
from datetime import datetime, timedelta, timezone
from dateutil import parser as date_parser

MONTHS = (
    "january|february|march|april|may|june|july|august|september|october|november|december|"
    "jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec"
)

DATE_PATTERNS = [
    re.compile(rf"\b(\d{{1,2}}(?:st|nd|rd|th)?\s+(?:{MONTHS})\s+\d{{4}})\b", re.I),
    re.compile(rf"\b((?:{MONTHS})\s+\d{{1,2}}(?:st|nd|rd|th)?,?\s+\d{{4}})\b", re.I),
    re.compile(r"\b(\d{4}-\d{2}-\d{2})\b"),
    re.compile(r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b"),
]

AMBIGUOUS_NUMERIC = re.compile(r"\b(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})\b")

TYPE_KEYWORDS = {
    "application_deadline": ["application deadline", "apply by", "closing date", "last date", "submission deadline", "deadline"],
    "registration_deadline": ["registration deadline", "register by", "registration closes"],
    "examination_date": ["examination", "exam date", "exam will", "written exam"],
    "interview_date": ["interview"],
    "event_date": ["event date", "held on", "takes place", "ceremony"],
    "document_submission": ["submit documents", "document submission", "required documents by"],
    "opening_date": ["application opening date", "opens on", "application opening", "applications open", "start date"],
    "announcement_date": ["announcement date", "announced on", "dated", "published"],
}


def extract_dates_from_pages(pages: list[dict]) -> list[dict]:
    results: list[dict] = []
    seen: set[tuple] = set()
    for page in pages:
        text = page.get("text") or ""
        page_number = page.get("page_number") or 1
        for pattern in DATE_PATTERNS:
            for match in pattern.finditer(text):
                raw = match.group(1)
                start = max(0, match.start() - 80)
                end = min(len(text), match.end() + 80)
                excerpt = " ".join(text[start:end].split())
                line_start = text.rfind("\n", 0, match.start()) + 1
                line_end = text.find("\n", match.end())
                if line_end == -1:
                    line_end = len(text)
                line = text[line_start:line_end]
                parsed, ambiguous = parse_date_value(raw)
                deadline_type = classify_date_context(line)
                key = (raw.lower(), page_number, deadline_type)
                if key in seen:
                    continue
                seen.add(key)
                results.append(
                    {
                        "raw": raw,
                        "parsed": parsed.isoformat() if parsed else None,
                        "page_number": page_number,
                        "excerpt": excerpt,
                        "deadline_type": deadline_type,
                        "is_ambiguous": ambiguous or parsed is None,
                        "title": _title_for_type(deadline_type, raw),
                    }
                )
    return results


def parse_date_value(raw: str) -> tuple[datetime | None, bool]:
    cleaned = re.sub(r"(st|nd|rd|th)", "", raw, flags=re.I).strip()
    numeric = AMBIGUOUS_NUMERIC.fullmatch(cleaned)
    if numeric:
        first, second, _year = numeric.groups()
        if int(first) <= 12 and int(second) <= 12 and first != second:
            return None, True
    try:
        parsed = date_parser.parse(cleaned, dayfirst=True, fuzzy=False)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed, False
    except (ValueError, OverflowError, TypeError):
        return None, True


def classify_date_context(excerpt: str) -> str:
    lowered = excerpt.lower()
    for deadline_type, keywords in TYPE_KEYWORDS.items():
        if any(keyword in lowered for keyword in keywords):
            return deadline_type
    return "other"


def _title_for_type(deadline_type: str, raw: str) -> str:
    labels = {
        "application_deadline": "Application deadline",
        "registration_deadline": "Registration deadline",
        "examination_date": "Examination date",
        "interview_date": "Interview date",
        "event_date": "Event date",
        "document_submission": "Document submission deadline",
        "opening_date": "Application opening date",
        "announcement_date": "Announcement date",
        "other": "Date mentioned",
    }
    return f"{labels.get(deadline_type, 'Date mentioned')}: {raw}"


def is_urgent(parsed_iso: str | None) -> bool:
    if not parsed_iso:
        return False
    try:
        parsed = datetime.fromisoformat(parsed_iso)
    except ValueError:
        return False
    now = datetime.now(timezone.utc)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return now <= parsed <= now + timedelta(days=7)
