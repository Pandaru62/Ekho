from collections.abc import Generator

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

import ekho.models  # noqa: F401
from ekho.database.base import Base
from ekho.database.events import enable_foreign_keys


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