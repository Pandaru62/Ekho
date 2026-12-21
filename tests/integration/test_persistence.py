from collections.abc import Callable
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from ekho.models import (
    AudioResource,
    Language,
    Theme,
    ThemeTranslation,
    Word,
    word_audio,
    word_translation,
)
from ekho.utils.hashing import compute_audio_hash


def test_persist_multiple_languages(
    test_session: Session,
    language_factory: Callable[...,Language]
) -> None:
    language_factory(code="fr", name="Français")
    language_factory(code="el", name="Ελληνικά")
 
    test_session.commit()
    test_session.expunge_all()

    languages = test_session.scalars(select(Language).order_by(Language.code)).all()

    assert len(languages) == 2
    assert languages[0].code == 'el'
    assert languages[0].name == 'Ελληνικά'
    assert languages[1].code == 'fr'
    assert languages[1].name == 'Français'

def test_persist_word(
    test_session: Session,
    language_factory: Callable[...,Language],
    word_factory: Callable[...,Word]
) -> None:
    greek = language_factory(code="el", name="Ελληνικά")
    word_factory(language=greek,word="Το σπίτι",disambiguation="")
    
    test_session.commit()
    test_session.expunge_all()

    language = test_session.scalars(select(Language)).one()
    word = test_session.scalars(select(Word)).one()
    language_id = language.id

    assert language.code == 'el'
    assert language.name == 'Ελληνικά'
    assert word.language is language
    assert word.language_id == language_id
    assert word.word == 'Το σπίτι'
    assert word.disambiguation == ''


def test_persist_multiple_words(
    test_session: Session,
    language_factory: Callable[...,Language],
    word_factory: Callable[...,Word]
) -> None:
    greek = language_factory(code="el", name="Ελληνικά")
    word_factory(language=greek,word="Το σπίτι",disambiguation="")
    word_factory(language=greek,word="Η οθόνη",disambiguation="")
    word_factory(language=greek,word="Το γραφείο",disambiguation="")
    
    test_session.commit()
    test_session.expunge_all()

    language = test_session.scalars(select(Language)).one()
    words = test_session.scalars(select(Word).order_by(Word.word)).all()

    assert language.code == "el"
    assert language.name == "Ελληνικά"

    assert len(words) == 3

    assert {word.word for word in words} == {
        "Το σπίτι",
        "Η οθόνη",
        "Το γραφείο",
    }

    assert {word.id for word in language.words} == {
        word.id for word in words
    }

    assert all(
        word.language_id == language.id
        for word in words
    )

def test_persist_homonyms(
    test_session: Session,
    language_factory: Callable[...,Language],
    word_factory: Callable[...,Word]
) -> None:
    french = language_factory(code="fr", name="Français")
    word_factory(language=french,word="avocat",disambiguation="fruit")
    word_factory(language=french,word="avocat",disambiguation="profession")
    
    test_session.commit()
    test_session.expunge_all()

    language = test_session.scalars(select(Language)).one()
    words = test_session.scalars(select(Word).order_by('disambiguation')).all()

    assert len(words) == 2
    assert language.code == 'fr'
    assert language.name == 'Français'
    
    assert {word.id for word in language.words} == {
        word.id for word in words
    }

    assert all(
        word.language_id == language.id
        for word in words
    )

    assert {
        (word.word, word.disambiguation)
        for word in words
    } == {
        ("avocat", "fruit"),
        ("avocat", "profession"),
    }


def test_persist_theme(
    test_session: Session,
    theme_factory: Callable[..., Theme]
) -> None:
    theme_factory(reference="house", parent=None)

    test_session.commit()
    test_session.expunge_all()

    theme = test_session.scalars(select(Theme)).one()
    
    assert theme.parent is None
    assert theme.parent_theme_id is None
    assert theme.reference == "house"
    assert theme.id is not None

def test_persist_theme_hierarchy(
    test_session: Session,
    theme_factory: Callable[..., Theme]
) -> None:
    house = theme_factory(reference="house", parent=None)
    theme_factory(reference="kitchen", parent=house)
    theme_factory(reference="bedroom", parent=house)
    theme_factory(reference="bathroom", parent=house)

    test_session.commit()
    test_session.expunge_all()
    
    themes = test_session.scalars(select(Theme).where(Theme.reference != 'house')).all()
    house_theme = test_session.scalars(select(Theme).where(Theme.reference == 'house')).one()
    
    assert len(themes) == 3
    house_id = house_theme.id
    
    assert house_theme.parent_theme_id is None
    assert house_theme.reference == 'house'
    
    assert {
        (theme.reference, theme.parent_theme_id)
        for theme in themes
    } == {
        ("kitchen", house_id),
        ("bedroom", house_id),
        ("bathroom", house_id)
    }
    
    assert len(house_theme.children) == 3

    assert {
        child.reference
        for child in house_theme.children
    } == {
        "kitchen",
        "bedroom",
        "bathroom",
    }

    assert all(
        theme.parent is house_theme
        for theme in themes
    )

