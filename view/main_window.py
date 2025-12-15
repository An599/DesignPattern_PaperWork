from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem,
    QFileDialog, QComboBox, QLabel, QGroupBox,
    QMessageBox, QHeaderView, QTextEdit, QSplitter
)
from PyQt5.QtCore import Qt
from controller.transaction_controller import TransactionController
from config import APP_NAME, WINDOW_WIDTH, WINDOW_HEIGHT


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.controller = TransactionController()
        self.controller.subscribe_to_changes(self._on_transactions_changed)
        
        self._setup_ui()
        self._connect_signals()
    
    def _setup_ui(self):
        self.setWindowTitle(APP_NAME)
        self.setGeometry(100, 100, WINDOW_WIDTH, WINDOW_HEIGHT)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.addWidget(self._create_toolbar())
        splitter = QSplitter(Qt.Vertical)
        splitter.addWidget(self._create_transaction_table())
        splitter.addWidget(self._create_statistics_panel())
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 1)
        
        main_layout.addWidget(splitter)
    
    def _create_toolbar(self) -> QGroupBox:
        toolbar = QGroupBox("Controls")
        layout = QHBoxLayout()
        layout.addWidget(QLabel("CSV Language:"))
        self.language_combo = QComboBox()
        self.language_combo.addItems(['English', 'Russian', 'Armenian'])
        layout.addWidget(self.language_combo)
        self.load_btn = QPushButton("📁 Load CSV")
        self.load_btn.setToolTip("Load transactions from CSV file")
        layout.addWidget(self.load_btn)
        
        self.classify_btn = QPushButton("🏷️ Classify")
        self.classify_btn.setToolTip("Automatically categorize transactions")
        self.classify_btn.setEnabled(False)
        layout.addWidget(self.classify_btn)
        
        self.undo_btn = QPushButton("↶ Undo")
        self.undo_btn.setToolTip("Undo last action")
        self.undo_btn.setEnabled(False)
        layout.addWidget(self.undo_btn)
        
        self.redo_btn = QPushButton("↷ Redo")
        self.redo_btn.setToolTip("Redo last undone action")
        self.redo_btn.setEnabled(False)
        layout.addWidget(self.redo_btn)
        
        self.hierarchy_btn = QPushButton("📊 View Hierarchy")
        self.hierarchy_btn.setToolTip("View category hierarchy")
        self.hierarchy_btn.setEnabled(False)
        layout.addWidget(self.hierarchy_btn)
        
        layout.addStretch()
        toolbar.setLayout(layout)
        return toolbar
    
    def _create_transaction_table(self) -> QGroupBox:
        group = QGroupBox("Transactions")
        layout = QVBoxLayout()
        
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            'Date', 'Amount', 'Description', 'Merchant', 'Category'
        ])
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        
        layout.addWidget(self.table)
        group.setLayout(layout)
        return group
    
    def _create_statistics_panel(self) -> QGroupBox:
        group = QGroupBox("Statistics")
        layout = QVBoxLayout()
        
        self.stats_text = QTextEdit()
        self.stats_text.setReadOnly(True)
        self.stats_text.setText("No transactions loaded")
        
        layout.addWidget(self.stats_text)
        group.setLayout(layout)
        return group
    
    def _connect_signals(self):
        self.load_btn.clicked.connect(self._on_load_clicked)
        self.classify_btn.clicked.connect(self._on_classify_clicked)
        self.undo_btn.clicked.connect(self._on_undo_clicked)
        self.redo_btn.clicked.connect(self._on_redo_clicked)
        self.hierarchy_btn.clicked.connect(self._on_hierarchy_clicked)
    
    def _on_load_clicked(self):
        filepath, _ = QFileDialog.getOpenFileName(
            self,
            "Open CSV File",
            "",
            "CSV Files (*.csv);;All Files (*)"
        )
        
        if not filepath:
            return
        
        try:
            language = self.language_combo.currentText().lower()
            self.controller.load_csv_file(filepath, language)
            self.controller.classify_all_transactions()
            
            count = len(self.controller.get_all_transactions())
            QMessageBox.information(
                self,
                "Success",
                f"Loaded and classified {count} transactions"
            )
            self.classify_btn.setEnabled(True)
            self.hierarchy_btn.setEnabled(True)
            self._update_undo_redo_buttons()
            
        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"Failed to load CSV file:\n{str(e)}"
            )
    
    def _on_classify_clicked(self):
        try:
            self.controller.classify_all_transactions()
            QMessageBox.information(
                self,
                "Success",
                "Transactions classified successfully"
            )
        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"Classification failed:\n{str(e)}"
            )
    
    def _on_undo_clicked(self):
        if self.controller.undo_last_action():
            self._update_undo_redo_buttons()
    
    def _on_redo_clicked(self):
        if self.controller.redo_last_action():
            self._update_undo_redo_buttons()
    
    def _on_hierarchy_clicked(self):
        try:
            hierarchy = self.controller.get_category_hierarchy()
            
            message = f"{hierarchy.name}\n"
            message += f"Total: ${hierarchy.get_total():.2f} "
            message += f"({hierarchy.get_count()} transactions)\n\n"
            
            for subgroup in hierarchy.subgroups:
                message += f"📁 {subgroup.name}:\n"
                message += f"   ${subgroup.get_total():.2f} "
                message += f"({subgroup.get_count()} transactions)\n"
            
            QMessageBox.information(self, "Category Hierarchy", message)
            
        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"Failed to generate hierarchy:\n{str(e)}"
            )
    
    def _on_transactions_changed(self, transactions):
        self._update_table()
        self._update_statistics()
        self._update_undo_redo_buttons()
    
    def _update_table(self):
        transactions = self.controller.get_all_transactions()
        
        self.table.setRowCount(len(transactions))
        
        for row, transaction in enumerate(transactions):
            date_item = QTableWidgetItem(transaction.date.strftime('%Y-%m-%d'))
            self.table.setItem(row, 0, date_item)
            amount_item = QTableWidgetItem(f"${transaction.amount:.2f}")
            amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.table.setItem(row, 1, amount_item)
            desc_item = QTableWidgetItem(transaction.description)
            self.table.setItem(row, 2, desc_item)
            merchant_item = QTableWidgetItem(transaction.merchant)
            self.table.setItem(row, 3, merchant_item)
            category_item = QTableWidgetItem(transaction.category)
            self.table.setItem(row, 4, category_item)
    
    def _update_statistics(self):
        try:
            stats = self.controller.get_statistics()
            
            text = "=== SUMMARY ===\n"
            summary = stats['summary']
            text += f"Total Transactions: {summary['total_transactions']}\n"
            text += f"Total Amount: ${summary['total_amount']:.2f}\n"
            text += f"Average Amount: ${summary['average_amount']:.2f}\n"
            text += f"Min Amount: ${summary['min_amount']:.2f}\n"
            text += f"Max Amount: ${summary['max_amount']:.2f}\n\n"
            
            text += "=== BY CATEGORY ===\n"
            for category, data in sorted(stats['by_category'].items()):
                text += f"{category}:\n"
                text += f"  Count: {data['count']}\n"
                text += f"  Total: ${data['total']:.2f}\n"
                text += f"  Average: ${data['average']:.2f}\n\n"
            
            if stats['top_merchants']:
                text += "=== TOP MERCHANTS ===\n"
                for merchant_data in stats['top_merchants'][:5]:
                    text += f"{merchant_data['merchant']}: "
                    text += f"${merchant_data['total']:.2f}\n"
            
            self.stats_text.setText(text)
            
        except Exception as e:
            self.stats_text.setText(f"Error calculating statistics:\n{str(e)}")
    
    def _update_undo_redo_buttons(self):
        self.undo_btn.setEnabled(self.controller.can_undo())
        self.redo_btn.setEnabled(self.controller.can_redo())