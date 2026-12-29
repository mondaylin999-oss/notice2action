from io import BytesIO


def test_upload_pdf_and_list(client, auth_headers, sample_pdf_bytes):
    response = client.post(
        "/api/documents/upload",
        headers=auth_headers,
        files={"files": ("scholarship.pdf", BytesIO(sample_pdf_bytes), "application/pdf")},
    )
    assert response.status_code == 201
    payload = response.json()
    assert payload[0]["original_filename"] == "scholarship.pdf"

    listed = client.get("/api/documents", headers=auth_headers)
    assert listed.status_code == 200
    assert len(listed.json()) == 1


def test_reject_unsupported_file(client, auth_headers):
    response = client.post(
        "/api/documents/upload",
        headers=auth_headers,
        files={"files": ("notes.txt", BytesIO(b"hello"), "text/plain")},
    )
    assert response.status_code == 400


def test_reject_empty_file(client, auth_headers):
    response = client.post(
        "/api/documents/upload",
        headers=auth_headers,
        files={"files": ("empty.pdf", BytesIO(b""), "application/pdf")},
    )
    assert response.status_code == 400


def test_corrupted_pdf_fails_processing(client, auth_headers):
    response = client.post(
        "/api/documents/upload",
        headers=auth_headers,
        files={"files": ("broken.pdf", BytesIO(b"%PDF-broken"), "application/pdf")},
    )
    assert response.status_code == 201
    document_id = response.json()[0]["id"]
    detail = client.get(f"/api/documents/{document_id}", headers=auth_headers)
    assert detail.status_code == 200
    assert detail.json()["processing_status"] in {"failed", "uploaded", "extracting"}
