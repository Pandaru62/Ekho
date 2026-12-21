from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ekho.database.base import Base

if TYPE_CHECKING:
    from .audio_resource import AudioResource
    from .language import Language
    from .theme import Theme
    
from .word_translation import word_translation


class Word(Base):
    __tablename__ = "word"
    __table_args__ = (
        UniqueConstraint("language_id", "word", "disambiguation", name="uq_word_language_word_disambiguation"),
    )
    
    @property
    def translations(self) -> list["Word"]:
        return self.translations_as_first + self.translations_as_second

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
    
    themes: Mapped[list["Theme"]] = relationship(
        secondary="word_theme",
        passive_deletes=True,
        back_populates="words"
    )
    
    translations_as_first: Mapped[list["Word"]] = relationship(
        secondary=word_translation,
        primaryjoin=id == word_translation.c.word_1_id,
        secondaryjoin=id == word_translation.c.word_2_id,
        back_populates="translations_as_second",
        passive_deletes=True,
    )

    translations_as_second: Mapped[list["Word"]] = relationship(
        secondary=word_translation,
        primaryjoin=id == word_translation.c.word_2_id,
        secondaryjoin=id == word_translation.c.word_1_id,
        back_populates="translations_as_first",
        passive_deletes=True,
    )
    
    audios: Mapped[list["AudioResource"]] = relationship(
        secondary="word_audio",
        passive_deletes=True,
        back_populates="words"
    )