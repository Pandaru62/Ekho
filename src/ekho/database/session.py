
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker

from ekho.config import DATABASE_URL, STORAGE_DIR


STORAGE_DIR.mkdir(parents=True, exist_ok=True)

engine = create_engine(DATABASE_URL, echo=True)

@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    try:
        cursor.execute("PRAGMA foreign_keys=ON")
    finally:
        cursor.close()

# Create the session factory
SessionLocal = sessionmaker(bind=engine)
