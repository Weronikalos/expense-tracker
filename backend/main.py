from datetime import datetime, timezone

from fastapi import FastAPI, status

from backend.api.expense_api import router as expense_router
from backend.database import Base, engine

# Create all database tables on startup if they are not there yet
Base.metadata.create_all(bind=engine)

# Create the main FastAPI app object that holds routes and settings
app = FastAPI(
    title="Personal Expense Tracker API",
    description="REST API for managing, importing, and analyzing personal expenses.",
    version="1.0.0",
)

# Attach all expense routes from expense_api.py to the main app
app.include_router(expense_router)


# Simple health check route to verify the API is up and running
@app.get("/", status_code=status.HTTP_200_OK, tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }