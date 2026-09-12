from sqlalchemy import String, Text, Integer
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False
    )

    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        index=True,
        nullable=False
    )

    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    is_admin: Mapped[bool] = mapped_column(
        default=False,
        nullable=False
    )


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    author: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    category: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True
    )

    cover_image: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )
    book_file: Mapped[str | None] = mapped_column(String(500), nullable=True)

    published_year: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

   

class ReadingActivity(Base):
    __tablename__ = "reading_activities"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    user_id: Mapped[int] = mapped_column(
        nullable=False,
        index=True
    )

    book_id: Mapped[int] = mapped_column(
        nullable=False,
        index=True
    )

    progress: Mapped[int] = mapped_column(
        default=0,
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="not_started",
        nullable=False
    )