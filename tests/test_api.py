from fastapi.testclient import TestClient


def test_health_endpoint_returns_ok(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "reachable"}


def test_create_and_fetch_evaluation(client: TestClient) -> None:
    payload = {
        "repository": "palash/code-quality-pipeline",
        "commit_sha": "a1b2c3d4e5f6",
        "branch": "main",
        "status": "passed",
        "lint_issues": 0,
        "type_errors": 0,
        "test_coverage": 88.5,
        "notes": "All checks green",
    }

    create_resp = client.post("/v1/evaluations", json=payload)
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert created["id"] == 1
    assert created["repository"] == payload["repository"]
    assert created["test_coverage"] == 88.5
    assert "created_at" in created

    get_resp = client.get(f"/v1/evaluations/{created['id']}")
    assert get_resp.status_code == 200
    assert get_resp.json()["commit_sha"] == "a1b2c3d4e5f6"


def test_list_evaluations_with_filters(client: TestClient) -> None:
    items = [
        {
            "repository": "repo-alpha",
            "commit_sha": "1111111",
            "branch": "main",
            "status": "passed",
            "lint_issues": 0,
            "type_errors": 0,
            "test_coverage": 91.0,
        },
        {
            "repository": "repo-alpha",
            "commit_sha": "2222222",
            "branch": "feature/parser",
            "status": "failed",
            "lint_issues": 4,
            "type_errors": 2,
            "test_coverage": 64.0,
        },
        {
            "repository": "repo-beta",
            "commit_sha": "3333333",
            "branch": "main",
            "status": "passed",
            "lint_issues": 1,
            "type_errors": 0,
            "test_coverage": 82.5,
        },
    ]

    for item in items:
        resp = client.post("/v1/evaluations", json=item)
        assert resp.status_code == 201

    all_resp = client.get("/v1/evaluations")
    assert all_resp.status_code == 200
    assert len(all_resp.json()) == 3

    filtered_resp = client.get(
    "/v1/evaluations",
    params={"repository": "repo-alpha", "status": "failed"},
)
    assert filtered_resp.status_code == 200
    filtered_data = filtered_resp.json()
    assert len(filtered_data) == 1
    assert filtered_data[0]["commit_sha"] == "2222222"


def test_get_nonexistent_evaluation_returns_404(client: TestClient) -> None:
    response = client.get("/v1/evaluations/999999")
    assert response.status_code == 404


def test_invalid_payload_returns_422(client: TestClient) -> None:
    bad_payload = {
        "repository": "repo-alpha",
        "commit_sha": "123",  # too short (< 7 chars)
        "status": "unknown_status",  # invalid literal
        "test_coverage": 145.0,  # > 100.0
    }
    response = client.post("/v1/evaluations", json=bad_payload)
    assert response.status_code == 422