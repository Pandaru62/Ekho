from ekho.models import Language, Word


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
