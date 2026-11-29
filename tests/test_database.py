from sqlalchemy import text
from ekho.database.session import engine, SessionLocal

def test_connection() -> None:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        assert result.scalar_one() == 1
        
def test_session() -> None:
    with SessionLocal() as session:
        result = session.execute(text("SELECT 1"))
        assert result.scalar_one() == 1

def test_foreign_keys() -> None:
    with engine.connect() as connection:
        result = connection.execute(text("PRAGMA foreign_keys"))
        enabled = result.scalar_one()
        assert enabled == 1, "Foreign keys are disabled"
        print("Foreign keys enabled")