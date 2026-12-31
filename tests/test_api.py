import pytest
from fastapi.testclient import TestClient

from app.main import app, evaluations_store


client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_evaluations():
    evaluations_store.clear()


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_resume_upload():
    resume_content = (
        b"Python developer. "
        b"Built FastAPI applications. "
        b"Used SQL databases."
    )
    response = client.post(
        "/resumes/upload",
        files={"file": ("resume.txt", resume_content, "text/plain")},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["filename"] == "resume.txt"
    assert "Python developer" in data["extracted_text"]


def test_unsupported_resume_format():
    response = client.post(
        "/resumes/upload",
        files={
            "file": (
                "resume.exe",
                b"not a resume",
                "application/octet-stream",
            )
        },
    )
    assert response.status_code == 400


def test_requirement_extraction():
    response = client.post(
        "/requirements/extract",
        json={
            "job_description": (
                "Python programming experience.\n"
                "FastAPI API development.\n"
                "SQL database knowledge."
            )
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["requirement_count"] == 3


def test_create_evaluation():
    resume_content = (
        b"Python developer with FastAPI experience. "
        b"Created API endpoints and used SQL."
    )
    job_description = (
        "Python development experience.\n"
        "FastAPI API development.\n"
        "SQL database knowledge."
    )
    response = client.post(
        "/evaluations",
        files={"file": ("resume.txt", resume_content, "text/plain")},
        data={"job_description": job_description},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["evaluation_id"]
    assert data["requirement_count"] > 0
    assert len(data["requirements"]) > 0
    for result in data["requirements"]:
        assert result["status"] in {
            "SUPPORTED",
            "PARTIALLY_SUPPORTED",
            "NOT_VERIFIED",
            "NOT_FOUND",
        }


def test_retrieve_evaluation():
    response = client.post(
        "/evaluations",
        files={"file": ("resume.txt", b"Python developer with API experience.", "text/plain")},
        data={"job_description": "Python development experience."},
    )
    evaluation_id = response.json()["evaluation_id"]
    result = client.get(f"/evaluations/{evaluation_id}")
    assert result.status_code == 200
    assert result.json()["evaluation_id"] == evaluation_id


def test_human_review():
    response = client.post(
        "/evaluations",
        files={"file": ("resume.txt", b"Python developer.", "text/plain")},
        data={"job_description": "Python programming experience."},
    )
    evaluation_id = response.json()["evaluation_id"]
    review_response = client.patch(
        f"/evaluations/{evaluation_id}/review",
        json={
            "requirement_index": 0,
            "decision": "needs_review",
            "reviewer_note": "Verify practical experience.",
        },
    )
    assert review_response.status_code == 200
    assert review_response.json()["human_review"]["decision"] == "needs_review"


def test_missing_evaluation():
    response = client.get("/evaluations/does-not-exist")
    assert response.status_code == 404