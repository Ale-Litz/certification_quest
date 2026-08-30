"""Engine e fábrica de sessões do SQLAlchemy."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings
from app.infrastructure.db.base import Base

settings = get_settings()

# check_same_thread só é necessário para SQLite.
connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}

engine = create_engine(settings.database_url, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db() -> None:
    """Cria as tabelas se ainda não existirem.

    Para um projeto que já está em produção, prefira Alembic para
    migrações versionadas. Para o núcleo inicial, create_all é
    suficiente.
    """
    from app.infrastructure.db import models  # noqa: F401 (garante o registro dos modelos)
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
