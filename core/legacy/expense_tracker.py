from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QDoubleValidator
from PyQt6.QtWidgets import QApplication,QWidget,QPushButton,QComboBox,QLabel,QVBoxLayout,QHBoxLayout,QTableWidget,QDateEdit,QLineEdit,QTableWidgetItem,QMessageBox
from PyQt6.QtSql import QSqlDatabase, QSqlQuery
import sys
from Core.legacy.expense_tracker_style import style

class ExpenseTrackerApp(QWidget):
    def __init__(self):
        # App settings:
        super().__init__()
        self.resize(550, 500)


        # Objects here:
        self.date_edit = QDateEdit()
        self.category_picker = QComboBox()
        self.amount_edit = QLineEdit()

        validator = QDoubleValidator(0.00, 999999.99, 2)
        validator.setNotation(QDoubleValidator.Notation.StandardNotation) # Blocks scientific notation like '1e5'
        self.amount_edit.setValidator(validator)

        self.description_edit = QLineEdit()
        self.add_expense_btn = QPushButton('Add Expense')
        self.delete_expense_btn = QPushButton('Delete Expense')
        self.delete_expense_btn.setObjectName("deleteBtn")

        self.expense_table = QTableWidget()
        self.expense_table.setColumnCount(5)
        self.expense_table.setHorizontalHeaderLabels(['ID','Date','Category','Amount','Description'])
        self.expense_table.horizontalHeader().setStretchLastSection(True) # type: ignore
        self.expense_table.verticalHeader().setVisible(False) # type: ignore
        # Prevent double-clicking or pressing keys to edit table cells
        self.expense_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        # Highlight the entire row when a cell is clicked (cleaner for deleting)
        self.expense_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

        self.category_picker.addItems(['Food','Transportation','Bills','Entertainment','Stupid Shit','Other'])

        # Designs:
        self.master_layout = QVBoxLayout()
        self.row1 = QHBoxLayout()
        self.row2 = QHBoxLayout()
        self.row3 = QHBoxLayout()

        self.row1.addWidget(QLabel('Date:'))
        self.row1.addWidget(self.date_edit)

        self.row1.addWidget(QLabel('Category:'))
        self.row1.addWidget(self.category_picker)

        self.row2.addWidget(QLabel('Amount:'))
        self.row2.addWidget(self.amount_edit)

        self.row2.addWidget(QLabel('Description:'))
        self.row2.addWidget(self.description_edit)

        self.row3.addWidget(self.add_expense_btn)
        self.row3.addWidget(self.delete_expense_btn)
        

        self.master_layout.addLayout(self.row1)
        self.master_layout.addLayout(self.row2)
        self.master_layout.addLayout(self.row3)
        self.master_layout.addWidget(self.expense_table)

        self.setLayout(self.master_layout)

        self.load_table()

        # Style:
        self.setStyleSheet(style)

        # Event Handlers:
        self.add_expense_btn.clicked.connect(self.add_expense)
        self.delete_expense_btn.clicked.connect(self.delete_expense)


    # Functions:
    def load_table(self):
        self.expense_table.setRowCount(0)
        query = QSqlQuery("SELECT * FROM expenses")
        row = 0

        while query.next():
            expense_id = query.value(0)
            date = query.value(1)
            category = query.value(2)
            amount = query.value(3)
            description = query.value(4)

            self.expense_table.insertRow(row)
            self.expense_table.setItem(row, 0, QTableWidgetItem(str(expense_id)))
            self.expense_table.setItem(row, 1, QTableWidgetItem(date))
            self.expense_table.setItem(row, 2, QTableWidgetItem(category))
            self.expense_table.setItem(row, 3, QTableWidgetItem(str(amount)))
            self.expense_table.setItem(row, 4, QTableWidgetItem(description))

            row += 1

    def add_expense(self):
        if  (self.date_edit.text().strip() and self.amount_edit.text().strip() and self.description_edit.text().strip()):
            row = self.expense_table.currentRow() + 1

            date = self.date_edit.date().toString('MM-dd-yyyy')
            category = self.category_picker.currentText()
            amount_text = self.amount_edit.text().strip().replace(',', '.')
            description = self.description_edit.text()

            try:
                amount = float(amount_text)
                if amount <= 0:
                    raise ValueError("Amount must be positive")
            except ValueError:
                QMessageBox.critical(self, 'Error', 'Please enter a valid positive number for the amount!')
                return

            query = QSqlQuery()
            query.prepare("""
                            INSERT INTO expenses (date, category, amount, description)
                            VALUES (?, ?, ?, ?)
                        """)
            query.addBindValue(date)
            query.addBindValue(category)
            query.addBindValue(amount_text)
            query.addBindValue(description)
            query.exec()
            self.load_table()

            self.date_edit.setDate(QDate.currentDate())
            self.category_picker.setCurrentIndex(0)
            self.amount_edit.clear()
            self.description_edit.clear()

        else:
            QMessageBox.critical(None, 'Error', 'Please fill out the information!')

    def delete_expense(self):
        selected_row = self.expense_table.currentRow()
        # 1. Prevent crash if no row is selected
        if selected_row == -1:
            QMessageBox.warning(self, 'No Selection', 'Please select an expense to delete.')
            return

        # 2. Optional: Ask for confirmation before deleting
        confirm = QMessageBox.question(
            self,
            'Confirm Delete',
            'Are you sure you want to delete this expense?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if confirm != QMessageBox.StandardButton.Yes:
            return
        expense_id = int(self.expense_table.item(selected_row,0).text()) 
        query = QSqlQuery()
        query.prepare('Delete FROM expenses WHERE id = ?')
        query.addBindValue(expense_id)
        query.exec()
        self.load_table()





# Image app run:
if __name__ == "__main__":
    app = QApplication([])
    # Create database
    database = QSqlDatabase.addDatabase('QSQLITE')
    database.setDatabaseName('expenses.db')
    if not database.open():
        QMessageBox.critical(None,'Error','Could not open Database')
        sys.exit(1)

    query = QSqlQuery()
    query.exec("""
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT,
                    category TEXT,
                    amount REAL,
                    description TEXT
                )
            """)
    main_window = ExpenseTrackerApp()
    main_window.show()
    app.exec()