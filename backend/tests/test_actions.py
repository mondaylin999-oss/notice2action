def test_create_update_and_filter_actions(client, auth_headers):
    created = client.post(
        "/api/actions",
        headers=auth_headers,
        json={"title": "Prepare transcript", "priority": "high", "status": "pending"},
    )
    assert created.status_code == 201
    action_id = created.json()["id"]

    updated = client.patch(
        f"/api/actions/{action_id}",
        headers=auth_headers,
        json={"status": "completed"},
    )
    assert updated.status_code == 200
    assert updated.json()["status"] == "completed"

    filtered = client.get("/api/actions?status=completed", headers=auth_headers)
    assert filtered.status_code == 200
    assert len(filtered.json()) == 1


def test_dashboard_uses_database_counts(client, auth_headers):
    client.post(
        "/api/actions",
        headers=auth_headers,
        json={"title": "Custom task", "priority": "low"},
    )
    dashboard = client.get("/api/dashboard", headers=auth_headers)
    assert dashboard.status_code == 200
    totals = dashboard.json()["totals"]
    assert totals["pending_actions"] == 1
    assert totals["documents"] == 0


def test_dashboard_handles_extracted_deadlines(client, auth_headers):
    from io import BytesIO
    from pathlib import Path

    sample = Path(__file__).resolve().parents[2] / "sample_documents" / "scholarship_announcement.pdf"
    uploaded = client.post(
        "/api/documents/upload",
        headers=auth_headers,
        files={"files": ("scholarship_announcement.pdf", BytesIO(sample.read_bytes()), "application/pdf")},
    )
    assert uploaded.status_code == 201
    dashboard = client.get("/api/dashboard", headers=auth_headers)
    assert dashboard.status_code == 200
    assert dashboard.json()["totals"]["documents"] == 1
    assert dashboard.json()["totals"]["analyzed"] == 1
