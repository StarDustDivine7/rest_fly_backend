from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker

try:
    # Package import path used by: uvicorn app.main:app --reload
    from .core.config import settings
except ImportError:
    # Direct import path used by: cd app && uvicorn main:app --reload
    from core.config import settings

engine = create_engine(settings.database_url, pool_pre_ping=True)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base is the parent class for all SQLAlchemy models. SQLAlchemy reads every
# model that inherits from this class when it creates database tables.
Base = declarative_base()


def get_db():
    """Give each API request its own database session and close it afterward."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def update_user_table_for_email_login():
    """Apply the small schema change needed for email login in local dev."""
    inspector = inspect(engine)
    if "users" not in inspector.get_table_names():
        return

    column_names = {column["name"] for column in inspector.get_columns("users")}

    with engine.begin() as connection:
        if "email" not in column_names:
            # create_all() does not add new columns to existing tables, so this
            # keeps your current PostgreSQL database compatible with the code.
            connection.execute(text("ALTER TABLE users ADD COLUMN email VARCHAR(255)"))

        if engine.dialect.name == "postgresql":
            # Email-only users do not have a mobile number, so mobile_number
            # must allow NULL after adding email login.
            connection.execute(text("ALTER TABLE users ALTER COLUMN mobile_number DROP NOT NULL"))
            connection.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS ix_users_email ON users (email)"))
