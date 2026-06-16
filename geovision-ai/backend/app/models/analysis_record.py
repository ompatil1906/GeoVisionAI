from datetime import datetime
from uuid import uuid4

from sqlalchemy import DateTime, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class AnalysisRecord(Base):
    __tablename__ = "analysis_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    analysis_type: Mapped[str] = mapped_column(String(50), index=True)
    input_file: Mapped[str] = mapped_column(String(500))
    second_input_file: Mapped[str | None] = mapped_column(String(500), nullable=True)
    result_json: Mapped[dict] = mapped_column(JSON)
    output_files: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)

