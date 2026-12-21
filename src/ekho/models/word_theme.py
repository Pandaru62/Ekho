from sqlalchemy import Column, ForeignKey, Integer, Table

from ekho.database.base import Base

word_theme = Table(
    "word_theme",
    Base.metadata,
    Column(
        "word_id",
        Integer,
        ForeignKey("word.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False
    ),
    Column(
        "theme_id",
        Integer,
        ForeignKey("theme.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False,
        index=True
    ),
)
