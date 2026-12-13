from datetime import date
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


# 1. Base schema with shared fields and validation rules
# BaseModel checks data types and converts them when possible
class ExpenseBase(BaseModel):
    date: date
    store: str = Field(..., min_length=1, max_length=100, examples=["Biedronka"])
    category: str = Field(..., min_length=1, max_length=100, examples=["Groceries"])
    amount: float = Field(..., gt=0, description="Amount must be greater than zero", examples=[45.99])
    payment_method: str = Field(..., min_length=1, max_length=50, examples=["Card"])
    is_recurring: bool = False
    is_essential: bool = False


# 2. Schema for creating a new expense (no id needed)
# Separate class so we can add extra fields later (like notes) without changing the others
class ExpenseCreate(ExpenseBase):
    pass


# 3. Schema for sending an expense back in the API response (includes id)
# Converts the data into JSON for the client
class ExpenseResponse(ExpenseBase):
    id: int  # ID assigned by the database

    # Lets Pydantic read fields directly from database model objects
    model_config = ConfigDict(from_attributes=True)


# 4. Schema for updating an existing expense (all fields are optional)
# Used for partial updates so you only send the fields you want to change
class ExpenseUpdate(BaseModel):
    date: Optional[date] = None
    store: Optional[str] = Field(default=None, min_length=1, max_length=100, examples=["Biedronka"])
    category: Optional[str] = Field(default=None, min_length=1, max_length=100, examples=["Groceries"])
    amount: Optional[float] = Field(default=None, gt=0, description="Amount must be greater than zero", examples=[45.99])
    payment_method: Optional[str] = Field(default=None, min_length=1, max_length=50, examples=["Card"])
    is_recurring: Optional[bool] = None
    is_essential: Optional[bool] = None