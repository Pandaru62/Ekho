from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ekho.database.base import Base

if TYPE_CHECKING:
    from .language import Language

class Word(Base):
    __tablename__ = "word"
    __table_args__ = (
        UniqueConstraint("language_id", "word", "disambiguation", name="uq_word_language_word_disambiguation"),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        nullable=False
    )

    language_id: Mapped[int] = mapped_column(
        ForeignKey("language.id", ondelete="RESTRICT"),
        nullable=False,
    )
    
    word: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )
    
    language: Mapped["Language"] = relationship(
        back_populates="words"
    )
    
    disambiguation: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        server_default=""
    )

    
