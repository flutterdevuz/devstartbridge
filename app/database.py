import logging
from typing import Generator
from sqlalchemy import create_engine, event
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from app.config import settings

logger = logging.getLogger(__name__)

# Ma'lumotlar bazasi URL manzilini tanlash
db_url = settings.DATABASE_URL
connect_args = {}

# PostgreSQL drayver formatini tekshirish
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)

engine = None
active_db_type = "PostgreSQL"

try:
    if "sqlite" in db_url:
        connect_args = {"check_same_thread": False, "timeout": 30.0}
        engine = create_engine(db_url, connect_args=connect_args)
        active_db_type = "SQLite"
        @event.listens_for(engine, "connect")
        def set_sqlite_pragma(dbapi_connection, connection_record):
            cursor = dbapi_connection.cursor()
            try:
                cursor.execute("PRAGMA journal_mode=WAL")
                cursor.execute("PRAGMA synchronous=NORMAL")
                cursor.execute("PRAGMA busy_timeout=30000")
                cursor.execute("PRAGMA cache_size=-64000")
                cursor.execute("PRAGMA temp_store=MEMORY")
                cursor.execute("PRAGMA wal_autocheckpoint=100")
            except Exception:
                pass
            finally:
                cursor.close()
    else:
        # PostgreSQL ga ulanishga urinish
        engine = create_engine(db_url, pool_pre_ping=True)
        # Sinov ulanishi
        with engine.connect() as conn:
            logger.info("PostgreSQL ma'lumotlar bazasiga muvaffaqiyatli ulandi.")
            active_db_type = "PostgreSQL"
except Exception as e:
    if settings.AUTO_FALLBACK_SQLITE:
        logger.warning(
            f"PostgreSQL ga ulanishda xatolik ({e}). "
            f"AUTO_FALLBACK_SQLITE faol bo'lgani uchun SQLite dan foydalanilmoqda: {settings.SQLITE_URL}"
        )
        engine = create_engine(
            settings.SQLITE_URL,
            connect_args={"check_same_thread": False, "timeout": 30.0}
        )
        active_db_type = "SQLite (Fallback)"
        @event.listens_for(engine, "connect")
        def set_sqlite_pragma_fb(dbapi_connection, connection_record):
            cursor = dbapi_connection.cursor()
            try:
                cursor.execute("PRAGMA journal_mode=WAL")
                cursor.execute("PRAGMA synchronous=NORMAL")
                cursor.execute("PRAGMA busy_timeout=30000")
                cursor.execute("PRAGMA cache_size=-64000")
                cursor.execute("PRAGMA temp_store=MEMORY")
                cursor.execute("PRAGMA wal_autocheckpoint=100")
            except Exception:
                pass
            finally:
                cursor.close()
    else:
        raise e

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """FastAPI marshrutlari uchun ma'lumotlar bazasi sessiyasini taqdim etuvchi dependency."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
