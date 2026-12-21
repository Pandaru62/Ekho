from sqlalchemy import Column, ForeignKey, Integer, Table

from ekho.database.base import Base

word_audio = Table(
    "word_audio",
    Base.metadata,
    Column(
        "word_id",
        Integer,
        ForeignKey("word.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False
    ),
    Column(
        "audio_id",
        Integer,
        ForeignKey("audio_resource.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False,
        index=True
    ),
)
