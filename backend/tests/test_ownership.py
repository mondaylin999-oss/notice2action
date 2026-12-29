from io import BytesIO


def test_users_cannot_access_each_others_documents(client, sample_pdf_bytes):
    first = client.post(
        "/api/auth/register",
        json={"email": "one@example.com", "password": "Password123", "full_name": "One"},
    ).json()["access_token"]
    second = client.post(
        "/api/auth/register",
        json={"email": "two@example.com", "password": "Password123", "full_name": "Two"},
    ).json()["access_token"]

    uploaded = client.post(
        "/api/documents/upload",
        headers={"Authorization": f"Bearer {first}"},
        files={"files": ("scholarship.pdf", BytesIO(sample_pdf_bytes), "application/pdf")},
    )
    document_id = uploaded.json()[0]["id"]

    forbidden = client.get(
        f"/api/documents/{document_id}",
        headers={"Authorization": f"Bearer {second}"},
    )
    assert forbidden.status_code == 404
