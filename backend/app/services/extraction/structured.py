import re
from typing import Any

EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)
URL_RE = re.compile(r"https?://[^\s)>\]]+", re.I)
PHONE_RE = re.compile(r"\+?\d[\d\s().-]{7,}\d")
FEE_RE = re.compile(
    r"(?:fee|fees|cost|registration fee|application fee)[^\n.]{0,40}?((?:USD|MMK|EUR|GBP|\$|Ks\.?)\s?\d[\d,]*(?:\.\d+)?|\d[\d,]*(?:\.\d+)?\s?(?:USD|MMK|EUR|GBP|kyats?))",
    re.I,
)
ORG_HINTS = re.compile(r"(university|ministry|department|foundation|council|institute|college|organization|organisation)", re.I)

FIELD_DEFAULT = {
    "value": None,
    "source_page": None,
    "evidence": None,
    "confidence": "not_found",
    "verification_status": "not_specified",
}


def empty_field() -> dict[str, Any]:
    return dict(FIELD_DEFAULT)


def found_field(value: Any, page: int | None, evidence: str | None, confidence: str = "medium") -> dict[str, Any]:
    return {
        "value": value,
        "source_page": page,
        "evidence": evidence,
        "confidence": confidence,
        "verification_status": "extracted",
    }


def classify_document(text: str) -> tuple[str, str]:
    lowered = text.lower()
    scores = {
        "scholarship": _score(lowered, ["scholarship", "tuition waiver", "stipend", "grant award"]),
        "university_announcement": _score(lowered, ["university", "faculty", "semester", "circular", "campus"]),
        "internship": _score(lowered, ["internship", "intern ", "industrial attachment"]),
        "employment": _score(lowered, ["job vacancy", "employment", "hiring", "position available", "apply for the post"]),
        "government_notice": _score(lowered, ["ministry", "government", "gazette", "notification no", "public notice"]),
        "competition": _score(lowered, ["hackathon", "competition", "contest", "challenge"]),
        "healthcare": _score(lowered, ["hospital", "clinic", "vaccination", "health", "patient"]),
        "general_information": _score(lowered, ["information", "guidelines", "notice"]),
    }
    category, score = max(scores.items(), key=lambda item: item[1])
    if score < 2:
        return "unknown", "low"
    confidence = "high" if score >= 4 else "medium"
    return category, confidence


def extract_structured_information(pages: list[dict], dates: list[dict]) -> dict[str, Any]:
    full_text = "\n".join(page.get("text") or "" for page in pages)
    first_page = pages[0]["text"] if pages else ""
    title = _first_nonempty_line(first_page)
    organization = _find_organization(pages)
    emails = _collect_matches(pages, EMAIL_RE)
    urls = _collect_matches(pages, URL_RE)
    phones = _collect_matches(pages, PHONE_RE)
    fees = _collect_matches(pages, FEE_RE)
    eligibility = _collect_section(pages, ["eligibility", "eligible", "who can apply", "requirements"])
    required_docs = _collect_section(pages, ["required documents", "documents required", "supporting documents", "you must submit"])
    location = _find_location(pages)

    opening = _date_by_type(dates, "opening_date")
    deadline = _date_by_type(dates, "application_deadline")
    announcement = _date_by_type(dates, "announcement_date")
    event = _date_by_type(dates, "event_date") or _date_by_type(dates, "examination_date")

    contact_value = None
    contact_page = None
    contact_evidence = None
    if emails or phones:
        contact_value = {
            "emails": [item["value"] for item in emails],
            "phones": [item["value"] for item in phones[:3]],
        }
        source = emails[0] if emails else phones[0]
        contact_page = source["source_page"]
        contact_evidence = source["evidence"]

    return {
        "organization_name": organization,
        "document_title": found_field(title, 1, title, "medium") if title else empty_field(),
        "announcement_date": announcement,
        "application_opening_date": opening,
        "application_deadline": deadline,
        "event_date": event,
        "eligibility_requirements": eligibility,
        "required_documents": required_docs,
        "fees": fees[0] if fees else empty_field(),
        "contact_information": found_field(contact_value, contact_page, contact_evidence, "high")
        if contact_value
        else empty_field(),
        "application_links": found_field(
            [item["value"] for item in urls], urls[0]["source_page"], urls[0]["evidence"], "high"
        )
        if urls
        else empty_field(),
        "location": location,
        "important_conditions": _collect_section(pages, ["important", "note", "condition", "must"]),
        "raw_text_preview": full_text[:1500],
    }


