from pydantic import BaseModel, ConfigDict
from datetime import datetime


class AnomalyResponse(BaseModel):

    anomaly_id: int
    file_id: str
    account_id: int | None
    csv_row_number: int
    anomaly_code: str
    description: str | None
    severity: str
    detected_at: datetime

    model_config = ConfigDict(from_attributes=True)