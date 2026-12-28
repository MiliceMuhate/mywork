from datetime import datetime, timezone

from sqlalchemy import JSON, DateTime, String, Text, create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from .config import DATABASE_URL

_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, pool_pre_ping=True, connect_args=_args)


class Base(DeclarativeBase):
    pass


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(80))
    description: Mapped[str] = mapped_column(Text)
    stack: Mapped[list[str]] = mapped_column(JSON, default=list)
    company: Mapped[str | None] = mapped_column(String(80))  # None = projeto pessoal
    live_url: Mapped[str] = mapped_column(Text)
    github_url: Mapped[str] = mapped_column(Text)  # "" = código privado
    image_url: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )


def init_db(target=engine) -> None:
    Base.metadata.create_all(target)
    # create_all não altera tabelas existentes: bases criadas antes de haver empresas não têm a coluna.
    if "company" not in {column["name"] for column in inspect(target).get_columns("projects")}:
        with target.begin() as connection:
            connection.execute(text("ALTER TABLE projects ADD COLUMN company VARCHAR(80)"))


def get_db():
    with Session(engine) as session:
        yield session
