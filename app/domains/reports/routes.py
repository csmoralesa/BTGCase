import csv
from io import StringIO

from fastapi import APIRouter, Depends, Response
from fastapi.responses import StreamingResponse

from app.domains.reports.pdf import build_simple_pdf
from app.domains.reports.services import ReportService
from app.domains.users.entities import User
from app.presentation.dependencies import get_current_user, get_report_service


router = APIRouter()


@router.get("/reports/loans.csv", tags=["Reports"])
def export_loans_csv(
    current_user: User = Depends(get_current_user),
    report_service: ReportService = Depends(get_report_service),
) -> StreamingResponse:
    _ = current_user
    rows = report_service.loans_rows()
    output = StringIO()
    fieldnames = [
        "loan_id",
        "user_email",
        "book_title",
        "borrowed_at",
        "due_at",
        "returned_at",
        "fine_amount",
        "status",
        "renewals_count",
    ]
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=loans.csv"},
    )


@router.get("/reports/loans.pdf", tags=["Reports"])
def export_loans_pdf(
    current_user: User = Depends(get_current_user),
    report_service: ReportService = Depends(get_report_service),
) -> Response:
    _ = current_user
    rows = report_service.loans_rows()
    lines = ["Digital Library - Loans Report"]
    lines.extend(
        f"{row['loan_id']} | {row['user_email']} | {row['book_title']} | "
        f"{row['status']} | fine {row['fine_amount']}"
        for row in rows
    )
    pdf = build_simple_pdf(lines)
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=loans.pdf"},
    )
