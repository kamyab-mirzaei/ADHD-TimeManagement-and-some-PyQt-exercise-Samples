style = """
    /* Main Window & Base */
    QMainWindow, QDialog, QMessageBox {
        background-color: #0f172a;
        color: #f1f5f9;
        font-family: "Segoe UI", "Inter", "Helvetica Neue", sans-serif;
        font-size: 13px;
    }

    /* Labels */
    QLabel {
        background-color: transparent;
        font-weight: 600;
        color: #94a3b8;
    }

    /* Inputs */
    QLineEdit {
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 6px;
        padding: 6px 10px;
        color: #f8fafc;
        min-height: 20px;
    }

    QLineEdit:focus {
        border: 1.5px solid #10b981;
        background-color: #1e293b;
    }

    /* CheckBox */
    QCheckBox {
        background-color: transparent;
        color: #f1f5f9;
        spacing: 8px;
        padding: 4px;
    }

    QCheckBox::indicator {
        width: 16px;
        height: 16px;
        border-radius: 4px;
        border: 1px solid #334155;
        background-color: #1e293b;
    }

    QCheckBox::indicator:hover {
        border: 1px solid #10b981;
    }

    QCheckBox::indicator:checked {
        background-color: #10b981;
        border: 1px solid #10b981;
    }

    /* Primary Button (Calculate) */
    QPushButton {
        background-color: #10b981;
        color: #022c22;
        border: none;
        border-radius: 6px;
        padding: 8px 16px;
        font-weight: 700;
    }

    QPushButton:hover {
        background-color: #34d399;
    }

    QPushButton:pressed {
        background-color: #059669;
    }

    /* Secondary Button (Save) */
    QPushButton#saveBtn {
        background-color: #1e293b;
        color: #34d399;
        border: 1px solid #10b981;
    }

    QPushButton#saveBtn:hover {
        background-color: #064e3b;
        color: #ecfdf5;
    }

    QPushButton#saveBtn:pressed {
        background-color: #065f46;
    }

    /* Destructive / Reset Button (Clear) */
    QPushButton#clearBtn {
        background-color: #1e293b;
        color: #f87171;
        border: 1px solid #475569;
    }

    QPushButton#clearBtn:hover {
        background-color: #450a0a;
        border-color: #ef4444;
        color: #fecaca;
    }

    QPushButton#clearBtn:pressed {
        background-color: #7f1d1d;
    }

    /* TreeView (Data Table) */
    QTreeView {
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 8px;
        alternate-background-color: #172033;
        outline: 0;
    }

    QTreeView::item {
        padding: 6px;
        color: #e2e8f0;
        border-bottom: 1px solid #263349;
    }

    QTreeView::item:hover {
        background-color: #27354f;
    }

    QTreeView::item:selected {
        background-color: #064e3b;
        color: #6ee7b7;
        font-weight: 600;
    }

    QHeaderView::section {
        background-color: #162032;
        color: #94a3b8;
        font-weight: 700;
        border: none;
        border-bottom: 1px solid #334155;
        padding: 8px;
    }
"""

style2 = """
    /* Main Window & Base */
    QMainWindow, QDialog, QMessageBox {
        background-color: #f8fafc;
        color: #0f172a;
        font-family: "Segoe UI", "Inter", "Helvetica Neue", sans-serif;
        font-size: 13px;
    }

    /* Labels */
    QLabel {
        background-color: transparent;
        font-weight: 600;
        color: #475569;
    }

    /* Inputs */
    QLineEdit {
        background-color: #ffffff;
        border: 1px solid #cbd5e1;
        border-radius: 6px;
        padding: 6px 10px;
        color: #0f172a;
        min-height: 20px;
    }

    QLineEdit:focus {
        border: 1.5px solid #059669;
        background-color: #ffffff;
    }

    /* CheckBox */
    QCheckBox {
        background-color: transparent;
        color: #0f172a;
        spacing: 8px;
        padding: 4px;
    }

    QCheckBox::indicator {
        width: 16px;
        height: 16px;
        border-radius: 4px;
        border: 1px solid #cbd5e1;
        background-color: #ffffff;
    }

    QCheckBox::indicator:hover {
        border: 1px solid #059669;
    }

    QCheckBox::indicator:checked {
        background-color: #059669;
        border: 1px solid #059669;
    }

    /* Primary Button (Calculate) */
    QPushButton {
        background-color: #059669;
        color: #ffffff;
        border: none;
        border-radius: 6px;
        padding: 8px 16px;
        font-weight: 700;
    }

    QPushButton:hover {
        background-color: #10b981;
    }

    QPushButton:pressed {
        background-color: #047857;
    }

    /* Secondary Button (Save) */
    QPushButton#saveBtn {
        background-color: #ffffff;
        color: #059669;
        border: 1px solid #059669;
    }

    QPushButton#saveBtn:hover {
        background-color: #ecfdf5;
        color: #047857;
    }

    QPushButton#saveBtn:pressed {
        background-color: #d1fae5;
    }

    /* Destructive / Reset Button (Clear) */
    QPushButton#clearBtn {
        background-color: #ffffff;
        color: #dc2626;
        border: 1px solid #cbd5e1;
    }

    QPushButton#clearBtn:hover {
        background-color: #fef2f2;
        border-color: #ef4444;
        color: #b91c1c;
    }

    QPushButton#clearBtn:pressed {
        background-color: #fee2e2;
    }

    /* TreeView (Data Table) */
    QTreeView {
        background-color: #ffffff;
        border: 1px solid #cbd5e1;
        border-radius: 8px;
        alternate-background-color: #f8fafc;
        outline: 0;
    }

    QTreeView::item {
        padding: 6px;
        color: #1e293b;
        border-bottom: 1px solid #e2e8f0;
    }

    QTreeView::item:hover {
        background-color: #f1f5f9;
    }

    QTreeView::item:selected {
        background-color: #d1fae5;
        color: #065f46;
        font-weight: 600;
    }

    QHeaderView::section {
        background-color: #f1f5f9;
        color: #475569;
        font-weight: 700;
        border: none;
        border-bottom: 1px solid #cbd5e1;
        padding: 8px;
    }
"""
