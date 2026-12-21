from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ekho.database.base import Base

if TYPE_CHECKING:
    from ekho.models.language import Language
    from ekho.models.theme import Theme


class ThemeTranslation(Base):
    __tablename__ = "theme_translation"

    theme_id: Mapped[int] = mapped_column(
        ForeignKey("theme.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False,
    )

    language_id: Mapped[int] = mapped_column(
        ForeignKey("language.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False,
        index=True,
    )
    
    label: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    
    theme: Mapped["Theme"] = relationship(
        back_populates="translations"
    )

    language: Mapped["Language"] = relationship(
        back_populates="theme_translations"
    )


    
