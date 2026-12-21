from sqlalchemy import select
from sqlalchemy.orm import Session

from ekho.models import Language


class LanguageRepository:

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, language_id: int) -> Language | None:
        return self.session.get(Language, language_id)

    def get_by_code(self, code: str) -> Language | None:
        statement = select(Language).where(
            Language.code == code
        )

        return self.session.scalars(statement).one_or_none()

    def create(self, code: str, name: str) -> Language:
        language = Language(
            code=code,
            name=name,
        )

        self.session.add(language)
        self.session.flush()

        return language