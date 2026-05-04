import json
import os
from datetime import datetime
from urllib.error import HTTPError
from urllib.request import Request, urlopen


BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:8000")
PASSWORD = "strong-password"


def request(
    method: str,
    path: str,
    body: dict | None = None,
    token: str | None = None,
) -> dict | str:
    data = None
    headers = {"Accept": "application/json"}
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"

    api_request = Request(
        f"{BASE_URL}{path}",
        data=data,
        headers=headers,
        method=method,
    )
    try:
        with urlopen(api_request, timeout=10) as response:
            content_type = response.headers.get("Content-Type", "")
            payload = response.read().decode("utf-8")
            if "application/json" in content_type:
                return json.loads(payload)
            return payload
    except HTTPError as exc:
        details = exc.read().decode("utf-8")
        raise RuntimeError(f"{method} {path} failed: {exc.code} {details}") from exc


def print_step(title: str, data: dict | str) -> None:
    print(f"\n=== {title} ===")
    if isinstance(data, dict):
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print(data[:500])


def main() -> None:
    suffix = datetime.now().strftime("%Y%m%d%H%M%S")
    email = f"case-demo-{suffix}@example.com"
    isbn = f"demo-isbn-{suffix}"

    user = request(
        "POST",
        "/users",
        {
            "name": "Ada Lovelace",
            "email": email,
            "password": PASSWORD,
            "active": True,
        },
    )
    print_step("1. Usuário criado", user)

    token_response = request(
        "POST",
        "/auth/token",
        {"email": email, "password": PASSWORD},
    )
    token = token_response["access_token"]
    print_step("2. Token gerado", token_response)

    book = request(
        "POST",
        "/books",
        {
            "title": "Clean Code",
            "author": "Robert C. Martin",
            "isbn": isbn,
            "published_year": 2008,
            "total_copies": 1,
        },
        token,
    )
    print_step("3. Livro criado", book)

    availability = request("GET", f"/books/{book['id']}/availability", token=token)
    print_step("4. Disponibilidade antes do empréstimo", availability)

    loan = request(
        "POST",
        "/loans",
        {
            "user_id": user["id"],
            "book_id": book["id"],
            "borrowed_at": "2026-05-01",
        },
        token,
    )
    print_step("5. Empréstimo criado", loan)

    renewed_loan = request("POST", f"/loans/{loan['id']}/renew", token=token)
    print_step("6. Empréstimo renovado", renewed_loan)

    returned_loan = request(
        "POST",
        f"/loans/{loan['id']}/return",
        {"returned_at": "2026-06-01"},
        token,
    )
    print_step("7. Devolução com multa calculada", returned_loan)

    reservation = request(
        "POST",
        "/reservations",
        {"user_id": user["id"], "book_id": book["id"]},
        token,
    )
    print_step("8. Reserva criada", reservation)

    notifications = request("GET", "/notifications/due-soon?days=30", token=token)
    print_step("9. Notificações de vencimento", notifications)

    csv_report = request("GET", "/reports/loans.csv", token=token)
    print_step("10. Relatório CSV", csv_report)

    metrics = request("GET", "/metrics")
    print_step("11. Métricas", metrics)


if __name__ == "__main__":
    main()
