from app.services.eligibility.analyzer import analyze_eligibility


def test_eligibility_without_requirements():
    report = analyze_eligibility({"eligibility_requirements": {"value": None}}, {})
    assert report["result"] == "Insufficient information"


def test_eligibility_missing_profile_fields():
    structured = {
        "eligibility_requirements": {
            "value": ["Undergraduate students from Myanmar with GPA 3.0 may apply."],
            "source_page": 1,
            "evidence": "Undergraduate students from Myanmar with GPA 3.0 may apply.",
        }
    }
    report = analyze_eligibility(structured, {"education_level": "undergraduate", "country": "Myanmar"})
    assert report["result"] in {"Potentially eligible", "Appears eligible", "Insufficient information"}
    assert "disclaimer" in report
