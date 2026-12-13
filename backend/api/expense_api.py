from typing import List

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.schemas import ExpenseCreate, ExpenseResponse, ExpenseUpdate
from backend.service import expense_service

# Router groups expense endpoints so they can be attached to the main FastAPI app
router = APIRouter()


# Endpoint 1: Get all expenses from the database
@router.get("/expenses", response_model=List[ExpenseResponse])
# Depends(get_db) runs get_db() first and passes the yielded DB session as db
def get_all_expenses(db: Session = Depends(get_db)):
    return expense_service.get_all_expenses(db)


# Endpoint 2: Create a single new expense
@router.post("/expense", response_model=ExpenseResponse, status_code=status.HTTP_201_CREATED)
def save_expense(expense: ExpenseCreate, db: Session = Depends(get_db)):
    # Save via the service layer; FastAPI formats the result as JSON with status 201
    return expense_service.save_expense(db, expense)


# Endpoint 3: Import expenses from an uploaded CSV file
@router.post("/import-csv", status_code=status.HTTP_201_CREATED)
def import_expenses_from_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file must be a .csv file.",
        )

    try:
        # Read file bytes as text
        csv_content = file.file.read().decode("utf-8-sig")
        imported_count = expense_service.import_expenses_from_csv(db, csv_content)
    except (UnicodeDecodeError, KeyError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid CSV file format: {exc}",
        )

    return {"message": f"Successfully imported {imported_count} expenses from {file.filename}."}


# Endpoint 4: Delete all expenses from the table
@router.delete("/reset_database", status_code=status.HTTP_200_OK)
def reset_expenses(db: Session = Depends(get_db)):
    deleted_count = expense_service.reset_expenses(db)
    return {"message": f"Database reset complete. Deleted {deleted_count} records."}


# Endpoint 5: Delete one expense by ID
# {expense_id} in the path is passed into the function as an integer argument
@router.delete("/expenses/{expense_id}", status_code=status.HTTP_200_OK)
def delete_expense(expense_id: int, db: Session = Depends(get_db)):
    deleted = expense_service.delete_expense(db, expense_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Expense with id={expense_id} not found.",
        )

    return {"message": f"Expense with id={expense_id} deleted successfully."}


# Endpoint 6: Update part of an existing expense by ID
@router.patch("/expenses/{expense_id}", response_model=ExpenseResponse, status_code=status.HTTP_200_OK)
def update_expense(
    expense_id: int,
    expense_update: ExpenseUpdate,
    db: Session = Depends(get_db),
):
    updated_expense = expense_service.update_expense(db, expense_id, expense_update)

    if not updated_expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Expense with id={expense_id} not found.",
        )

    return updated_expense