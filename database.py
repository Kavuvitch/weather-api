
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import SQLAlchemyError

from sqlalchemy.orm import (
    sessionmaker,
    DeclarativeBase
)

from exceptions import DatabaseError


import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./weather.db"
)


engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite:") else {},
)


SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()

    try:
        yield db

    except SQLAlchemyError as exc:
        db.rollback()

        raise DatabaseError() from exc

    finally:
        db.close()


def initialize_database(db_engine):
    # Add nullable columns to existing databases without discarding city records.
    Base.metadata.create_all(bind=db_engine)
    columns = {column["name"] for column in inspect(db_engine).get_columns("cities")}
    with db_engine.begin() as connection:
        for name in ("latitude", "longitude"):
            if name not in columns:
                connection.execute(text(f"ALTER TABLE cities ADD COLUMN {name} FLOAT"))
