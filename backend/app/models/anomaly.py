from sqlalchemy import (
    Column, BigInteger, CHAR, Integer,
    String, Text, TIMESTAMP, ForeignKey, func
)

from app.database.connection import Base


class Anomaly(Base):
    __tablename__ = "anomalies"

    anomaly_id = Column(BigInteger, primary_key=True, autoincrement=True)

    file_id = Column(
        CHAR(36),
        ForeignKey("uploaded_files.file_id", ondelete="CASCADE"),
        nullable=False
    )

    account_id = Column(
        BigInteger,
        ForeignKey("accounts.account_id", ondelete="SET NULL"),
        nullable=True
    )

    csv_row_number = Column(Integer, nullable=False)
    anomaly_code = Column(String(100), nullable=False)
    description = Column(Text)

    severity = Column(String(20), default="MEDIUM")

    detected_at = Column(
        TIMESTAMP,
        server_default=func.current_timestamp()
    )