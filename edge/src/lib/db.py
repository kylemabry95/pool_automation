from __future__ import annotations

from contextlib import contextmanager

from sqlmodel import Session, SQLModel, create_engine


EDGE_DB_URL = "sqlite:///./edge.db"
engine = create_engine(EDGE_DB_URL, connect_args={"check_same_thread": False})


def init_db() -> None:
    SQLModel.metadata.create_all(engine)


@contextmanager
def get_session() -> Session:
    with Session(engine) as session:
        yield session
