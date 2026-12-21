from collections.abc import Callable

from sqlalchemy.orm import Session

from ekho.models import Language, Theme, Word
from ekho.repositories import (
    LanguageRepository,
    ThemeRepository,
    WordRepository,
)


def test_get_language_by_code(
    test_session: Session,
    language_factory: Callable[...,Language]
) -> None:
    language_factory(code="fr", name="Français")
 
    test_session.commit()
    test_session.expunge_all()

    language_repo = LanguageRepository(test_session)

    language = language_repo.get_by_code("fr")

    assert language is not None
    assert language.code == "fr"
    assert language.name == "Français"

    assert language_repo.get_by_code("de") is None

def test_get_word_by_identity(
    test_session: Session,
    language_factory: Callable[...,Language],
    word_factory: Callable[...,Word]
) -> None:
    french = language_factory(code="fr", name="Français")
    word_factory(language=french,word="avocat",disambiguation="fruit")
    word_factory(language=french,word="avocat",disambiguation="profession")
    
    french_id = french.id
    
    test_session.commit()
    test_session.expunge_all()

    word_repo = WordRepository(test_session)

    avocat_fruit = word_repo.get_by_identity(language_id=french_id, word="avocat", disambiguation="fruit")
    avocat_profession = word_repo.get_by_identity(language_id=french_id, word="avocat", disambiguation="profession")
    
    assert avocat_fruit is not None
    assert avocat_profession is not None
    assert avocat_fruit.language_id == french_id
    assert avocat_fruit.word == "avocat"
    assert avocat_fruit.disambiguation == "fruit"
    assert avocat_profession.language_id == french_id
    assert avocat_profession.word == "avocat"
    assert avocat_profession.disambiguation == "profession"
    assert avocat_fruit.id != avocat_profession.id
    
    assert word_repo.get_by_identity(
        language_id=french_id,
        word="avocat",
        disambiguation="",
    ) is None
    
def test_get_words_by_language(
    test_session: Session,
    language_factory: Callable[...,Language],
    word_factory: Callable[...,Word]
) -> None:
    french = language_factory(code="fr", name="Français")
    greek = language_factory()
    word_factory(language=greek,word="cuisine",disambiguation="")
    word_factory(language=french,word="cuisine",disambiguation="")
    word_factory(language=french,word="maison",disambiguation="")
    
    french_id = french.id
    
    test_session.commit()
    test_session.expunge_all()

    wordRepo = WordRepository(test_session)

    french_words = wordRepo.get_by_language(french_id)
    
    assert all(
        word.language_id == french_id
        for word in french_words
    )
    
    assert len(french_words) == 2
    
    assert {word.word for word in french_words} == {
        "cuisine",
        "maison",
    }

    
def test_get_theme_children(
    test_session: Session,
    theme_factory: Callable[...,Theme],
)-> None:
    
    house = theme_factory(reference="house")
    kitchen = theme_factory(
        reference="kitchen",
        parent=house,
    )
    theme_factory(
        reference="bedroom",
        parent=house,
    )
    theme_factory(
        reference="kitchen_furniture",
        parent=kitchen,
    )
    theme_factory(reference="restaurant")
    
    parent_theme_id = house.id
    test_session.commit()
    test_session.expunge_all()
    
    theme_repo = ThemeRepository(test_session)
    
    children_themes = theme_repo.get_children(parent_theme_id)
    
    assert len(children_themes) == 2

    assert {
        theme.reference for theme in children_themes
    } == {"kitchen", "bedroom"}

    assert all(
        theme.parent_theme_id == parent_theme_id
        for theme in children_themes
    )