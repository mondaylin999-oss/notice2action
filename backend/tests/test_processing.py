from io import BytesIO
from pathlib import Path


def test_sample_scholarship_is_analyzed(client, auth_headers):
    sample = Path(__file__).resolve().parents[2] / "sample_documents" / "scholarship_announcement.pdf"
    data = sample.read_bytes()
    uploaded = client.post(
        "/api/documents/upload",
        headers=auth_headers,
        files={"files": ("scholarship_announcement.pdf", BytesIO(data), "application/pdf")},
    )
    assert uploaded.status_code == 201
    document_id = uploaded.json()[0]["id"]

    detail = client.get(f"/api/documents/{document_id}", headers=auth_headers)
    assert detail.status_code == 200
    assert detail.json()["processing_status"] == "completed"

    analysis = client.get(f"/api/documents/{document_id}/analysis", headers=auth_headers)
    assert analysis.status_code == 200
    payload = analysis.json()
    assert payload["analysis_mode"] == "demo"
    assert payload["summary"]
    structured = payload["structured_information"]
    assert structured["application_deadline"]["value"]
    assert "15 March 2027" in str(structured["application_deadline"]["value"])

    actions = client.get(f"/api/actions?document_id={document_id}", headers=auth_headers)
    assert actions.status_code == 200
    assert len(actions.json()) >= 1

    chat = client.post(
        f"/api/documents/{document_id}/chat",
        headers=auth_headers,
        json={"message": "What is the application deadline?"},
    )
    assert chat.status_code == 200
    assert chat.json()["citations"]
    assert chat.json()["analysis_mode"] == "demo"
