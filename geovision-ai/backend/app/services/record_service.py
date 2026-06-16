from sqlalchemy.orm import Session

from app.models.analysis_record import AnalysisRecord


def create_analysis_record(
    db: Session,
    analysis_type: str,
    input_file: str,
    result_json: dict,
    output_files: dict,
    second_input_file: str | None = None,
) -> AnalysisRecord:
    record = AnalysisRecord(
        analysis_type=analysis_type,
        input_file=input_file,
        second_input_file=second_input_file,
        result_json=result_json,
        output_files=output_files,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record

