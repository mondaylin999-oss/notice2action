from typing import Any

from app.services.extraction.structured import classify_document, extract_structured_information, missing_information


BURMESE_LABELS = {
    "scholarship": "ပညာသင်ဆု",
    "internship": "အလုပ်သင်",
    "university_announcement": "တက္ကသိုလ်ကြေညာချက်",
}


def build_local_analysis(
    pages: list[dict],
    dates: list[dict],
    language: str,
) -> dict[str, Any]:
    full_text = "\n".join(page.get("text") or "" for page in pages)
    category, confidence = classify_document(full_text)
    structured = extract_structured_information(pages, dates)
    missing = missing_information(structured)
    title = (structured.get("document_title") or {}).get("value") or "Uploaded document"
    organization = (structured.get("organization_name") or {}).get("value")
    deadline = (structured.get("application_deadline") or {}).get("value")
    preview = " ".join(full_text.split())[:400]

    if language == "my":
        summary = f"{title} ကို စာရွက်စာတမ်းမှ ထုတ်ယူထားသော အချက်အလက်များအပေါ် အခြေခံ၍ အကျဉ်းချုပ်ထားသည်။"
        if organization:
            summary += f" အဖွဲ့အစည်း: {organization}။"
        if deadline:
            summary += f" လျှောက်လွှာနောက်ဆုံးရက်: {deadline}။"
        detailed = (
            "ဤအကျဉ်းချုပ်သည် demo/local mode တွင် စာသားထုတ်ယူမှုနှင့် စည်းမျဉ်းအခြေပြု ခွဲခြမ်းစိတ်ဖြာမှုမှ ထုတ်ထားခြင်းဖြစ်သည်။ "
            "စာရွက်စာတမ်းတွင် မပါသော အချက်များကို မထည့်သွင်းပါ။\n\n"
            + preview
        )
        purpose = "စာရွက်စာတမ်း၏ အဓိကရည်ရွယ်ချက်ကို ထုတ်ယူထားသော စာသားမှ ဖော်ပြသည်။"
        audience = "စာရွက်စာတမ်းတွင် ဖော်ပြထားသော ပစ်မှတ်အုပ်စုကိုသာ အသုံးပြုသည်။ မဖော်ပြပါက မသတ်မှတ်ထားပါ။"
    else:
        summary = f"{title} was summarized from extracted document text."
        if organization:
            summary += f" Organization: {organization}."
        if deadline:
            summary += f" Application deadline: {deadline}."
        detailed = (
            "This summary was produced in demo/local mode using text extraction and rule-based analysis. "
            "Facts that are not present in the document are not invented.\n\n"
            + preview
        )
        purpose = "The main purpose is inferred only from the extracted notice text."
        audience = "The target audience is taken from the document when stated; otherwise it is not specified."

    important = []
    for key in [
        "application_deadline",
        "eligibility_requirements",
        "required_documents",
        "fees",
        "contact_information",
    ]:
        field = structured.get(key) or {}
        if field.get("value"):
            important.append({"field": key, "value": field.get("value"), "page": field.get("source_page")})

    actions = generate_actions(structured, dates, language)
    return {
        "category": category if confidence != "low" else "unknown",
        "classification_confidence": confidence,
        "summary": summary,
        "detailed_summary": detailed,
        "main_purpose": purpose,
        "important_information": important,
        "target_audience": audience,
        "key_announcements": [title] if title else [],
        "structured_information": structured,
        "missing_information": missing,
        "actions": actions,
        "analysis_mode": "demo",
    }


