from ekho.models import AudioResource, Language, Theme, ThemeTranslation, Word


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
    
def test_word_theme() -> None:
    word = Word(
        word="Το σπίτι",
        disambiguation=""
    )
    
    theme = Theme(
        reference="house"
    )
    
    word.themes.append(theme)

    assert word.themes == [theme]
    assert theme.words == [word]
    
def test_theme_word() -> None:
    word = Word(
        word="Το σπίτι",
        disambiguation=""
    )
    
    theme = Theme(
        reference="house"
    )
    
    theme.words.append(word)

    assert theme.words == [word]
    assert word.themes == [theme]
    
def test_word_has_themes() -> None:
    word = Word(
        word="Το σπίτι",
        disambiguation=""
    )
    
    theme1 = Theme(
        reference="house"
    )
    theme2 = Theme(
        reference="building"
    )
    
    word.themes.append(theme1)
    word.themes.append(theme2)

    assert word.themes == [theme1, theme2]
    assert theme1.words == [word]
    assert theme2.words == [word]
    
def test_remove_word_theme_association() -> None:
    word = Word(
        word="Το σπίτι",
        disambiguation=""
    )
    
    theme1 = Theme(
        reference="house"
    )
    theme2 = Theme(
        reference="building"
    )
    
    word.themes.append(theme1)
    word.themes.append(theme2)

    assert word.themes == [theme1, theme2]
    assert theme1.words == [word]
    assert theme2.words == [word]
    
    word.themes.remove(theme1)
    
    assert word.themes == [theme2]
    assert theme1.words == []
    assert theme2.words == [word]

def test_word_translation_as_first() -> None:
    
    word_gr = Word(
        word="Το σπίτι",
        disambiguation="",
    )
    
    word_fr = Word(
        word="La maison",
        disambiguation=""
    )
    
    word_gr.translations_as_first.append(word_fr)

    assert word_gr.translations_as_first == [word_fr]
    assert word_fr in word_gr.translations
    assert word_fr.translations_as_second == [word_gr]
    assert word_gr in word_fr.translations
    
def test_word_translation_as_second() -> None:
    
    word_gr = Word(
        word="Το σπίτι",
        disambiguation="",
    )
    
    word_fr = Word(
        word="La maison",
        disambiguation=""
    )
    
    word_fr.translations_as_second.append(word_gr)

    assert word_fr.translations_as_second == [word_gr]
    assert word_gr in word_fr.translations
    assert word_gr.translations_as_first == [word_fr]
    assert word_fr in word_gr.translations
    
def test_word_in_both_translations() -> None:
    
    word_fr = Word(
        word="La maison",
        disambiguation=""
    )
    
    word_gr = Word(
        word="Το σπίτι",
        disambiguation="",
    )
    
    word_eng = Word(
        word="The house",
        disambiguation=""
    )
    
    word_gr.translations_as_first.append(word_eng)
    word_gr.translations_as_second.append(word_fr)
    
    assert word_gr.translations_as_first == [word_eng]
    assert word_gr.translations_as_second == [word_fr]

    assert len(word_gr.translations) == 2
    assert word_fr in word_gr.translations
    assert word_eng in word_gr.translations

def test_word_translation_deletion() -> None:
    
    word_fr = Word(
        word="La maison",
        disambiguation=""
    )
    
    word_gr = Word(
        word="Το σπίτι",
        disambiguation="",
    )
    
    word_eng = Word(
        word="The house",
        disambiguation=""
    )
    
    word_gr.translations_as_first.append(word_eng)
    word_gr.translations_as_second.append(word_fr)
    
    assert word_gr.translations_as_first == [word_eng]
    assert word_gr.translations_as_second == [word_fr]

    assert len(word_gr.translations) == 2
    assert word_fr in word_gr.translations
    assert word_eng in word_gr.translations
    
    word_gr.translations_as_first.remove(word_eng)
    
    assert word_gr.translations_as_first == []
    assert word_gr.translations_as_second == [word_fr]

    assert len(word_gr.translations) == 1
    assert word_fr in word_gr.translations
    assert word_eng not in word_gr.translations
    assert word_eng.translations_as_second == []
    assert word_eng.translations == []

