from typing import List, Callable
from model.transaction import Transaction
from model.transaction_repository import TransactionRepository
from service.csv_service import CSVService
from service.classification_service import ClassificationService
from service.statistics_service import StatisticsService
from controller.command_manager import Command, CommandManager


class LoadTransactionsCommand(Command):
    def __init__(self, repository: TransactionRepository, transactions: List[Transaction]):
        self._repository = repository
        self._new_transactions = transactions
        self._previous_transactions: List[Transaction] = []
    
    def execute(self) -> None:
        self._previous_transactions = self._repository.get_all()
        self._repository.set_transactions(self._new_transactions)
    
    def undo(self) -> None:
        self._repository.set_transactions(self._previous_transactions)
    
    def get_description(self) -> str:
        return f"Load {len(self._new_transactions)} transactions"


class ClassifyTransactionsCommand(Command):
    def __init__(self, repository: TransactionRepository, 
                 classification_service: ClassificationService):
        self._repository = repository
        self._classification_service = classification_service
        self._previous_categories = {}
    
    def execute(self) -> None:
        transactions = self._repository.get_all()
        self._previous_categories = {
            id(t): t.category for t in transactions
        }

        self._classification_service.classify_transactions(transactions)
        self._repository.set_transactions(transactions)
    
    def undo(self) -> None:
        transactions = self._repository.get_all()
        for transaction in transactions:
            if id(transaction) in self._previous_categories:
                transaction.category = self._previous_categories[id(transaction)]
        
        self._repository.set_transactions(transactions)
    
    def get_description(self) -> str:
        return "Classify transactions"


class TransactionController:
    def __init__(self):
        self.repository = TransactionRepository()
        self.csv_service = CSVService()
        self.classification_service = ClassificationService()
        self.statistics_service = StatisticsService()
        self.command_manager = CommandManager()
    
    def load_csv_file(self, filepath: str, language: str) -> None:
        self.csv_service.set_language(language)
        transactions = self.csv_service.read_csv(filepath)
        
        command = LoadTransactionsCommand(self.repository, transactions)
        self.command_manager.execute(command)
    
    def classify_all_transactions(self) -> None:
        command = ClassifyTransactionsCommand(
            self.repository,
            self.classification_service
        )
        self.command_manager.execute(command)
    
    def undo_last_action(self) -> bool:
        return self.command_manager.undo()
    
    def redo_last_action(self) -> bool:
        return self.command_manager.redo()
    
    def can_undo(self) -> bool:
        return self.command_manager.can_undo()
    
    def can_redo(self) -> bool:
        return self.command_manager.can_redo()
    
    def get_all_transactions(self) -> List[Transaction]:
        return self.repository.get_all()
    
    def get_statistics(self):
        transactions = self.repository.get_all()
        return {
            'summary': self.statistics_service.calculate_summary(transactions),
            'by_category': self.statistics_service.calculate_by_category(transactions),
            'by_month': self.statistics_service.calculate_by_month(transactions),
            'top_merchants': self.statistics_service.get_top_merchants(transactions)
        }
    
    def get_category_hierarchy(self):
        transactions = self.repository.get_all()
        return self.statistics_service.create_category_hierarchy(transactions)
    
    def subscribe_to_changes(self, callback: Callable) -> None:
        self.repository.subscribe(callback)
    
    def get_available_categories(self) -> List[str]:
        return self.classification_service.get_available_categories()