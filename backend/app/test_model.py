from app.models.processing_job import ProcessingJob

print("Table name:", ProcessingJob.__tablename__)
print("Columns:")

for column in ProcessingJob.__table__.columns:
    print(column.name, column.type)