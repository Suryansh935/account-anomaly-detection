from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.routes.files import router as files_router
from app.routes.anomalies import router as anomalies_router
from app.routes.dashboard import router as dashboard_router
from app.database.session import get_db
from app.routes.accounts import router as accounts_router
from contextlib import asynccontextmanager
from app.services.file_watcher import start_file_watcher, observer
from app.workers.worker import start_workers
from app.workers.worker import start_workers, recover_pending_jobs
@asynccontextmanager
async def lifespan(app: FastAPI):
    
    recover_pending_jobs()
    start_workers()
    start_file_watcher()

    try:
        yield
    finally:
        observer.stop()
        observer.join()
        print("File watcher stopped")

app = FastAPI(lifespan=lifespan)

app.include_router(files_router)
app.include_router(anomalies_router)
app.include_router(dashboard_router)
app.include_router(accounts_router)

@app.get("/test-db")
def test_db(db: Session = Depends(get_db)):

    result = db.execute(text("SELECT DATABASE()"))

    database_name = result.scalar()

    return {
        "message": "Database connected successfully",
        "database": database_name
    }