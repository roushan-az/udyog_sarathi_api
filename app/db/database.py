import logging
import os
from sqlalchemy import create_engine, text
from sqlalchemy.engine.url import make_url
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from app.core.config import settings

logger = logging.getLogger("udyog_sarthi.db")


def _get_bool_setting(name: str, default: bool) -> bool:
    val = getattr(settings, name, None)
    if val is None:
        raw = os.getenv(name)
        if raw is None:
            return default
        return raw.strip().lower() in {"1", "true", "yes", "on"}
    return bool(val)


def _get_int_setting(name: str, default: int) -> int:
    val = getattr(settings, name, None)
    if val is None:
        raw = os.getenv(name)
        return int(raw) if raw is not None else default
    return int(val)


def _normalized_database_url() -> str:
    url = settings.DATABASE_URL
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)
    return url


DATABASE_URL = _normalized_database_url()
DB_POOL_SIZE = _get_int_setting("DB_POOL_SIZE", 5)
DB_MAX_OVERFLOW = _get_int_setting("DB_MAX_OVERFLOW", 10)
DB_POOL_RECYCLE = _get_int_setting("DB_POOL_RECYCLE", 300)
DB_ECHO = _get_bool_setting("DB_ECHO", False)


def _should_auto_create_db() -> bool:
    """
    Controlled by DB_AUTO_CREATE env var.
    If unset, defaults to True only for local PostgreSQL (localhost/127.0.0.1)
    and False for managed cloud DBs like Neon.
    """
    if getattr(settings, "DB_AUTO_CREATE", None) is not None or os.getenv("DB_AUTO_CREATE") is not None:
        return _get_bool_setting("DB_AUTO_CREATE", False)

    host = (make_url(DATABASE_URL).host or "").lower()
    return host in {"localhost", "127.0.0.1", "::1"}


def ensure_database_exists() -> None:
    """
    Checks if the target PostgreSQL database exists; creates it automatically
    on first run when DB_AUTO_CREATE is enabled (local dev). Skipped on Neon/cloud.
    """
    if not _should_auto_create_db():
        logger.info("Skipping auto-create database check (managed/production DB mode).")
        return

    url = make_url(DATABASE_URL)
    target_db = url.database

    if not target_db:
        raise ValueError("DATABASE_URL must specify a database name.")

    admin_url = url.set(database="postgres")
    admin_engine = create_engine(admin_url, isolation_level="AUTOCOMMIT", pool_pre_ping=True)

    try:
        with admin_engine.connect() as conn:
            exists = conn.execute(
                text("SELECT 1 FROM pg_database WHERE datname = :dbname"),
                {"dbname": target_db},
            ).scalar()

            if not exists:
                safe_db_name = target_db.replace('"', '""')
                conn.execute(text(f'CREATE DATABASE "{safe_db_name}"'))
                logger.info("Created PostgreSQL database '%s' automatically.", target_db)
            else:
                logger.info("PostgreSQL database '%s' already exists.", target_db)
    finally:
        admin_engine.dispose()


engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_size=DB_POOL_SIZE,
    max_overflow=DB_MAX_OVERFLOW,
    pool_recycle=DB_POOL_RECYCLE,
    echo=DB_ECHO,
    future=True,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)


class Base(DeclarativeBase):
    pass


def init_db() -> None:
    """Ensures DB exists (in local mode) and creates all registered SQLAlchemy tables."""
    ensure_database_exists()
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