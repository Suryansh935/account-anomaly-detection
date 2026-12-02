from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.uploaded_file import UploadedFile
from app.schemas.uploaded_file import UploadedFileResponse
from fastapi import APIRouter, Depends, HTTPException
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from pathlib import Path
from app.services.file_service import save_uploaded_file


router = APIRouter()


@router.get("/files", response_model=list[UploadedFileResponse])
def get_uploaded_files(db: Session = Depends(get_db)):

    files = db.query(UploadedFile).all()

    return files


@router.get("/files/{file_id}", response_model=UploadedFileResponse)
def get_file_by_id(file_id: str, db: Session = Depends(get_db)):

    file = db.query(UploadedFile).filter(
        UploadedFile.file_id == file_id
    ).first()

    if file is None:
        raise HTTPException(
            status_code=404,
            detail="File not found"
        )

    return file



@router.post("/files/upload")
async def upload_file(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are allowed"
        )

    file_id, saved_filename, file_path = await save_uploaded_file(file)

    return {
        "message": "File uploaded successfully",
        "file_id": file_id,
        "filename": saved_filename,
        "file_path": file_path
    }