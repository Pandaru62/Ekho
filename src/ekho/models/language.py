from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ekho.database.base import Base

if TYPE_CHECKING:
    from .theme_translation import ThemeTranslation
    from .word import Word

class Language(Base):
    __tablename__ = "language"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        nullable=False
    )

    code: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
        unique=True,
    )
    
    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )
    
    words: Mapped[list["Word"]] = relationship(
        back_populates="language"
    )
    
    theme_translations: Mapped[list["ThemeTranslation"]] = relationship(
        back_populates="language",
        cascade="all, delete-orphan",
        passive_deletes=True
    )