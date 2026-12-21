from collections.abc import Callable

import pytest
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ekho.models import (
    AudioResource,
    Language,
    Theme,
    ThemeTranslation,
    Word,
    word_audio,
    word_theme,
)


def test_cannot_delete_language_with_words(
    test_session: Session,
    language_factory: Callable[..., Language],
    word_factory: Callable[..., Word],
) -> None:

    greek = language_factory()
    word_factory(language=greek)

    language_id = greek.id

    test_session.commit()

    with pytest.raises(IntegrityError):
        test_session.execute(
            delete(Language).where(
                Language.id == language_id
            )
        )

    test_session.rollback()

    assert test_session.get(Language, language_id) is not None
    assert len(test_session.scalars(select(Word)).all()) == 1

def test_cannot_delete_parent_theme(
    test_session: Session,
    theme_factory: Callable[..., Theme],
) -> None:

    parent_theme = theme_factory(reference="house")
    theme_factory(reference="kitchen", parent=parent_theme)

    parent_theme_id = parent_theme.id

    test_session.commit()

    with pytest.raises(IntegrityError):
        test_session.execute(
            delete(Theme).where(
                Theme.id == parent_theme_id
            )
        )

    test_session.rollback()

    assert test_session.get(Theme, parent_theme_id) is not None
    assert len(test_session.scalars(select(Theme)).all()) == 2
    

def test_delete_theme_cascades(
    test_session: Session,
    theme_factory: Callable[..., Theme],
    language_factory: Callable[..., Language],
    theme_translation_factory: Callable[..., ThemeTranslation],
    word_factory: Callable[..., Word]
) -> None:

    greek = language_factory()
    theme = theme_factory(reference="house")
    theme_tr = theme_translation_factory(theme=theme, language=greek, label="σπίτι")
    spiti = word_factory(language=greek)
    spiti.themes.append(theme)

    theme_id = theme.id
    word_id = spiti.id
    language_id = greek.id

    test_session.commit()

    test_session.execute(
        delete(Theme).where(
           Theme.id == theme_id
        )
    )
    
    
    test_session.commit()
    test_session.expunge_all()

    # Le thème a disparu
    assert test_session.get(Theme, theme_id) is None

    # Ses traductions ont disparu
    assert test_session.scalars(
        select(ThemeTranslation)
    ).all() == []

    # Ses associations ont disparu
    assert test_session.execute(
        select(word_theme)
    ).all() == []

    # Le mot est conservé
    assert test_session.get(Word, word_id) is not None

    # La langue est conservée
    assert test_session.get(Language, language_id) is not None


def test_delete_word_preserves_audio(
    test_session: Session,
    audio_resource_factory: Callable[..., AudioResource],
    language_factory: Callable[..., Language],
    word_factory: Callable[..., Word]
) -> None:

    french = language_factory(code="fr", name="Français")
    fruit = word_factory(language=french,word="avocat",disambiguation="fruit")
    profession = word_factory(language=french,word="avocat",disambiguation="profession")
    audio = audio_resource_factory(
        text = "avocat",
        provider = "edge-tts",
        voice = "fr-FR-DeniseNeural",
        rate_percent = -30,
        duration_ms = 1500
    )
    fruit.audios.append(audio)
    profession.audios.append(audio)

    fruit_id = fruit.id
    profession_id = profession.id
    audio_id = audio.id

    test_session.commit()

    test_session.execute(
        delete(Word).where(
           Word.id == fruit_id
        )
    )  
    
    test_session.commit()
    test_session.expunge_all()

    # Le mot a disparu
    assert test_session.get(Word, fruit_id) is None

    # Ses associations ont disparu
    assert test_session.execute(
        select(word_audio)
    ).all() == [(profession_id, audio_id)]

    # L'audio est conservé
    assert test_session.get(AudioResource, audio_id) is not None

    # L'autre mot est conservé
    assert test_session.get(Word, profession_id) is not None


def test_delete_audio_preserves_words(
    test_session: Session,
    audio_resource_factory: Callable[..., AudioResource],
    language_factory: Callable[..., Language],
    word_factory: Callable[..., Word]
) -> None:

    french = language_factory(code="fr", name="Français")
    fruit = word_factory(language=french,word="avocat",disambiguation="fruit")
    profession = word_factory(language=french,word="avocat",disambiguation="profession")
    audio = audio_resource_factory(
        text = "avocat",
        provider = "edge-tts",
        voice = "fr-FR-DeniseNeural",
        rate_percent = -30,
        duration_ms = 1500
    )
    fruit.audios.append(audio)
    profession.audios.append(audio)

    fruit_id = fruit.id
    profession_id = profession.id
    audio_id = audio.id

    test_session.commit()

    test_session.execute(
        delete(AudioResource).where(
           AudioResource.id == audio_id
        )
    )  
    
    test_session.commit()
    test_session.expunge_all()

    # L'audio a disparu
    assert test_session.get(AudioResource, audio_id) is None

    # Ses associations ont disparu
    assert test_session.execute(
        select(word_audio)
    ).all() == []

    # Les mots sont conservés
    assert test_session.get(Word, fruit_id) is not None
    assert test_session.get(Word, profession_id) is not None
    
