from ekho.models import Language, Theme, ThemeTranslation, Word


def test_word_language_relationship() -> None:
    language = Language(
        code="el",
        name="Ελληνικά"
    )

    word = Word(
        word="Το σπίτι",
        disambiguation=""
    )

    # Associate the word with the language
    word.language = language
    
    # Verify both sides of the relationship
    assert word.language is language
    assert language.words == [word]



def test_language_words_relationship() -> None:
    language = Language(
        code="fr",
        name="Français"
    )

    word = Word(word="La maison")

    # Add the word to the language collection
    language.words.append(word)

    # Verify both sides of the relationship
    assert language.words == [word]
    assert word.language is language

def test_parent_child_theme() -> None:
    parent_theme = Theme(
        reference="house"
    )
    
    child_theme = Theme(
        reference="bedroom"
    )
    
    parent_theme.children.append(child_theme)
    
    assert parent_theme.children == [child_theme]
    assert child_theme.parent is parent_theme
    
def test_child_parent_theme() -> None:
    parent_theme = Theme(
        reference="house"
    )
    
    child_theme = Theme(
        reference="bedroom"
    )
    
    child_theme.parent = parent_theme
    
    assert child_theme.parent is parent_theme
    assert parent_theme.children == [child_theme]
    
    
def test_theme_translation() -> None:
    theme = Theme(
        reference="house"
    )
    
    language = Language(
        code="fr",
        name="Français"
    )
    
    translation = ThemeTranslation(
        label="maison"
    )
    
    translation.language = language
    translation.theme = theme
    
    assert translation.theme is theme
    assert translation.language is language
    assert theme.translations == [translation]
    assert language.theme_translations == [translation]
    
def test_translation_theme() -> None:
    theme = Theme(
        reference="house"
    )
    
    language = Language(
        code="fr",
        name="Français"
    )
    
    translation = ThemeTranslation(
        label="maison"
    )
    
    theme.translations.append(translation)
    language.theme_translations.append(translation)
    
    assert translation.theme is theme
    assert translation.language is language
    assert theme.translations == [translation]
    assert language.theme_translations == [translation]
    