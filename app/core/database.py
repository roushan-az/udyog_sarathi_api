import logging
from sqlalchemy import create_engine, text
from sqlalchemy.engine.url import make_url
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from app.core.config import settings

logger = logging.getLogger("udyog_sarthi.db")


def ensure_database_exists() -> None:
    """
    Checks if the target PostgreSQL database exists; creates it automatically
    on first run if missing.
    """
    url = make_url(settings.DATABASE_URL)
    target_db = url.database

    if not target_db:
        raise ValueError("DATABASE_URL must specify a database name.")

    # Connect to the default 'postgres' maintenance DB to check/create target DB
    admin_url = url.set(database="postgres")
    admin_engine = create_engine(admin_url, isolation_level="AUTOCOMMIT", pool_pre_ping=True)

    try:
        with admin_engine.connect() as conn:
            exists = conn.execute(
                text("SELECT 1 FROM pg_database WHERE datname = :dbname"),
                {"dbname": target_db},
            ).scalar()

            if not exists:
                # Safe identifier quoting for database name
                safe_db_name = target_db.replace('"', '""')
                conn.execute(text(f'CREATE DATABASE "{safe_db_name}"'))
                logger.info("Created PostgreSQL database '%s' automatically.", target_db)
            else:
                logger.info("PostgreSQL database '%s' already exists.", target_db)
    finally:
        admin_engine.dispose()


engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True, future=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)


class Base(DeclarativeBase):
    pass


def init_db() -> None:
    """Ensures DB exists and creates all registered SQLAlchemy tables."""
    ensure_database_exists()
    # Import all models here so Base.metadata registers every table before create_all
    import app.models  # noqa: F401
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables verified/created.")


def get_db():
    """FastAPI dependency that yields a request-scoped DB session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()