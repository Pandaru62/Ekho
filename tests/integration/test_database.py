from sqlalchemy import inspect, select, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from ekho.models import Language


def test_database_connection(
    test_engine: Engine,
) -> None:
    with test_engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))

        assert result.scalar_one() == 1

def test_database_session(
    test_session: Session,
) -> None:
    result = test_session.execute(text("SELECT 1"))

    assert result.scalar_one() == 1
    

def test_database_foreign_keys_enabled(
    test_engine: Engine,
) -> None:
    with test_engine.connect() as connection:
        result = connection.execute(
            text("PRAGMA foreign_keys")
        )

        assert result.scalar_one() == 1
        
def test_database_tables(
    test_engine: Engine,
) -> None:
    inspector = inspect(test_engine)

    expected_tables = {
        "audio_resource",
        "language",
        "theme",
        "theme_translation",
        "word",
        "word_audio",
        "word_theme",
        "word_translation"
    }

    actual_tables = set(inspector.get_table_names())

    assert actual_tables == expected_tables

def test_database_write(
    test_session: Session,
) -> None:
    language = Language(
        code="el",
        name="Ελληνικά",
    )

    test_session.add(language)
    test_session.flush()
    
    language_id = language.id
    
    test_session.commit()
    test_session.expunge_all()

    stmt = select(Language).where(
        Language.code == "el"
    )

    saved_language = test_session.scalars(stmt).one()

    assert saved_language.id == language_id
    assert saved_language.code == "el"
    assert saved_language.name == "Ελληνικά"
    assert saved_language is not language
    
def test_database_isolation(
    test_session: Session,
) -> None:
    stmt = select(Language)

    languages = test_session.scalars(stmt).all()

    assert languages == []