def test_no_transitivity_translation() -> None:
    
    word_fr = Word(
        word="La maison",
        disambiguation=""
    )
    
    word_gr = Word(
        word="Το σπίτι",
        disambiguation="",
    )
    
    word_eng = Word(
        word="The house",
        disambiguation=""
    )
    
    word_gr.translations_as_first.append(word_eng)
    word_gr.translations_as_second.append(word_fr)
    
    assert len(word_gr.translations) == 2
    assert len(word_fr.translations) == 1
    assert len(word_eng.translations) == 1
    
    assert word_fr not in word_eng.translations
    assert word_eng not in word_fr.translations

def test_word_audio() -> None:
    word = Word(
        word="Το σπίτι",
        disambiguation="",
    )
    
    audioResource = AudioResource(
        hash="xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
        text="Το σπίτι",
        file_path="audio/house001",
        voice="el-GR-AthinaNeural",
        rate_percent=-30,
        duration_ms=1500,
        provider="edge-tts",
    )
    
    word.audios.append(audioResource)
    
    assert word.audios == [audioResource]
    assert word in audioResource.words
    
def test_audio_word() -> None:
    word = Word(
        word="Το σπίτι",
        disambiguation="",
    )
    
    audioResource = AudioResource(
        hash="xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
        text="Το σπίτι",
        file_path="audio/house001",
        voice="el-GR-AthinaNeural",
        rate_percent=-30,
        duration_ms=1500,
        provider="edge-tts",
    )
    
    audioResource.words.append(word)
    
    assert word.audios == [audioResource]
    assert word in audioResource.words

def test_word_has_multiple_audios() -> None:
    word = Word(
        word="Το σπίτι",
        disambiguation="",
    )
    
    audioResource1 = AudioResource(
        hash="xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
        text="Το σπίτι",
        file_path="audio/house001",
        voice="el-GR-AthinaNeural",
        rate_percent=-30,
        duration_ms=1500,
        provider="edge-tts",
    )
    
    audioResource2 = AudioResource(
        hash="xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxy",
        text="Το σπίτι",
        file_path="audio/house001",
        voice="el-GR-AthinaNeural",
        rate_percent=-20,
        duration_ms=1500,
        provider="edge-tts",
    )
    
    audioResource3 = AudioResource(
        hash="xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxyz",
        text="Το σπίτι",
        file_path="audio/house001",
        voice="el-GR-NestorasNeural",
        rate_percent=-20,
        duration_ms=1500,
        provider="edge-tts",
    )

    word.audios = [audioResource1, audioResource2]
    word.audios.append(audioResource3)
    
    assert word.audios == [audioResource1, audioResource2, audioResource3]
    assert word in audioResource1.words
    assert word in audioResource2.words
    assert word in audioResource3.words
    
def test_audio_has_multiple_words() -> None:
    word1 = Word(
        word="avocat",
        disambiguation="",
    )
    
    word2 = Word(
        word="avocat",
        disambiguation="",
    )
    
    audioResource = AudioResource(
        hash="xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
        text="ποιο",
        file_path="audio/4465145484",
        voice="fr-FR-AthinaNeural",
        rate_percent=-30,
        duration_ms=1500,
        provider="edge-tts",
    )

    word1.audios = [audioResource]
    word2.audios = [audioResource]
    
    assert audioResource in word1.audios
    assert audioResource in word2.audios
    assert word1 in audioResource.words
    assert word2 in audioResource.words
    
def test_remove_word_audio_association() -> None:
    word1 = Word(
        word="avocat",
        disambiguation="",
    )
    
    word2 = Word(
        word="avocat",
        disambiguation="",
    )
    
    audioResource = AudioResource(
        hash="xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
        text="avocat",
        file_path="audio/4465145484",
        voice="fr-FR-AthinaNeural",
        rate_percent=-30,
        duration_ms=1500,
        provider="edge-tts",
    )

    word1.audios = [audioResource]
    word2.audios = [audioResource]
    
    assert audioResource in word1.audios
    assert audioResource in word2.audios
    assert word1 in audioResource.words
    assert word2 in audioResource.words
    
    audioResource.words.remove(word1)
        
    assert audioResource not in word1.audios
    assert audioResource in word2.audios
    assert word1 not in audioResource.words
    assert word2 in audioResource.words
    
    