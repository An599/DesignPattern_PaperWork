"""
config.py - Application Configuration
"""

# Application Settings
APP_NAME = "Transaction Analyzer"
APP_VERSION = "1.0.0"
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 700

# Date Formats
SUPPORTED_DATE_FORMATS = [
    '%Y-%m-%d',
    '%d.%m.%Y',
    '%m/%d/%Y',
    '%d/%m/%Y',
    '%Y/%m/%d'
]

# Category Keywords for Classification
CATEGORY_KEYWORDS = {
    'Groceries': [
        'grocery', 'supermarket', 'market', 'food', 'store',
        'продукт', 'магазин', 'еда', 'супермаркет',
        'խանութ', 'սնունդ', 'սուպերմարկետ', 'մթերք'
    ],
    'Transport': [
        'transport', 'taxi', 'uber', 'bus', 'metro', 'gas', 'fuel', 'parking',
        'транспорт', 'такси', 'автобус', 'метро', 'бензин',
        'տրանսպորտ', 'տաքսի', 'ավտոբուս', 'մետրո', 'վառելիք'
    ],
    'Dining': [
        'restaurant', 'cafe', 'coffee', 'dine', 'pizza', 'burger', 'food',
        'ресторан', 'кафе', 'кофе', 'пицца',
        'ռեստորան', 'կաֆե', 'սուրճ', 'պիցցա'
    ],
    'Entertainment': [
        'cinema', 'movie', 'theater', 'netflix', 'spotify', 'game', 'concert',
        'кино', 'театр', 'игра', 'развлечение',
        'կինո', 'թատրոն', 'խաղ', 'ժամանց'
    ],
    'Utilities': [
        'electric', 'water', 'internet', 'phone', 'utility', 'bill',
        'электричество', 'вода', 'интернет', 'телефон', 'коммунальные',
        'էլեկտրականություն', 'ջուր', 'ինտերնետ', 'հեռախոս'
    ],
    'Shopping': [
        'shop', 'mall', 'online', 'amazon', 'ebay', 'clothing',
        'покупка', 'торговый центр', 'одежда',
        'գնումներ', 'հագուստ'
    ],
    'Healthcare': [
        'doctor', 'hospital', 'pharmacy', 'medical', 'health',
        'врач', 'больница', 'аптека', 'медицина',
        'բժիշկ', 'հիվանդանոց', 'դեղատուն'
    ]
}

# Default category for unclassified transactions
DEFAULT_CATEGORY = 'Other'

# CSV Field Mappings by Language
CSV_FIELD_MAPPINGS = {
    'english': {
        'date': ['Date', 'date', 'DATE', 'Transaction Date', 'transaction_date', 'TransactionDate'],
        'amount': ['Amount', 'amount', 'AMOUNT', 'Price', 'price', 'Value', 'value', 'Total', 'total'],
        'description': ['Description', 'description', 'DESC', 'desc', 'Details', 'details', 'Note', 'note', 'Memo', 'memo'],
        'merchant': ['Merchant', 'merchant', 'MERCHANT', 'Vendor', 'vendor', 'Store', 'store', 'Shop', 'shop']
    },
    'russian': {
        'date': ['Дата', 'дата', 'ДАТА'],
        'amount': ['Сумма', 'сумма', 'СУММА', 'Цена', 'цена'],
        'description': ['Описание', 'описание', 'ОПИСАНИЕ', 'Детали', 'детали'],
        'merchant': ['Продавец', 'продавец', 'ПРОДАВЕЦ', 'Магазин', 'магазин', 'Поставщик', 'поставщик']
    },
    'armenian': {
        'date': ['Ամսաթիվ', 'ամսաթիվ'],
        'amount': ['Գումար', 'գումար', 'Արժեք', 'արժեք'],
        'description': ['Նկարագրություն', 'նկարագրություն', 'Մանրամասներ', 'մանրամասներ'],
        'merchant': ['Վաճառող', 'վաճառող', 'Խանութ', 'խանութ']
    }
}