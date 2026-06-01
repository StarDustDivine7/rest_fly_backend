try:
    # This works when the app is started from the project root:
    # uvicorn app.main:app --reload
    from .database import Base, engine, update_user_table_for_email_login
    from .routers import auth
except ImportError:
    # This fallback works when the terminal is already inside the app folder:
    # uvicorn main:app --reload
    from database import Base, engine, update_user_table_for_email_login
    from routers import auth

from fastapi import FastAPI

# Create database tables automatically for this small project. For production,
# use Alembic migrations so every database change is version controlled.
Base.metadata.create_all(bind=engine)
update_user_table_for_email_login()

app = FastAPI(title="Restfly Backend")

# Routers keep endpoint files small as the project grows.
app.include_router(auth.router)


@app.get("/")
def root():
    """Health check endpoint to confirm the API server is running."""
    return {"message": "API Running"}
