from typing import List, Callable, Dict
from .transaction import Transaction


class TransactionRepository:
    def __init__(self):
        self._transactions: List[Transaction] = []
        self._observers: List[Callable] = []
    
    def add_transaction(self, transaction: Transaction) -> None:
        self._transactions.append(transaction)
        self._notify_observers()
    
    def add_transactions(self, transactions: List[Transaction]) -> None:
        self._transactions.extend(transactions)
        self._notify_observers()
    
    def set_transactions(self, transactions: List[Transaction]) -> None:
        self._transactions = transactions.copy()
        self._notify_observers()
    
    def get_all(self) -> List[Transaction]:
        return self._transactions.copy()
    
    def get_by_category(self, category: str) -> List[Transaction]:
        return [t for t in self._transactions if t.category == category]
    
    def get_categories(self) -> List[str]:
        return list(set(t.category for t in self._transactions))
    
    def clear(self) -> None:
        self._transactions.clear()
        self._notify_observers()
    
    def count(self) -> int:
        return len(self._transactions)
    
    def total_amount(self) -> float:
        return sum(t.amount for t in self._transactions)
    
    def get_statistics(self) -> Dict:
        stats = {
            'total_transactions': self.count(),
            'total_amount': self.total_amount(),
            'categories': {}
        }
        
        for transaction in self._transactions:
            category = transaction.category
            if category not in stats['categories']:
                stats['categories'][category] = {
                    'count': 0,
                    'amount': 0.0
                }
            
            stats['categories'][category]['count'] += 1
            stats['categories'][category]['amount'] += transaction.amount
        
        return stats
    
    def subscribe(self, observer: Callable) -> None:
        if observer not in self._observers:
            self._observers.append(observer)
    
    def unsubscribe(self, observer: Callable) -> None:
        if observer in self._observers:
            self._observers.remove(observer)
    
    def _notify_observers(self) -> None:
        for observer in self._observers:
            observer(self._transactions)