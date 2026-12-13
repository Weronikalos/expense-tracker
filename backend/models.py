from sqlalchemy import Column, Integer, String, Float, Boolean, Date
from backend.database import Base

# Base tells SQLAlchemy that this class represents a table in PostgreSQL
class Expense(Base):
    __tablename__ = "expenses"  # Table name in the database

    id = Column(Integer, primary_key=True, index=True, autoincrement=True) # Postgres będzie automatycznie nadawał kolejne numery
    date = Column(Date, nullable=False)
    store = Column(String(100), nullable=False)
    category = Column(String(100), nullable=False)
    amount = Column(Float, nullable=False)
    payment_method = Column(String(50), nullable=False)
    is_recurring = Column(Boolean, default=False, nullable=False)
    is_essential = Column(Boolean, default=True, nullable=False)