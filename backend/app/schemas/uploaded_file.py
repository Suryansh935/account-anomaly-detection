from pydantic import BaseModel, ConfigDict
from datetime import datetime

##Response coming from our dtabse will be converted to this format and used by our frontend via route defines in files.py
class UploadedFileResponse(BaseModel):

    file_id: str
    filename: str
    file_path: str
    status: str

    total_records: int
    valid_records: int
    anomaly_count: int

    uploaded_at: datetime
    processed_at: datetime | None

    model_config = ConfigDict(from_attributes=True)