def missing_information(structured: dict[str, Any]) -> list[str]:
    labels = {
        "application_deadline": "Application deadline",
        "eligibility_requirements": "Eligibility requirements",
        "required_documents": "Required documents",
        "fees": "Fees",
        "contact_information": "Contact information",
        "application_links": "Application links",
        "organization_name": "Organization name",
    }
    missing = []
    for key, label in labels.items():
        field = structured.get(key) or {}
        if not field.get("value"):
            missing.append(label)
    return missing


def _score(text: str, keywords: list[str]) -> int:
    return sum(text.count(keyword) for keyword in keywords)


def _first_nonempty_line(text: str) -> str | None:
    for line in text.splitlines():
        cleaned = line.strip()
        if len(cleaned) >= 8:
            return cleaned[:255]
    return None


def _find_organization(pages: list[dict]) -> dict[str, Any]:
    for page in pages:
        for line in (page.get("text") or "").splitlines():
            if ORG_HINTS.search(line) and 4 < len(line.strip()) < 160:
                return found_field(line.strip(), page["page_number"], line.strip(), "medium")
    return empty_field()


def _collect_matches(pages: list[dict], pattern: re.Pattern) -> list[dict[str, Any]]:
    found = []
    seen = set()
    for page in pages:
        text = page.get("text") or ""
        for match in pattern.finditer(text):
            value = match.group(1) if match.lastindex else match.group(0)
            value = value.strip().rstrip(".,;")
            if value.lower() in seen:
                continue
            seen.add(value.lower())
            start = max(0, match.start() - 50)
            end = min(len(text), match.end() + 50)
            found.append(
                found_field(value, page["page_number"], " ".join(text[start:end].split()), "high")
            )
    return found


def _collect_section(pages: list[dict], keywords: list[str]) -> dict[str, Any]:
    snippets = []
    page_number = None
    evidence = None
    for page in pages:
        lines = (page.get("text") or "").splitlines()
        for index, line in enumerate(lines):
            lowered = line.lower()
            if any(keyword in lowered for keyword in keywords):
                window = lines[index : index + 6]
                snippet = " ".join(item.strip() for item in window if item.strip())
                if snippet:
                    snippets.append(snippet)
                    if page_number is None:
                        page_number = page["page_number"]
                        evidence = snippet[:400]
    if not snippets:
        return empty_field()
    unique = []
    for snippet in snippets:
        if snippet not in unique:
            unique.append(snippet)
    return found_field(unique[:8], page_number, evidence, "medium")


def _find_location(pages: list[dict]) -> dict[str, Any]:
    pattern = re.compile(r"(?:location|venue|address|held at)[:\s]+(.{6,120})", re.I)
    for page in pages:
        match = pattern.search(page.get("text") or "")
        if match:
            value = match.group(1).strip()
            return found_field(value, page["page_number"], match.group(0), "medium")
    return empty_field()


def _date_by_type(dates: list[dict], deadline_type: str) -> dict[str, Any]:
    for item in dates:
        if item["deadline_type"] == deadline_type and not item["is_ambiguous"]:
            return found_field(item["raw"], item["page_number"], item["excerpt"], "medium")
    for item in dates:
        if item["deadline_type"] == deadline_type:
            field = found_field(item["raw"], item["page_number"], item["excerpt"], "low")
            field["verification_status"] = "ambiguous"
            return field
    return empty_field()
