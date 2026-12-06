from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ekho.database.base import Base
from ekho.models.word import Word

if TYPE_CHECKING:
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
    
if __name__ == "__main__":
    print(Base.metadata.tables.keys())

    for column in Language.__table__.columns:
        print(
            column.name,
            column.type,
            column.nullable,
            column.primary_key,
            column.unique
        )