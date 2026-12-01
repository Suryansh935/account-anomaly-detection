from sqlalchemy import (
    Column, CHAR, Integer, String,
    Text, TIMESTAMP, ForeignKey, func
)

from app.database.connection import Base


class ProcessingJob(Base):
    __tablename__ = "processing_jobs"

    job_id = Column(CHAR(36), primary_key=True)

    file_id = Column(
        CHAR(36),
        ForeignKey("uploaded_files.file_id", ondelete="CASCADE"),
        nullable=False
    )

    status = Column(String(30), nullable=False, default="QUEUED")
    retry_count = Column(Integer, default=0)
    worker_id = Column(String(100), nullable=True)

    started_at = Column(TIMESTAMP, nullable=True)
    completed_at = Column(TIMESTAMP, nullable=True)

    error_message = Column(Text, nullable=True)

    created_at = Column(
        TIMESTAMP,
        server_default=func.current_timestamp()
    )