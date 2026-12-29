from typing import Any


def analyze_eligibility(structured: dict[str, Any], profile: dict[str, Any], language: str = "en") -> dict[str, Any]:
    requirements_field = structured.get("eligibility_requirements") or {}
    requirements = requirements_field.get("value") or []
    if isinstance(requirements, str):
        requirements = [requirements]
    if not requirements:
        return {
            "result": "Insufficient information",
            "explanation": _text(
                language,
                "The document does not state explicit eligibility requirements.",
                "စာရွက်စာတမ်းတွင် အရည်အချင်းသတ်မှတ်ချက်ကို ရှင်းလင်းစွာ မဖော်ပြထားပါ။",
            ),
            "conditions": [],
            "disclaimer": _disclaimer(language),
        }

    conditions = []
    unmet = 0
    missing = 0
    matched = 0
    joined = " ".join(requirements).lower()

    checks = [
        ("education_level", "Education level", profile.get("education_level"), ["undergraduate", "bachelor", "graduate", "master", "diploma", "high school"]),
        ("academic_year", "Academic year", profile.get("academic_year"), ["year", "first-year", "second-year", "third-year", "final-year", "1st", "2nd", "3rd", "4th"]),
        ("field_of_study", "Field of study", profile.get("field_of_study"), ["engineering", "science", "arts", "medicine", "business", "computer", "it"]),
        ("country", "Country / nationality", profile.get("country"), ["citizen", "national", "myanmar", "country", "resident"]),
        ("gpa", "GPA", None if profile.get("gpa") is None else str(profile.get("gpa")), ["gpa", "grade", "cgpa"]),
        ("age", "Age", None if profile.get("age") is None else str(profile.get("age")), ["age", "years old"]),
    ]

    for key, label, value, hints in checks:
        mentioned = any(hint in joined for hint in hints)
        if not mentioned:
            continue
        if value in (None, ""):
            status = "Insufficient information"
            missing += 1
        elif str(value).lower() in joined:
            status = "Matched"
            matched += 1
        else:
            status = "Needs review"
            missing += 1
        conditions.append(
            {
                "name": label,
                "profile_value": value,
                "status": status,
                "evidence": requirements[0][:300],
            }
        )

    if not conditions:
        result = "Insufficient information"
        explanation = _text(
            language,
            "Eligibility text was found, but it could not be compared reliably with the current profile.",
            "အရည်အချင်းစာသား တွေ့ရှိသော်လည်း လက်ရှိပရိုဖိုင်နှင့် ယုံကြည်စိတ်ချစွာ မနှိုင်းယှဉ်နိုင်ပါ။",
        )
    elif unmet:
        result = "Appears ineligible"
        explanation = _text(
            language,
            "At least one explicit requirement does not match the provided profile.",
            "ပရိုဖိုင်နှင့် မကိုက်ညီသော သတ်မှတ်ချက် အနည်းဆုံး တစ်ခု ရှိသည်။",
        )
    elif missing:
        result = "Potentially eligible"
        explanation = _text(
            language,
            "Some requirements match, but important profile details or document conditions are incomplete.",
            "အချို့သတ်မှတ်ချက်များ ကိုက်ညီသော်လည်း အရေးကြီးအချက်များ မပြည့်စုံသေးပါ။",
        )
    elif matched:
        result = "Appears eligible"
        explanation = _text(
            language,
            "The provided profile matches the explicit requirements that could be compared. This is not an official decision.",
            "ပေးထားသော ပရိုဖိုင်သည် နှိုင်းယှဉ်နိုင်သော သတ်မှတ်ချက်များနှင့် ကိုက်ညီသည်။ ဤသည်မှာ တရားဝင်ဆုံးဖြတ်ချက် မဟုတ်ပါ။",
        )
    else:
        result = "Insufficient information"
        explanation = _text(
            language,
            "There is not enough information to assess eligibility.",
            "အရည်အချင်းကို ဆုံးဖြတ်ရန် အချက်အလက် မလုံလောက်ပါ။",
        )

    return {
        "result": result,
        "explanation": explanation,
        "conditions": conditions,
        "source_page": requirements_field.get("source_page"),
        "evidence": requirements_field.get("evidence"),
        "disclaimer": _disclaimer(language),
    }


def _disclaimer(language: str) -> str:
    return _text(
        language,
        "This is an informational assessment, not an official eligibility decision.",
        "ဤသည်မှာ သတင်းအချက်အလက်ဆိုင်ရာ သုံးသပ်ချက်သာဖြစ်ပြီး တရားဝင် အရည်အချင်းဆုံးဖြတ်ချက် မဟုတ်ပါ။",
    )


def _text(language: str, english: str, burmese: str) -> str:
    return burmese if language == "my" else english
