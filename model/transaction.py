from datetime import datetime
from typing import Optional
from dataclasses import dataclass, field


@dataclass
class Transaction:
    date: datetime
    amount: float
    description: str
    category: str = "Uncategorized"
    merchant: str = ""
    
    def __post_init__(self):
        if self.amount < 0:
            raise ValueError("Transaction amount cannot be negative")
        if not self.description:
            self.description = "Unknown"
    
    def __str__(self) -> str:
        return (f"Transaction(date={self.date.strftime('%Y-%m-%d')}, "
                f"amount={self.amount:.2f}, category={self.category})")
    
    def matches_keyword(self, keyword: str) -> bool:
        search_text = f"{self.description} {self.merchant}".lower()
        return keyword.lower() in search_text


class TransactionBuilder:
    def __init__(self):
        self._date: Optional[datetime] = None
        self._amount: Optional[float] = None
        self._description: str = ""
        self._category: str = "Uncategorized"
        self._merchant: str = ""
    
    def with_date(self, date: datetime) -> 'TransactionBuilder':
        self._date = date
        return self
    
    def with_amount(self, amount: float) -> 'TransactionBuilder':
        self._amount = amount
        return self
    
    def with_description(self, description: str) -> 'TransactionBuilder':
        self._description = description
        return self
    
    def with_category(self, category: str) -> 'TransactionBuilder':
        self._category = category
        return self
    
    def with_merchant(self, merchant: str) -> 'TransactionBuilder':
        self._merchant = merchant
        return self
    
    def build(self) -> Transaction:
        if self._date is None:
            raise ValueError("Transaction date is required")
        if self._amount is None:
            raise ValueError("Transaction amount is required")
        
        return Transaction(
            date=self._date,
            amount=self._amount,
            description=self._description,
            category=self._category,
            merchant=self._merchant
        )
    
    def reset(self) -> 'TransactionBuilder':
        self.__init__()
        return self