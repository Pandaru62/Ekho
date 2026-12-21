from sqlalchemy import select
from sqlalchemy.orm import Session

from ekho.models import Theme


class ThemeRepository:

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, theme_id: int) -> Theme | None:
        return self.session.get(Theme, theme_id)

    def get_by_reference(self, reference: str) -> Theme | None:
        statement = select(Theme).where(
            Theme.reference == reference
        )

        return self.session.scalars(statement).one_or_none()

    def get_children(self, parent_theme_id: int) -> list[Theme]:
        statement = select(Theme).where(
            Theme.parent_theme_id == parent_theme_id
        )

        return list(self.session.scalars(statement).all())


    def create(self, reference: str, parent_theme_id: int | None = None) -> Theme:
        theme = Theme(
            reference=reference,
            parent_theme_id=parent_theme_id
        )

        self.session.add(theme)
        self.session.flush()

        return theme