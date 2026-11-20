from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon,QShortcut,QKeySequence,QFont
from pathlib import Path
from PyQt6.QtWidgets import QApplication,QWidget,QPushButton,QGridLayout,QLineEdit,QVBoxLayout,QHBoxLayout
import ctypes

myappid = "kamycorp.calculator.windowsmode.v1.0" 
ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)

class CalcApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Simple Calculator')
        icon_path = Path(__file__).parent / 'Assets/calculator.ico'
        app_icon = QIcon(str(icon_path))
        self.setWindowIcon(app_icon)
        self.resize(250,300)

        # Objects here:
        self.text_box = QLineEdit()
        self.text_box.setFont(QFont("Helvetica", 24))
        self.grid = QGridLayout()
        self.buttons = ['7','8','9','/',
                '4','5','6','*',
                '1','2','3','-',
                '0','.','=','+',
        ]
        self.clear_button = QPushButton('C')
        self.backspace_button = QPushButton('<')

        row = 0
        col = 0

        for button_text in self.buttons:
            button = QPushButton(button_text)
            button.clicked.connect(self.button_click)
            if button_text == '=':
                self.equal_button = button
            self.grid.addWidget(button, row, col)
            col += 1
            if col > 3:
                col = 0
                row += 1
        self.enter_shortcut = QShortcut(QKeySequence("Return"), self)
        self.enter_shortcut.activated.connect(self.equal_button.click)

        self.numpad_enter = QShortcut(QKeySequence("Enter"), self)
        self.numpad_enter.activated.connect(self.equal_button.click)

        # Style ONLY buttons with objectName == "gridButton"
        self.setStyleSheet("""
            QPushButton {
                min-width: 0px;
                padding: 10px;
                font-size: 24px;
                font-family: Comic Sans Ms;
            }
        """)

        # Designs:
        master_layout = QVBoxLayout()
        row1 = QHBoxLayout()
        row2 = QHBoxLayout()
        row3 = QHBoxLayout()

        row1.addWidget(self.text_box)
        row2.addLayout(self.grid)
        row3.addWidget(self.clear_button)
        row3.addWidget(self.backspace_button)

        master_layout.addLayout(row1)
        master_layout.addLayout(row2)
        master_layout.addLayout(row3)


        self.setLayout(master_layout)
        self.clear_button.clicked.connect(self.button_click)
        self.backspace_button.clicked.connect(self.button_click)


    # functions:
    def button_click(self):
        button = app.sender()
        text = button.text() # type: ignore
        if text == '=':
            try:
                self.text_box.setText(str(eval(self.text_box.text())))
            except:
                self.text_box.setText('Err')
        elif text == 'C':
            self.text_box.clear()
        elif text == '<':
            current_text = self.text_box.text()
            self.text_box.setText(current_text[:-1])
        else:
            current_text = self.text_box.text()
            self.text_box.setText(current_text + text)







# Events:

# Running the app:
if __name__ == "__main__":
    app = QApplication([])
    main_window = CalcApp()
    main_window.show()
    app.exec()