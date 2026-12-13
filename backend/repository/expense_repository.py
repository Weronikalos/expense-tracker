from typing import List, Optional
from sqlalchemy.orm import Session

from backend.models import Expense
from backend.schemas import ExpenseCreate, ExpenseUpdate


# Get all expenses from the database, newest first
def get_all_expenses(db: Session) -> List[Expense]:
    return db.query(Expense).order_by(Expense.date.desc()).all()


# Save one new expense to the database
def save_expense(db: Session, expense: ExpenseCreate) -> Expense:
    # Turn the schema into a dict and unpack it into the Expense ORM model
    new_expense = Expense(**expense.model_dump())
    # Stage the new row in the current session (not written to PostgreSQL yet)
    db.add(new_expense)
    # Save changes permanently and let PostgreSQL assign the new ID
    db.commit()
    # Reload the row from the database so Python has the saved fields and ID
    db.refresh(new_expense)
    return new_expense


# Save many expenses at once (used by CSV import)
def save_many_expenses(db: Session, expenses: List[ExpenseCreate]) -> int:
    for expense_data in expenses:
        # Convert each schema item into an Expense model and stage it in the session
        db.add(Expense(**expense_data.model_dump()))

    # Save all staged rows in one transaction
    db.commit()
    # No refresh needed here because we only return how many rows were added
    return len(expenses)


# Delete all rows from the expenses table
def reset_expenses(db: Session) -> int:
    deleted_count = db.query(Expense).delete()
    db.commit()
    return deleted_count


# Delete one expense by ID; return True if deleted or False if not found
def delete_expense(db: Session, expense_id: int) -> bool:
    expense = db.query(Expense).filter(Expense.id == expense_id).first()  # Returns the row or None

    if not expense:
        return False

    db.delete(expense)
    db.commit()
    return True


# Update an existing expense by ID; return the updated row or None if not found
def update_expense(db: Session, expense_id: int, expense_update: ExpenseUpdate) -> Optional[Expense]:
    expense = db.query(Expense).filter(Expense.id == expense_id).first()

    if not expense:
        return None

    # Keep only the fields actually sent in the request
    update_data = expense_update.model_dump(exclude_unset=True)

    # Update only the sent fields on the database object
    for field, value in update_data.items():
        setattr(expense, field, value)

    db.commit()
    db.refresh(expense)
    return expense