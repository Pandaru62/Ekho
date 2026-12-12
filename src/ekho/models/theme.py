from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ekho.database.base import Base

if TYPE_CHECKING:
    from .theme_translation import ThemeTranslation
    from .word import Word


class Theme(Base):
    __tablename__ = "theme"
    __table_args__ = (
        CheckConstraint(
            "id <> parent_theme_id",
            name="ck_theme_not_own_parent",
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        nullable=False
    )

    
    reference: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True
    )
    
    parent_theme_id: Mapped[int | None] = mapped_column(
        ForeignKey("theme.id", ondelete="RESTRICT"),
        nullable=True,
    )
    
    parent: Mapped["Theme | None"] = relationship(
        remote_side=[id],
        back_populates="children"
    )
    
    children: Mapped[list["Theme"]] = relationship(
        back_populates="parent",
        passive_deletes="all",
    )
    
    translations: Mapped[list["ThemeTranslation"]] = relationship(
        back_populates="theme",
        passive_deletes=True,
        cascade="all, delete-orphan",
    )
    
    words: Mapped[list["Word"]] = relationship(
        secondary="word_theme",
        passive_deletes=True,
        back_populates="themes"
    )