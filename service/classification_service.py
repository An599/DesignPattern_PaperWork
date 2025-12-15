from typing import List
from model.transaction import Transaction
from config import CATEGORY_KEYWORDS, DEFAULT_CATEGORY


class CategoryClassifier:
    def __init__(self, category: str, keywords: List[str]):
        self.category = category
        self.keywords = keywords
        self.next_classifier: 'CategoryClassifier' = None
    
    def set_next(self, classifier: 'CategoryClassifier') -> 'CategoryClassifier':
        self.next_classifier = classifier
        return classifier
    
    def classify(self, transaction: Transaction) -> bool:
        if any(transaction.matches_keyword(keyword) for keyword in self.keywords):
            transaction.category = self.category
            return True
        
        if self.next_classifier:
            return self.next_classifier.classify(transaction)
        
        return False


class ClassificationService:
    
    def __init__(self):
        self._chain = self._build_classification_chain()
    
    def _build_classification_chain(self) -> CategoryClassifier:
        classifiers = []
        
        for category, keywords in CATEGORY_KEYWORDS.items():
            classifier = CategoryClassifier(category, keywords)
            classifiers.append(classifier)
        for i in range(len(classifiers) - 1):
            classifiers[i].set_next(classifiers[i + 1])
        
        return classifiers[0] if classifiers else None
    
    def classify_transaction(self, transaction: Transaction) -> None:
        if self._chain:
            classified = self._chain.classify(transaction)
            if not classified:
                transaction.category = DEFAULT_CATEGORY
        else:
            transaction.category = DEFAULT_CATEGORY
    
    def classify_transactions(self, transactions: List[Transaction]) -> None:
        for transaction in transactions:
            self.classify_transaction(transaction)
    
    def reclassify_transaction(self, transaction: Transaction, new_category: str) -> None:
        transaction.category = new_category
    
    def get_available_categories(self) -> List[str]:
        categories = list(CATEGORY_KEYWORDS.keys())
        categories.append(DEFAULT_CATEGORY)
        return sorted(categories)