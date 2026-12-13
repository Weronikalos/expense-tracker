import csv
from datetime import date


class Expense:
    """Represents a single tracked expense record."""

    def __init__(
        self,
        id: int,
        date: date,
        store: str,
        category: str,
        amount: float,
        payment_method: str,
        is_recurring: bool,
        is_essential: bool,
    ) -> None:
        # Guard against invalid financial amounts
        if amount < 0:
            raise ValueError("Expense amount cannot be negative.")

        self.id = id
        self.date = date
        self.store = store
        self.category = category
        self.amount = amount
        self.payment_method = payment_method
        self.is_recurring = is_recurring
        self.is_essential = is_essential


    def __repr__(self) -> str:
        # Format all attributes so debugging and logging show the full object state
        return (
            f"Expense(id={self.id}, date={self.date!r}, store={self.store!r}, "
            f"category={self.category!r}, amount={self.amount}, "
            f"payment_method={self.payment_method!r}, is_recurring={self.is_recurring}, "
            f"is_essential={self.is_essential})"
        )

    @classmethod
    def from_csv_row(cls, row: dict[str, str]) -> "Expense":
        """Creates an Expense instance directly from a dictionary (csv.DictReader row)."""
        # Convert raw CSV strings into typed domain values and trim surrounding whitespace
        return Expense(
            id=int(row["id"]),
            date=date.fromisoformat(row["date"]),
            store=row["store"].strip(),
            category=row["category"].strip(),
            amount=float(row["amount"]),
            payment_method=row["payment_method"].strip(),
            is_recurring=row["is_recurring"].strip().lower() == "true",
            is_essential=row["is_essential"].strip().lower() == "true",
        )

    @classmethod
    def load_from_csv(cls, file_path: str) -> list["Expense"]:
        """Loads all expenses from a CSV file as a list of Expense objects."""
        # Read UTF-8 CSV rows by column name and map each row into an Expense instance
        with open(file_path, mode="r", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            return [cls.from_csv_row(row) for row in reader]