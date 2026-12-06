from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ekho.database.base import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ekho.models.language import Language
    from ekho.models.theme import Theme


class ThemeTranslation(Base):
    __tablename__ = "theme_translation"

    theme_id: Mapped[int] = mapped_column(
        ForeignKey("theme.id"),
        primary_key=True,
        nullable=False,
        ondelete="CASCADE",
    )

    language_id: Mapped[int] = mapped_column(
        ForeignKey("language.id"),
        primary_key=True,
        nullable=False,
        index=True,
        ondelete="CASCADE"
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


    
