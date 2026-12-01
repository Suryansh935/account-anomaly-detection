from sqlalchemy import Column, BigInteger, CHAR, String, DECIMAL, TIMESTAMP, ForeignKey, func
from app.database.connection import Base


class Account(Base):
    __tablename__ = "accounts"

    account_id = Column(BigInteger, primary_key=True, autoincrement=True)

    file_id = Column(
        CHAR(36),
        ForeignKey("uploaded_files.file_id", ondelete="CASCADE"),
        nullable=False
    )

    account_number = Column(String(50), nullable=False)
    account_holder = Column(String(100), nullable=False)
    account_type = Column(String(30))

    balance = Column(DECIMAL(18, 4), nullable=False)
    currency = Column(String(3), nullable=False)

    account_status = Column(String(30))
    ifsc_code = Column(String(20))
    swift_code = Column(String(20))

    created_at = Column(
        TIMESTAMP,
        server_default=func.current_timestamp()
    )