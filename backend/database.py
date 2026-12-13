import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Load variables from .env so secrets like the password are not hardcoded
load_dotenv()

DB_USER = os.getenv("POSTGRES_USER", "admin")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD")
DB_HOST = os.getenv("POSTGRES_HOST", "localhost")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")
DB_NAME = os.getenv("POSTGRES_DB", "expenses_db")

# Build the PostgreSQL connection URL: dialect://user:password@host:port/db_name
# Use localhost outside Docker, or the service name (db) when running inside Docker Compose
DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Create the SQLAlchemy engine that manages connections to PostgreSQL
engine = create_engine(DATABASE_URL)

# Factory for creating a fresh database session per request or task
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for ORM models; classes inheriting from it map to database tables
Base = declarative_base()


# FastAPI dependency that opens a DB session for a request and closes it when done
def get_db():
    db = SessionLocal()
    try:
        # Hand the session to the endpoint and pause until the response is finished
        yield db
    finally:
        # Always close the session, even if an error happened during the request
        db.close()