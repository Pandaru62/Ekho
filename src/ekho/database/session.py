from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from ekho.config import DATABASE_URL, STORAGE_DIR
from ekho.database.events import enable_foreign_keys

STORAGE_DIR.mkdir(parents=True, exist_ok=True)

engine = create_engine(
    DATABASE_URL,
    echo=True,
)

event.listen(
    engine,
    "connect",
    enable_foreign_keys,
)

SessionLocal = sessionmaker(bind=engine)