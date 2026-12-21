from collections.abc import Callable, Generator
from pathlib import Path

import pytest
from alembic.config import Config
from sqlalchemy import create_engine, event
from sqlalchemy.engine import Connection, Engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

import ekho.models  # noqa: F401
from ekho.config import BASE_DIR
from ekho.database.base import Base
from ekho.database.events import enable_foreign_keys
from ekho.models import AudioResource, Language, Theme, ThemeTranslation, Word
from ekho.utils.hashing import compute_audio_hash


@pytest.fixture
def test_engine() -> Generator[Engine]:
    engine = create_engine(
        "sqlite:///:memory:",
        poolclass=StaticPool,
    )

    try:
        event.listen(
            engine,
            "connect",
            enable_foreign_keys,
        )

        Base.metadata.create_all(bind=engine)

        yield engine

    finally:
        engine.dispose()


@pytest.fixture
def test_session(
    test_engine: Engine,
) -> Generator[Session]:
    with Session(bind=test_engine) as session:
        yield session
        
@pytest.fixture
def language_factory(
    test_session: Session,
) -> Callable[..., Language]:

    def create_language(
        code: str = "el",
        name: str = "Ελληνικά",
    ) -> Language:

        language = Language(
            code=code,
            name=name,
        )

        test_session.add(language)
        test_session.flush()

        return language

    return create_language

@pytest.fixture
def word_factory(
    test_session: Session,
) -> Callable[..., Word]:
    
    def create_word(
        language: str = "el",
        word: str = "Το σπίτι",
        disambiguation: str = ""
    ) -> Word:

        word = Word(
            language=language,
            word=word,
            disambiguation=disambiguation
        )

        test_session.add(word)
        test_session.flush()

        return word

    return create_word


@pytest.fixture
def theme_factory(
    test_session: Session,
) -> Callable[..., Theme]:
    
    def create_theme(
        reference: str = "house",
        parent: Theme | None = None
    ) -> Word:

        theme = Theme(
            reference=reference,
            parent=parent
        )

        test_session.add(theme)
        test_session.flush()

        return theme

    return create_theme


@pytest.fixture
def theme_translation_factory(
    test_session: Session,
) -> Callable[..., ThemeTranslation]:
    
    def create_theme_translation(
        theme: Theme,
        language: Language,
        label: str
    ) -> ThemeTranslation:

        theme_translation = ThemeTranslation(
            theme=theme,
            language=language,
            label=label
        )

        test_session.add(theme_translation)
        test_session.flush()

        return theme_translation

    return create_theme_translation



@pytest.fixture
def audio_resource_factory(
    test_session: Session,
) -> Callable[..., AudioResource]:
    
    def create_audio_resource(
        text: str = "Το σπίτι",
        provider: str = "edge-tts",
        voice: str = "el-GR-NestorasNeural",
        rate_percent: int = -30,
        duration_ms: int = 1500
    ) -> AudioResource:

        # 1. Calculer le hash
        audio_hash = compute_audio_hash(
            text=text,
            rate_percent=rate_percent,
            provider=provider,
            voice=voice
        )

        # 2. Construire le chemin du fichier
        file_path = f"audio/{audio_hash}.mp3"

        # 3. Instancier AudioResource
        audio_resource = AudioResource(
            text=text,
            provider=provider,
            voice=voice,
            rate_percent=rate_percent,
            duration_ms=duration_ms,
            file_path=file_path,
            hash=audio_hash
        )

        # 4. Ajouter et flusher
        test_session.add(audio_resource)
        test_session.flush()

        # 5. Retourner l'entité
        return audio_resource

    return create_audio_resource

def test_example(tmp_path: Path):
    file_path = tmp_path / "example.txt"

    file_path.write_text("Hello Ekho")

    assert file_path.exists()
    
@pytest.fixture
def migration_config(
    tmp_path: Path,
) -> Generator[tuple[Config, Connection]]:

    database_path = tmp_path / "migrations.db"

    engine = create_engine(
        f"sqlite:///{database_path.as_posix()}"
    )

    try:
        event.listen(
            engine,
            "connect",
            enable_foreign_keys,
        )

        config = Config(str(BASE_DIR / "alembic.ini"))

        config.set_main_option(
            "script_location",
            str(BASE_DIR / "migrations"),
        )

        with engine.connect() as connection:
            config.attributes["connection"] = connection

            yield config, connection

    finally:
        engine.dispose()