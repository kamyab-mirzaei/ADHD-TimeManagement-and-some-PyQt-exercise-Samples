style = """
            /* Main Window */
            QWidget {
                background-color: #f8fafc;
                color: #1e293b;
                font-family: "Segoe UI", "Inter", "Helvetica Neue", sans-serif;
                font-size: 13px;
            }

            /* Labels */
            QLabel {
                font-weight: 600;
                color: #475569;
            }

            /* Inputs: LineEdit, ComboBox, DateEdit */
            QLineEdit, QComboBox, QDateEdit {
                background-color: #ffffff;
                border: 1px solid #cbd5e1;
                border-radius: 6px;
                padding: 6px 10px;
                color: #0f172a;
                min-height: 20px;
            }

            QLineEdit:focus, QComboBox:focus, QDateEdit:focus {
                border: 1.5px solid #3b82f6;
                background-color: #ffffff;
            }

            /* Dropdown Arrow Cleanup */
            QComboBox::drop-down, QDateEdit::drop-down {
                border: none;
                width: 24px;
            }

            /* Primary Button (Add Expense) */
            QPushButton {
                background-color: #2563eb;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: 600;
            }

            QPushButton:hover {
                background-color: #1d4ed8;
            }

            QPushButton:pressed {
                background-color: #1e40af;
            }

            /* Destructive Button (Delete Expense) */
            QPushButton#deleteBtn {
                background-color: #fee2e2;
                color: #dc2626;
                border: 1px solid #fecaca;
            }

            QPushButton#deleteBtn:hover {
                background-color: #fecaca;
                color: #b91c1c;
            }

            QPushButton#deleteBtn:pressed {
                background-color: #fca5a5;
            }

            /* Expense Table */
            QTableWidget {
                background-color: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                gridline-color: #f1f5f9;
                outline: 0; /* Removes dotted focus rectangle around clicked cell */
            }

            QTableWidget::item {
                padding: 6px;
                color: #1e293b;
            }

            QTableWidget::item:hover {
                background-color: #f8fafc;
            }

            QTableWidget::item:selected {
                background-color: #dbeafe;
                color: #1e3a8a;
                font-weight: 600;
            }

            QHeaderView::section {
                background-color: #f1f5f9;
                color: #475569;
                font-weight: 700;
                border: none;
                border-bottom: 1px solid #e2e8f0;
                padding: 8px;
            }
        """