
import threading
from datetime import datetime
from app.models.account import Account
from app.models.anomaly import Anomaly
from app.services.csv_processor import process_accounts_csv
from app.workers.queue import task_queue
from app.database.connection import SessionLocal
from app.models.processing_job import ProcessingJob
from app.models.uploaded_file import UploadedFile


def worker():

    worker_id = threading.current_thread().name

    while True:

        job = task_queue.get()
        db=None
    
        try:
            if db is None:
                db = SessionLocal()
            print(f"{worker_id} picked up job:", job)

            job_record = db.query(ProcessingJob).filter(
                ProcessingJob.job_id == job["job_id"]
            ).first()

            if job_record is None:
                raise Exception("Processing job not found in database")

            file_record = db.query(UploadedFile).filter(
                UploadedFile.file_id == job["file_id"]
            ).first()

            if file_record is None:
                raise Exception("Uploaded file not found in database")

            if job_record.status == "COMPLETED":
                print("Job already completed. Skipping.")
                continue

            

            # Mark job and file as processing
            job_record.status = "PROCESSING"
            job_record.worker_id = worker_id
            job_record.started_at = datetime.now()

            file_record.status = "PROCESSING"

            db.commit()

            print(f"{worker_id} started processing")

            valid_accounts, anomalies = process_accounts_csv(job["file_path"])

            print("Total valid accounts:", len(valid_accounts))
            print("Total anomalies:", len(anomalies))

            for account in valid_accounts:

                account_record = Account(
                    file_id=job["file_id"],
                    account_number=account["account_number"],
                    account_holder=account["account_holder"],
                    account_type=account["account_type"],
                    balance=account["balance"],
                    currency=account["currency"],
                    account_status=account["account_status"],
                    ifsc_code=account["ifsc_code"]
                )

                db.add(account_record)

            db.flush()

            for anomaly in anomalies:

                anomaly_record = Anomaly(
                    file_id=job["file_id"],
                    csv_row_number=anomaly["row_number"],
                    anomaly_code=anomaly["code"],
                    description=anomaly["description"]
                )

                db.add(anomaly_record)
                
            file_record.total_records = len(valid_accounts) + len({
                anomaly["row_number"] for anomaly in anomalies
            })

            file_record.valid_records = len(valid_accounts)
            file_record.anomaly_count = len(anomalies)

            # Mark processing as completed
            job_record.status = "COMPLETED"
            job_record.completed_at = datetime.now()

            file_record.status = "COMPLETED"
            file_record.processed_at = datetime.now()

            db.commit()

            print(f"{worker_id} completed processing successfully")

        except Exception as e:
            if db:
                db.rollback()
            

            print(f"{worker_id} encountered an error:", e)

            try:
                if db is None:
                    db=SessionLocal()
        
                job_record = db.query(ProcessingJob).filter(
                    ProcessingJob.job_id == job["job_id"]
                ).first()

                file_record = db.query(UploadedFile).filter(
                    UploadedFile.file_id == job["file_id"]
                ).first()

                if job_record:
                    job_record.status = "FAILED"
                    job_record.error_message = str(e)
                    job_record.completed_at = datetime.now()

                if file_record:
                    file_record.status = "FAILED"

                db.commit()

            except Exception as db_error:

                if db:
                    db.rollback()

                print("Could not update failure status:", db_error)

        finally:
            if db:
                db.close()
            task_queue.task_done()



def recover_pending_jobs():

    db = SessionLocal()

    try:
        pending_jobs = db.query(ProcessingJob).filter(
            ProcessingJob.status.in_(["QUEUED", "PROCESSING"])
        ).all()

        jobs_to_enqueue = []

        for job in pending_jobs:
            file_record = db.query(UploadedFile).filter(
                UploadedFile.file_id == job.file_id
            ).first()

            if job.status == "PROCESSING":
                job.status = "QUEUED"
                job.worker_id = None
                job.started_at = None

            if file_record:
                jobs_to_enqueue.append({
                    "job_id": job.job_id,
                    "file_id": job.file_id,
                    "file_path": file_record.file_path
                })

        db.commit()

        for job in jobs_to_enqueue:
            task_queue.put(job)

        print(f"Recovered {len(jobs_to_enqueue)} pending jobs")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()



def start_workers():

    for i in range(2):

        thread = threading.Thread(
            target=worker,
            name=f"Worker-{i+1}",
            daemon=True
        )

        thread.start()

        print(f"Worker-{i+1} started")