def test_persist_theme_translations(
    test_session: Session,
    theme_factory: Callable[..., Theme],
    theme_translation_factory: Callable[..., ThemeTranslation],
    language_factory: Callable[..., Language]
) -> None:
    house_theme = theme_factory(reference="house", parent=None)
    french = language_factory(code="fr", name="Français")
    greek = language_factory(code="el", name="Ελληνικά")
    theme_translation_factory(theme=house_theme, language=greek, label="Το σπίτι")
    theme_translation_factory(theme=house_theme, language=french, label="La maison")

    test_session.commit()
    test_session.expunge_all()
    
    theme = test_session.scalars(select(Theme)).one()
    greek = test_session.scalars(select(Language).where(Language.code == 'el')).one()
    french = test_session.scalars(select(Language).where(Language.code == 'fr')).one()
    theme_translations = test_session.scalars(select(ThemeTranslation).order_by(ThemeTranslation.label)).all()
    theme_id = theme.id
    greek_id = greek.id
    french_id = french.id
    
    assert len(theme.translations) == 2
    
    assert {
        (themetr.label, themetr.theme_id, themetr.language_id)
        for themetr in theme_translations
    } == {
        ("La maison", theme_id, french_id),
        ("Το σπίτι", theme_id, greek_id),
    }
        
    assert all(
        translation.theme is theme
        for translation in theme_translations
    )

    assert {
        (translation.language.code, translation.label)
        for translation in theme.translations
    } == {
        ("fr", "La maison"),
        ("el", "Το σπίτι"),
    }
    
    assert len(greek.theme_translations) == 1
    assert len(french.theme_translations) == 1

    assert greek.theme_translations[0].theme is theme
    assert french.theme_translations[0].theme is theme


def test_persist_word_themes(
    test_session: Session,
    theme_factory: Callable[..., Theme],
    language_factory: Callable[..., Language],
    word_factory: Callable[..., Word]
) -> None:
    greek = language_factory(
        code="el",
        name="Ελληνικά",
    )
    kitchen = theme_factory(
        reference="kitchen",
        parent=None,
    )
    furniture = theme_factory(
        reference="furniture",
        parent=None,
    )
    word = word_factory(
        word="Το τραπέζι",
        language=greek,
        disambiguation="",
    )
    
    word.themes.extend([kitchen, furniture])

    test_session.commit()
    test_session.expunge_all()
    
    word = test_session.scalars(select(Word)).one()
    themes = test_session.scalars(select(Theme)).all()
        
    assert {theme.id for theme in word.themes} == {
        theme.id for theme in themes
    }
    
    assert word.word == "Το τραπέζι"

    assert len(word.themes) == 2

    assert {
        theme.reference
        for theme in word.themes
    } == {
        "kitchen",
        "furniture",
    }
    
    assert all(
        word in theme.words
        for theme in themes
    )


