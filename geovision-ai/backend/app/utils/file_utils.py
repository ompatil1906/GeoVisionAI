import shutil
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status

from app.config import get_settings


ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".tif", ".tiff"}


@dataclass(frozen=True)
class StoredFile:
    file_id: str
    filename: str
    path: Path
    url: str


def ensure_storage_dirs() -> None:
    settings = get_settings()
    settings.uploads_path.mkdir(parents=True, exist_ok=True)
    settings.outputs_path.mkdir(parents=True, exist_ok=True)


def validate_upload_file(file: UploadFile) -> None:
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        allowed = ", ".join(sorted(ALLOWED_EXTENSIONS))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file format. Allowed formats: {allowed}",
        )


def save_upload_file(file: UploadFile) -> StoredFile:
    validate_upload_file(file)
    ensure_storage_dirs()

    settings = get_settings()
    suffix = Path(file.filename or "").suffix.lower()
    file_id = str(uuid4())
    safe_stem = Path(file.filename or "satellite-image").stem.replace(" ", "_")
    filename = f"{safe_stem}_{file_id}{suffix}"
    destination = settings.uploads_path / filename

    file.file.seek(0)
    with destination.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    size = destination.stat().st_size
    if size > settings.max_upload_bytes:
        destination.unlink(missing_ok=True)
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds max upload size of {settings.max_upload_mb} MB",
        )

    return StoredFile(file_id=file_id, filename=filename, path=destination, url=f"/uploads/{filename}")


def make_output_path(prefix: str, suffix: str = ".png") -> Path:
    ensure_storage_dirs()
    return get_settings().outputs_path / f"{prefix}_{uuid4()}{suffix}"


def public_output_url(path: Path) -> str:
    return f"/outputs/{path.name}"


def resolve_public_url(url: str | None) -> Path | None:
    if not url:
        return None

    settings = get_settings()
    clean = url.split("?")[0]
    if clean.startswith("/uploads/"):
        return settings.uploads_path / Path(clean).name
    if clean.startswith("/outputs/"):
        return settings.outputs_path / Path(clean).name

    path = Path(clean)
    return path if path.exists() else None

