import os


class Settings:
    """Application settings loaded from environment variables."""

    # Environment variables keep secrets and deployment-specific values outside
    # the source code. The default is only for local development.
    database_url: str = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg2://postgres:1947@localhost:5432/postgres",
    )


settings = Settings()