def test_persist_word_translations(
    test_session: Session,
    language_factory: Callable[..., Language],
    word_factory: Callable[..., Word]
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
    oikia = word_factory(
        word="οικία",
        language=greek,
        disambiguation="",
    )
    if maison.id < spiti.id:
        maison.translations_as_first.append(spiti)
    else:
        maison.translations_as_second.append(spiti)
        
    if maison.id < oikia.id:
        maison.translations_as_first.append(oikia)
    else:
        maison.translations_as_second.append(oikia)

    test_session.commit()
    test_session.expunge_all()
    
    
    words = test_session.scalars(select(Word)).all()
    word_translations = test_session.execute(select(word_translation)).all()
    word_maison = test_session.scalars(select(Word).where(Word.word == 'maison')).one()
    word_oikia = test_session.scalars(select(Word).where(Word.word == 'οικία')).one()
    word_spiti = test_session.scalars(select(Word).where(Word.word == 'σπίτι')).one()
    
    assert len(words) == 3
    assert len(word_translations) == 2
    assert len(word_maison.translations) == 2
    assert word_maison in word_oikia.translations
    assert word_maison in word_spiti.translations
    assert word_oikia not in word_spiti.translations
    assert word_spiti not in word_oikia.translations
    
    assert {
        (row.word_1_id, row.word_2_id)
        for row in word_translations
    } == {
        tuple(sorted((word_maison.id, word_spiti.id))),
        tuple(sorted((word_maison.id, word_oikia.id))),
    }
    
    assert {word.id for word in word_maison.translations} == {
        word_spiti.id,
        word_oikia.id,
    }

    assert {word.id for word in word_spiti.translations} == {
        word_maison.id,
    }

    assert {word.id for word in word_oikia.translations} == {
        word_maison.id,
    }
    

def test_persist_audio_resource(
    test_session: Session,
    audio_resource_factory: Callable[..., AudioResource],
) -> None:
    audio_resource_factory()

    test_session.commit()
    test_session.expunge_all()
    
    audio_resource = test_session.scalars(select(AudioResource)).one()
    expected_hash = compute_audio_hash(
        text="Το σπίτι",
        rate_percent=-30,
        provider="edge-tts",
        voice="el-GR-NestorasNeural",
    )
      
    assert audio_resource.id is not None
    assert audio_resource.text == "Το σπίτι"
    assert audio_resource.provider == "edge-tts"
    assert audio_resource.voice == "el-GR-NestorasNeural"
    assert audio_resource.rate_percent == -30
    assert audio_resource.duration_ms == 1500
    assert audio_resource.hash == expected_hash
    assert audio_resource.file_path == f"audio/{expected_hash}.mp3"
    
def test_persist_audio_created_at(
    test_session: Session,
    audio_resource_factory: Callable[..., AudioResource],
) -> None:
    audio_resource_factory()

    test_session.commit()
    test_session.expunge_all()
    
    audio_resource = test_session.scalars(select(AudioResource)).one()
    
    assert audio_resource.created_at is not None
    assert isinstance(audio_resource.created_at, datetime)

def test_persist_word_multiple_audios(
    test_session: Session,
    word_factory: Callable[..., Word],
    language_factory: Callable[...,Language],
    audio_resource_factory: Callable[...,AudioResource]
) -> None:
    greek = language_factory(
        code="el",
        name="Ελληνικά",
    )
    word = word_factory(
        word="Το σπίτι",
        language=greek,
        disambiguation="",
    )
    audio_slow = audio_resource_factory()
    audio_normal = audio_resource_factory(rate_percent=0)
    audio_fast = audio_resource_factory(rate_percent=20)
    
    word.audios.extend([audio_slow, audio_normal, audio_fast])

    test_session.commit()
    test_session.expunge_all()
    
    spiti_word = test_session.scalars(select(Word)).one()
    audios = test_session.scalars(select(AudioResource)).all()
    word_audios = test_session.execute(select(word_audio)).all()
        
    assert {audio.id for audio in spiti_word.audios} == {
        audio.id for audio in audios
    }
    
    assert spiti_word.word == "Το σπίτι"

    assert len(spiti_word.audios) == 3
    assert len(word_audios) == 3

    assert {
        audio.rate_percent
        for audio in spiti_word.audios
    } == {
        -30,
        0,
        20
    }
    
    assert len({
        audio.hash
        for audio in audios
    }) == 3

    assert all(
        spiti_word in audio.words
        for audio in audios
    )
    
    assert {
        (row.word_id, row.audio_id)
        for row in word_audios
    } == {
        (spiti_word.id, audio.id)
        for audio in audios
    }

   
def test_persist_shared_audio(
    test_session: Session,
    word_factory: Callable[..., Word],
    language_factory: Callable[...,Language],
    audio_resource_factory: Callable[...,AudioResource]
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
    
    test_session.commit()
    test_session.expunge_all()
    
    words = test_session.scalars(select(Word)).all()
    single_audio = test_session.scalars(select(AudioResource)).one()
    
    assert len(words) == 2

    assert {
        (word.word, word.disambiguation)
        for word in words
    } == {
        ("avocat", "fruit"),
        ("avocat", "profession"),
    }
    
    assert single_audio.text == "avocat"
    assert single_audio.voice == "fr-FR-DeniseNeural"

    for word in words:
        assert len(word.audios) == 1
        assert single_audio in word.audios
        
    assert len(single_audio.words) == 2

    assert len(single_audio.words) == 2

    assert {word.id for word in single_audio.words} == {
        word.id for word in words
    }