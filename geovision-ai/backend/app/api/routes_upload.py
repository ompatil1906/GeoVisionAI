from fastapi import APIRouter, File, UploadFile

from app.schemas.analysis import UploadResponse
from app.utils.file_utils import save_upload_file

router = APIRouter(prefix="/upload", tags=["upload"])


@router.post("", response_model=UploadResponse)
def upload_image(file: UploadFile = File(...)) -> UploadResponse:
    stored = save_upload_file(file)
    return UploadResponse(file_id=stored.file_id, filename=stored.filename, url=stored.url)

