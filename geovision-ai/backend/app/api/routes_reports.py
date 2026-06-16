from fastapi import APIRouter

from app.schemas.analysis import ReportRequest, ReportResponse
from app.services.report_service import generate_pdf_report

router = APIRouter(prefix="/reports", tags=["reports"])


@router.post("/generate", response_model=ReportResponse)
def generate_report(request: ReportRequest) -> dict:
    return generate_pdf_report(request)

