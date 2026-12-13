import csv
import io
from datetime import date
from typing import List, Optional

from sqlalchemy.orm import Session

from backend.models import Expense
from backend.repository import expense_repository
from backend.schemas import ExpenseCreate, ExpenseUpdate


# Fetch all expenses from the database
def get_all_expenses(db: Session) -> List[Expense]:
    return expense_repository.get_all_expenses(db)


# Save one new expense
def save_expense(db: Session, expense: ExpenseCreate) -> Expense:
    return expense_repository.save_expense(db, expense)


# Parse CSV text, validate rows as ExpenseCreate, and save them
def import_expenses_from_csv(db: Session, csv_content: str) -> int:
    expenses_to_import: List[ExpenseCreate] = []

    # Turn the CSV text into an in-memory file object so csv.DictReader can read it
    file_like = io.StringIO(csv_content)
    # Read rows as dictionaries using the CSV header row as keys
    reader = csv.DictReader(file_like)

    for row in reader:
        expense_data = ExpenseCreate(
            date=date.fromisoformat(row["date"].strip()),
            store=row["store"].strip(),
            category=row["category"].strip(),
            amount=float(row["amount"]),
            payment_method=row["payment_method"].strip(),
            is_recurring=row["is_recurring"].strip(),
            is_essential=row["is_essential"].strip(),
        )
        expenses_to_import.append(expense_data)

    # Pass the validated items to the repository layer for batch saving
    return expense_repository.save_many_expenses(db, expenses_to_import)


# Delete all expenses
def reset_expenses(db: Session) -> int:
    return expense_repository.reset_expenses(db)


# Delete a single expense by ID
def delete_expense(db: Session, expense_id: int) -> bool:
    return expense_repository.delete_expense(db, expense_id)


# Update an existing expense by ID with partial fields
def update_expense(db: Session, expense_id: int, expense_update: ExpenseUpdate) -> Optional[Expense]:
    return expense_repository.update_expense(db, expense_id, expense_update)