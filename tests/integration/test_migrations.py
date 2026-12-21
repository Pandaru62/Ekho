from alembic import command
from alembic.config import Config
from sqlalchemy import inspect
from sqlalchemy.engine import Connection

from ekho.database.base import Base


def test_migrations_upgrade_head(
    migration_config: tuple[Config, Connection],
) -> None:

    config, connection = migration_config

    # Arrange
    assert inspect(connection).get_table_names() == []

    # Act
    command.upgrade(config, "head")
    connection.commit()

    # Assert
    actual_tables = set(
        inspect(connection).get_table_names()
    )

    expected_tables = set(Base.metadata.tables) | {
        "alembic_version"
    }

    assert actual_tables == expected_tables

    command.check(config)
    connection.rollback()

def test_migrations_downgrade_and_reupgrade(
    migration_config: tuple[Config, Connection],
) -> None:

    config, connection = migration_config

    expected_tables = set(Base.metadata.tables) | {
        "alembic_version"
    }

    # Initial state
    assert inspect(connection).get_table_names() == []
    connection.rollback()

    # Upgrade
    command.upgrade(config, "head")
    connection.commit()

    assert set(
        inspect(connection).get_table_names()
    ) == expected_tables

    connection.rollback()

    # Downgrade
    command.downgrade(config, "base")
    connection.commit()

    assert set(
        inspect(connection).get_table_names()
    ) == {"alembic_version"}

    connection.rollback()

    # Reupgrade
    command.upgrade(config, "head")
    connection.commit()

    assert set(
        inspect(connection).get_table_names()
    ) == expected_tables

    connection.rollback()

    # Schema consistency
    command.check(config)
    connection.rollback()