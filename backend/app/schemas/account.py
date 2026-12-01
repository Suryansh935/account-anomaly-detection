from pydantic import BaseModel, ConfigDict
from datetime import datetime
from decimal import Decimal


class AccountResponse(BaseModel):

    account_id: int
    file_id: str
    account_number: str
    account_holder: str
    account_type: str | None

    balance: Decimal
    currency: str
    account_status: str | None

    ifsc_code: str | None
    swift_code: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)