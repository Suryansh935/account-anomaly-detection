
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pathlib import Path

from app.database.connection import SessionLocal
from app.models.uploaded_file import UploadedFile
from app.models.processing_job import ProcessingJob
from app.workers.queue import task_queue
import uuid


BASE_DIR = Path(__file__).resolve().parents[2]
UPLOAD_DIR = BASE_DIR / "input_files"


class CSVFileHandler(FileSystemEventHandler):

    def handle_csv(self, file_path):


        db = SessionLocal()
        file_id = file_path.stem

        try:
            existing_file = db.query(UploadedFile).filter(
                UploadedFile.file_id == file_id
            ).first()

            if existing_file:
                print("File already registered. Skipping duplicate event.")
                return
            uploaded_file = UploadedFile(
                file_id=file_id,
                filename=file_path.name,
                file_path=str(file_path),
                status="UPLOADED"
            )

            db.add(uploaded_file)

            # Insert the uploaded file before creating its job
            db.flush()
            job_id = str(uuid.uuid4())
            job = ProcessingJob(
                job_id=job_id,
                file_id=file_id,
                status="QUEUED",
                retry_count=0
            )

            db.add(job)

            db.commit()
            task_queue.put({
                "job_id": job_id,
                "file_id": file_id,
                "file_path": str(file_path)
            })

            print("Job added to worker queue")

            print("File registered successfully in database")
            print("Processing job created successfully")

        except Exception as e:
            db.rollback()
            print("Error registering file:", e)

        finally:
            db.close()

    def on_created(self, event):

        if event.is_directory:
            return

        file_path = Path(event.src_path)

        if file_path.suffix.lower() == ".csv":
            self.handle_csv(file_path)

    def on_moved(self, event):

        if event.is_directory:
            return

        file_path = Path(event.dest_path)

        if file_path.suffix.lower() == ".csv":
            self.handle_csv(file_path)


observer = Observer()



def start_file_watcher():

    event_handler = CSVFileHandler()

    observer.schedule(
        event_handler,
        str(UPLOAD_DIR),
        recursive=False
    )

    observer.start()

    print("File watcher started...")
