from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ekho.database.base import Base

if TYPE_CHECKING:
    from .word import Word

class AudioResource(Base):
    __tablename__ = "audio_resource"
    __table_args__ = (
        CheckConstraint(
            "duration_ms > 0",
            name="ck_audio_resource_duration_positive",
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        nullable=False
    )
    
    hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        unique=True,
        index=True
    )
    
    text: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )
    
    file_path: Mapped[str] = mapped_column(
        String(500),
        nullable=False
    )
    

    voice: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    rate_percent: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    duration_ms: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    provider: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now()
    )
    
    words: Mapped[list["Word"]] = relationship(
        secondary="word_audio",
        passive_deletes=True,
        back_populates="audios"
    )
     