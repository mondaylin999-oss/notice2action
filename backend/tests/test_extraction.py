from app.services.document.extractor import extract_pages
from app.services.extraction.dates import extract_dates_from_pages, parse_date_value
from app.services.extraction.structured import classify_document, extract_structured_information, missing_information


def test_pdf_extraction(tmp_path, sample_pdf_bytes):
    path = tmp_path / "sample.pdf"
    path.write_bytes(sample_pdf_bytes)
    pages = extract_pages(str(path), "pdf")
    assert pages[0]["page_number"] == 1
    assert "Scholarship" in pages[0]["text"]


def test_date_extraction_and_ambiguous_numeric_dates():
    pages = [
        {
            "page_number": 1,
            "text": "Application deadline: 15 March 2027. Ambiguous date 03/04/2027 should not be confirmed.",
        }
    ]
    dates = extract_dates_from_pages(pages)
    assert any(item["deadline_type"] == "application_deadline" for item in dates)
    labeled = extract_dates_from_pages(
        [
            {
                "page_number": 1,
                "text": "Announcement date: 10 January 2027\nApplication deadline: 15 March 2027",
            }
        ]
    )
    deadline = next(item for item in labeled if item["raw"] == "15 March 2027")
    announcement = next(item for item in labeled if item["raw"] == "10 January 2027")
    assert deadline["deadline_type"] == "application_deadline"
    assert announcement["deadline_type"] == "announcement_date"
    parsed, ambiguous = parse_date_value("03/04/2027")
    assert parsed is None
    assert ambiguous is True


def test_structured_extraction_does_not_invent_missing_fields():
    pages = [{"page_number": 1, "text": "General campus notice with no fee or contact details."}]
    structured = extract_structured_information(pages, [])
    missing = missing_information(structured)
    assert "Fees" in missing
    assert structured["fees"]["value"] is None
    category, confidence = classify_document(pages[0]["text"])
    assert category in {"unknown", "general_information", "university_announcement"}
    assert confidence in {"low", "medium", "high"}
