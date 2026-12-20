from collections.abc import Callable

import pytest
from sqlalchemy import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ekho.models import (
    AudioResource,
    Language,
    Theme,
    ThemeTranslation,
    Word,
    word_translation,
)

# UNIQUE Constraints

def test_duplicate_language_code(
    test_session: Session,
    language_factory: Callable[..., Language],
) -> None:

    # Arrange
    language_factory(
        code="el",
        name="Ελληνικά",
    )

    # Act / Assert
    with pytest.raises(IntegrityError):
        language_factory(
            code="el",
            name="Grec",
        )

    test_session.rollback()

def test_duplicate_word(
    test_session: Session,
    language_factory: Callable[..., Language],
    word_factory: Callable[..., Word],
) -> None:

    # Arrange
    greek = language_factory(
        code="el",
        name="Ελληνικά",
    )
    
    word_factory(
        language=greek,
        word="Το σπίτι",
        disambiguation="",
    )

    # Act / Assert
    with pytest.raises(IntegrityError):
        word_factory(
            language=greek,
            word="Το σπίτι",
            disambiguation="",
        )

    test_session.rollback()

def test_duplicate_theme_reference(
    test_session: Session,
    theme_factory: Callable[..., Theme],
) -> None:

    # Arrange
    theme_factory(reference="house", parent=None)

    # Act / Assert
    with pytest.raises(IntegrityError):
        theme_factory(reference="house", parent=None)

    test_session.rollback()

def test_duplicate_audio_hash(
    test_session: Session,
    audio_resource_factory: Callable[..., AudioResource],
) -> None:

    # Arrange
    audio_resource_factory(
        duration_ms=1000
    )

    # Act / Assert
    with pytest.raises(IntegrityError):
        audio_resource_factory(duration_ms=1200)

    test_session.rollback()

def test_duplicate_theme_translation(
    test_session: Session,
    theme_factory: Callable[..., Theme],
    theme_translation_factory: Callable[..., ThemeTranslation],
    language_factory: Callable[..., Language]
) -> None:

    # Arrange
    house_theme = theme_factory(reference="house", parent=None)
    french = language_factory(code="fr", name="Français")
    theme_translation_factory(theme=house_theme, language=french, label="La maison")
    

    # Act / Assert
    with pytest.raises(IntegrityError):
        theme_translation_factory(theme=house_theme, language=french, label="L'habitation")

    test_session.rollback()

# CHECK Constraints

@pytest.mark.parametrize("duration_ms", [0, -1500])
def test_invalid_audio_duration(
    test_session: Session,
    audio_resource_factory: Callable[..., AudioResource],
    duration_ms: int,
) -> None:

    with pytest.raises(IntegrityError):
        audio_resource_factory(
            duration_ms=duration_ms
        )

    test_session.rollback()

def test_theme_cannot_be_own_parent(
    test_session: Session,
    theme_factory: Callable[..., Theme],
) -> None:

    theme = theme_factory(reference="house", parent=None)

    theme.parent_theme_id = theme.id

    with pytest.raises(IntegrityError):
        test_session.flush()

    test_session.rollback()

@pytest.mark.parametrize("test_ids", ["reverse", "same"])
def test_invalid_word_translation_order(
    test_session: Session,
    language_factory: Callable[..., Language],
    word_factory: Callable[..., Word],
    test_ids: str
) -> None:
    
    greek = language_factory(
        code="el",
        name="Ελληνικά",
    )
    french = language_factory(
        code="fr",
        name="Français",
    )
    maison = word_factory(
        word="maison",
        language=french,
        disambiguation="",
    )
    spiti = word_factory(
        word="σπίτι",
        language=greek,
        disambiguation="",
    )

    if test_ids == "reverse":
        word_1_id = max(maison.id, spiti.id)
        word_2_id = min(maison.id, spiti.id)
    else:
        word_1_id = maison.id
        word_2_id = maison.id

    with pytest.raises(IntegrityError):
        test_session.execute(
            insert(word_translation).values(
                word_1_id=word_1_id,
                word_2_id=word_2_id,
            )
        )

    test_session.rollback()

# CHECK Foreign Key - Not Null
def test_word_invalid_language(
    test_session: Session
) -> None:
    
    with pytest.raises(IntegrityError):
        word = Word(
            word="Το σπίτι",
            language_id=999,
            disambiguation="",
        )

        test_session.add(word)
        test_session.flush()

    test_session.rollback()

def test_word_without_language(
    test_session: Session
) -> None:
    
    with pytest.raises(IntegrityError):
        word = Word(
            word="Το σπίτι",
            language=None,
            disambiguation="",
        )

        test_session.add(word)
        test_session.flush()

    test_session.rollback()

