from fastapi.testclient import TestClient

from app.main import app
from app.presentation.dependencies import (
    book_cache,
    book_repository,
    loan_repository,
    reservation_repository,
    user_repository,
)


client = TestClient(app)


def setup_function() -> None:
    user_repository.clear()
    book_repository.clear()
    loan_repository.clear()
    reservation_repository.clear()
    book_cache.clear()


def create_user(email: str = "ada@example.com") -> dict:
    response = client.post(
        "/users",
        json={
            "name": "Ada Lovelace",
            "email": email,
            "password": "strong-password",
            "active": True,
        },
    )
    assert response.status_code == 201
    return response.json()


def auth_headers(email: str = "ada@example.com") -> dict[str, str]:
    response = client.post(
        "/auth/token",
        json={"email": email, "password": "strong-password"},
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def create_book(headers: dict[str, str], isbn: str = "9780132350884") -> dict:
    response = client.post(
        "/books",
        json={
            "title": "Clean Code",
            "author": "Robert C. Martin",
            "isbn": isbn,
            "published_year": 2008,
            "total_copies": 1,
        },
        headers=headers,
    )
    assert response.status_code == 201
    return response.json()


def test_core_library_flow_and_fine_calculation() -> None:
    user = create_user()
    headers = auth_headers()
    book = create_book(headers)

    loan_response = client.post(
        "/loans",
        json={
            "user_id": user["id"],
            "book_id": book["id"],
            "borrowed_at": "2026-05-01",
        },
        headers=headers,
    )
    assert loan_response.status_code == 201
    loan = loan_response.json()
    assert loan["due_at"] == "2026-05-15"

    return_response = client.post(
        f"/loans/{loan['id']}/return",
        json={"returned_at": "2026-05-18"},
        headers=headers,
    )
    assert return_response.status_code == 200
    returned_loan = return_response.json()
    assert returned_loan["status"] == "returned"
    assert returned_loan["fine_amount"] == 6.0


def test_intermediate_reservations_and_cache_metrics() -> None:
    user = create_user()
    headers = auth_headers()
    book = create_book(headers)

    first_list = client.get("/books", headers=headers)
    second_list = client.get("/books", headers=headers)
    assert first_list.status_code == 200
    assert second_list.status_code == 200
    assert book_cache.hits >= 1

    reservation_response = client.post(
        "/reservations",
        json={"user_id": user["id"], "book_id": book["id"]},
        headers=headers,
    )
    assert reservation_response.status_code == 201
    reservation = reservation_response.json()
    assert reservation["status"] == "active"

    cancel_response = client.post(
        f"/reservations/{reservation['id']}/cancel",
        headers=headers,
    )
    assert cancel_response.status_code == 200
    assert cancel_response.json()["status"] == "canceled"


def test_advanced_renewals_notifications_reports_metrics_and_frontend() -> None:
    user = create_user()
    headers = auth_headers()
    book = create_book(headers)
    loan = client.post(
        "/loans",
        json={
            "user_id": user["id"],
            "book_id": book["id"],
            "borrowed_at": "2026-04-25",
        },
        headers=headers,
    ).json()

    renewal_response = client.post(f"/loans/{loan['id']}/renew", headers=headers)
    assert renewal_response.status_code == 200
    assert renewal_response.json()["due_at"] == "2026-05-23"
    assert renewal_response.json()["renewals_count"] == 1

    notifications_response = client.get(
        "/notifications/due-soon?days=30",
        headers=headers,
    )
    assert notifications_response.status_code == 200
    assert notifications_response.json()[0]["loan_id"] == loan["id"]

    csv_response = client.get("/reports/loans.csv", headers=headers)
    assert csv_response.status_code == 200
    assert "loan_id,user_email,book_title" in csv_response.text

    pdf_response = client.get("/reports/loans.pdf", headers=headers)
    assert pdf_response.status_code == 200
    assert pdf_response.content.startswith(b"%PDF-")

    metrics_response = client.get("/metrics")
    assert metrics_response.status_code == 200
    assert metrics_response.json()["request_count"] >= 1

    frontend_response = client.get("/app/")
    assert frontend_response.status_code == 200
    assert "Digital Library" in frontend_response.text


def test_openapi_includes_intermediate_and_advanced_routes() -> None:
    response = client.get("/openapi.json")

    assert response.status_code == 200
    paths = response.json()["paths"]
    assert "/reservations" in paths
    assert "/loans/{loan_id}/renew" in paths
    assert "/notifications/due-soon" in paths
    assert "/reports/loans.csv" in paths
    assert "/reports/loans.pdf" in paths
    assert "/metrics" in paths
