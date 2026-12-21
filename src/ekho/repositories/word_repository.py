from sqlalchemy import select
from sqlalchemy.orm import Session

from ekho.models import Word


class WordRepository:

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, word_id: int) -> Word | None:
        return self.session.get(Word, word_id)

    def get_by_identity(self, language_id: int, word: str, disambiguation: str = "") -> Word | None:
        statement = select(Word).where(
            Word.language_id == language_id,
            Word.word == word,
            Word.disambiguation == disambiguation,
        )

        return self.session.scalars(statement).one_or_none()
      
    
    def get_by_language(self, language_id: int) -> list[Word]:
        statement = select(Word).where(
            Word.language_id == language_id
        )

        return list(self.session.scalars(statement).all())

    def create(self, language_id: int, word: str, disambiguation: str = "") -> Word:
        new_word = Word(
            language_id=language_id,
            word=word,
            disambiguation=disambiguation,
        )

        self.session.add(new_word)
        self.session.flush()

        return new_word