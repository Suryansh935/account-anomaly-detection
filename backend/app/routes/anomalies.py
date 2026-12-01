from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.anomaly import Anomaly
from app.schemas.anomaly import AnomalyResponse


router = APIRouter()


@router.get("/anomalies", response_model=list[AnomalyResponse])
def get_anomalies(db: Session = Depends(get_db)):

    anomalies = db.query(Anomaly).all()

    return anomalies

@router.get("/files/{file_id}/anomalies", response_model=list[AnomalyResponse])
def get_anomalies_by_file(file_id: str, db: Session = Depends(get_db)):

    anomalies = db.query(Anomaly).filter(
        Anomaly.file_id == file_id
    ).all()

    return anomalies

@router.get("/severity/anomalies",response_model=list[AnomalyResponse])
def get_anamolies_by_severity(severity:str,db:Session=Depends(get_db)):
    anomalies=db.query(Anomaly).filter(
        Anomaly.severity==severity
    ).all()

    return anomalies