def generate_actions(structured: dict[str, Any], dates: list[dict], language: str) -> list[dict]:
    actions: list[dict] = []
    eligibility = structured.get("eligibility_requirements") or {}
    required_docs = structured.get("required_documents") or {}
    deadline = structured.get("application_deadline") or {}
    links = structured.get("application_links") or {}
    fees = structured.get("fees") or {}

    def add(title_en: str, title_my: str, description_en: str, description_my: str, priority: str, field: dict, category: str):
        actions.append(
            {
                "title": title_my if language == "my" else title_en,
                "description": description_my if language == "my" else description_en,
                "priority": priority,
                "source_page": field.get("source_page"),
                "source_excerpt": field.get("evidence"),
                "category": category,
                "deadline": deadline.get("value") if deadline.get("value") else None,
            }
        )

    if eligibility.get("value"):
        add(
            "Verify eligibility against the notice",
            "ကြေညာချက်ပါ အရည်အချင်းနှင့် ကိုက်ညီမှု စစ်ဆေးပါ",
            "Compare your profile with the eligibility requirements stated in the document.",
            "စာရွက်စာတမ်းပါ အရည်အချင်းသတ်မှတ်ချက်များနှင့် သင့်ပရိုဖိုင်ကို နှိုင်းယှဉ်ပါ။",
            "critical",
            eligibility,
            "eligibility",
        )
    if required_docs.get("value"):
        add(
            "Prepare the required documents",
            "လိုအပ်သော စာရွက်စာတမ်းများ ပြင်ဆင်ပါ",
            "Collect only the documents listed in the notice.",
            "ကြေညာချက်တွင် ဖော်ပြထားသော စာရွက်စာတမ်းများကိုသာ စုဆောင်းပါ။",
            "high",
            required_docs,
            "documents",
        )
    if fees.get("value"):
        add(
            "Confirm the stated fee",
            "ဖော်ပြထားသော အခကြေးငွေကို အတည်ပြုပါ",
            "Check the fee amount and payment instructions in the source document.",
            "မူရင်းစာရွက်စာတမ်းရှိ အခကြေးငွေနှင့် ပေးချေနည်းကို စစ်ဆေးပါ။",
            "medium",
            fees,
            "fees",
        )
    if links.get("value"):
        add(
            "Open the official application link",
            "တရားဝင် လျှောက်လွှာလင့်ခ်ကို ဖွင့်ပါ",
            "Use only the application link extracted from the document.",
            "စာရွက်စာတမ်းမှ ထုတ်ယူထားသော လျှောက်လွှာလင့်ခ်ကိုသာ အသုံးပြုပါ။",
            "high",
            links,
            "application",
        )
    if deadline.get("value"):
        add(
            "Submit before the stated deadline",
            "ဖော်ပြထားသော နောက်ဆုံးရက်မတိုင်မီ တင်သွင်းပါ",
            f"The document states this deadline: {deadline.get('value')}.",
            f"စာရွက်စာတမ်းတွင် ဖော်ပြထားသော နောက်ဆုံးရက်: {deadline.get('value')}။",
            "critical",
            deadline,
            "deadline",
        )
    if not actions:
        add(
            "Review the extracted notice carefully",
            "ထုတ်ယူထားသော ကြေညာချက်ကို သေချာဖတ်ပါ",
            "The document did not list explicit application steps. Review the original notice before acting.",
            "လျှောက်ထားရန် အဆင့်များကို ရှင်းလင်းစွာ မဖော်ပြထားပါ။ မလုပ်ဆောင်မီ မူရင်းကြေညာချက်ကို ဖတ်ပါ။",
            "medium",
            structured.get("document_title") or {},
            "review",
        )
    return actions


def demo_chat_answer(question: str, evidence: list[dict], language: str, eligibility_result: dict | None = None) -> str:
    if not evidence:
        if language == "my":
            return "ဤမေးခွန်းအတွက် စာရွက်စာတမ်းထဲတွင် သက်ဆိုင်ရာ အထောက်အထား မတွေ့ပါ။"
        return "The document does not contain enough evidence to answer this question."

    top = evidence[0]
    citation = f"[Page {top['page_number']}] {top['excerpt'][:280]}"
    lowered = question.lower()
    if any(term in lowered for term in ["eligible", "eligibility", "အရည်အချင်း"]):
        result = (eligibility_result or {}).get("result", "Insufficient information")
        explanation = (eligibility_result or {}).get("explanation", "")
        if language == "my":
            return (
                f"Demo mode အဖြေ: {result}။ {explanation} "
                f"ဤသည်မှာ တရားဝင်ဆုံးဖြတ်ချက် မဟုတ်ပါ။ အထောက်အထား: {citation}"
            )
        return (
            f"Demo mode answer: {result}. {explanation} "
            f"This is not an official eligibility decision. Evidence: {citation}"
        )

    if language == "my":
        return (
            "Demo mode အဖြေဖြစ်ပြီး တိုက်ရိုက် AI မဟုတ်ပါ။ "
            f"စာရွက်စာတမ်းအထောက်အထားအရ: {citation}"
        )
    return (
        "This is a demo-mode answer grounded in retrieved document text, not live AI analysis. "
        f"Based on the document: {citation}"
    )
