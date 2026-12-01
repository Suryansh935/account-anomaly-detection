from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.models.account import Account
from app.database.session import get_db
from app.models.uploaded_file import UploadedFile
from app.models.anomaly import Anomaly

router = APIRouter()

@router.get("/dashboard/metrics")
def get_dashboard_metrics(db:Session=Depends(get_db)):
    total_files=db.query(UploadedFile).count()
    total_accounts = db.query(Account).count()
    total_anomalies = db.query(Anomaly).count()
    high_severity = db.query(Anomaly).filter(
    Anomaly.severity == "HIGH").count()
    processing_files = db.query(UploadedFile).filter(
    UploadedFile.status == "PROCESSING").count()
    return{
        "total_files":total_files,
        "total_accounts": total_accounts,
        "total_anomalies": total_anomalies,
        "high_severity_anomalies": high_severity,
        "processing_files": processing_files


    }
