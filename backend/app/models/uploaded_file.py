from sqlalchemy import Column, CHAR, String, Integer, Text, TIMESTAMP, func
from app.database.connection import Base


class UploadedFile(Base):
    __tablename__ = "uploaded_files"

    file_id = Column(CHAR(36), primary_key=True)
    filename = Column(String(255), nullable=False)
    file_path = Column(Text, nullable=False)

    status = Column(String(30), nullable=False, default="UPLOADED")

    total_records = Column(Integer, default=0)
    valid_records = Column(Integer, default=0)
    anomaly_count = Column(Integer, default=0)

    uploaded_at = Column(
        TIMESTAMP, server_default=func.current_timestamp()
    )

    processed_at = Column(TIMESTAMP, nullable=True)