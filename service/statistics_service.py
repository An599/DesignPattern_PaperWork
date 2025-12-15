from typing import List, Dict
from datetime import datetime
from model.transaction import Transaction


class TransactionGroup:
    
    def __init__(self, name: str):
        self.name = name
        self.transactions: List[Transaction] = []
        self.subgroups: List['TransactionGroup'] = []
    
    def add_transaction(self, transaction: Transaction) -> None:
        self.transactions.append(transaction)
    
    def add_subgroup(self, group: 'TransactionGroup') -> None:
        self.subgroups.append(group)
    
    def get_total(self) -> float:
        total = sum(t.amount for t in self.transactions)
        total += sum(sg.get_total() for sg in self.subgroups)
        return total
    
    def get_count(self) -> int:
        count = len(self.transactions)
        count += sum(sg.get_count() for sg in self.subgroups)
        return count


class StatisticsService:
    
    def calculate_summary(self, transactions: List[Transaction]) -> Dict:
        if not transactions:
            return {
                'total_transactions': 0,
                'total_amount': 0.0,
                'average_amount': 0.0,
                'min_amount': 0.0,
                'max_amount': 0.0
            }
        
        amounts = [t.amount for t in transactions]
        
        return {
            'total_transactions': len(transactions),
            'total_amount': sum(amounts),
            'average_amount': sum(amounts) / len(amounts),
            'min_amount': min(amounts),
            'max_amount': max(amounts)
        }
    
    def calculate_by_category(self, transactions: List[Transaction]) -> Dict[str, Dict]:
        categories = {}
        
        for transaction in transactions:
            category = transaction.category
            if category not in categories:
                categories[category] = {
                    'count': 0,
                    'total': 0.0,
                    'average': 0.0
                }
            
            categories[category]['count'] += 1
            categories[category]['total'] += transaction.amount
        
        for category_stats in categories.values():
            if category_stats['count'] > 0:
                category_stats['average'] = category_stats['total'] / category_stats['count']
        
        return categories
    
    def calculate_by_month(self, transactions: List[Transaction]) -> Dict[str, Dict]:
        months = {}
        
        for transaction in transactions:
            month_key = transaction.date.strftime('%Y-%m')
            if month_key not in months:
                months[month_key] = {
                    'count': 0,
                    'total': 0.0
                }
            
            months[month_key]['count'] += 1
            months[month_key]['total'] += transaction.amount
        
        return dict(sorted(months.items()))
    
    def create_category_hierarchy(self, transactions: List[Transaction]) -> TransactionGroup:
        root = TransactionGroup("All Transactions")
        category_groups = {}
        
        for transaction in transactions:
            category = transaction.category
            
            if category not in category_groups:
                category_group = TransactionGroup(category)
                category_groups[category] = category_group
                root.add_subgroup(category_group)
            
            category_groups[category].add_transaction(transaction)
        
        return root
    
    def get_top_merchants(self, transactions: List[Transaction], limit: int = 10) -> List[Dict]:
        merchant_totals = {}
        
        for transaction in transactions:
            merchant = transaction.merchant or "Unknown"
            if merchant not in merchant_totals:
                merchant_totals[merchant] = 0.0
            merchant_totals[merchant] += transaction.amount
        
        sorted_merchants = sorted(
            merchant_totals.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return [
            {'merchant': merchant, 'total': total}
            for merchant, total in sorted_merchants[:limit]
        ]