from sqlalchemy import CheckConstraint, Column, ForeignKey, Integer, Table

from ekho.database.base import Base

word_translation = Table(
    "word_translation",
    Base.metadata,
    Column(
        "word_1_id",
        Integer,
        ForeignKey("word.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False
    ),
    Column(
        "word_2_id",
        Integer,
        ForeignKey("word.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False,
        index=True
    ),
    CheckConstraint(
        "word_1_id < word_2_id",
        name="ck_word1_less_than_word2"
    )
)
