import os
import uuid
from pathlib import Path
from fastapi import UploadFile


BASE_DIR = Path(__file__).resolve().parents[2]
UPLOAD_DIR = BASE_DIR / "input_files"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


#- Path(__file__) identifies the current Python file.
#- parents[2] takes us from app/services/file_service.py to the backend directory.
#- mkdir(..., exist_ok=True) automatically creates input_files/ if it doesn't exist.
#- uuid.uuid4() generates a unique ID for every uploaded file.
#- We save files in chunks of 1 MB instead of loading the entire file into memory.
#- We return the file ID, filename, and saved path.

async def save_uploaded_file(file: UploadFile):

    file_id = str(uuid.uuid4())

    file_extension = Path(file.filename).suffix

    saved_filename = f"{file_id}{file_extension}"

    file_path = UPLOAD_DIR / saved_filename
    temp_path = UPLOAD_DIR / (saved_filename + ".part")

    with open(temp_path, "wb") as buffer:

        while chunk := await file.read(1024 * 1024):
            buffer.write(chunk)

    temp_path.replace(file_path)

    return file_id, saved_filename, str(file_path)