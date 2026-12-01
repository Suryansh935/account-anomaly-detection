from app.database.connection import SessionLocal


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()








#3. Why is this useful?
#Imagine we create 10 API endpoints that need database access.

#Instead of writing this in every endpoint:
#We simply write:
  #def some_api(db: Session = Depends(get_db)):

#FastAPI handles the session lifecycle for us.

#Important: Every request gets its own database session. We don't share one global session across all requests.

#This is called Dependency Injection (DI), a feature FastAPI provides.
