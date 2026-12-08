from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication,QWidget,QLabel,QPushButton,QVBoxLayout,QHBoxLayout
from random import choice

random_words = ['pycode','test','PyQt','Vscode','Linux','Fedora','Ubuntu','10000$']

# App settings:
app = QApplication([])
main_window = QWidget()
main_window.setWindowTitle('Hello')
main_window.resize(300,200)

# Objects here:
title_text = QLabel('Click to see a random word!')
text1 = QLabel('?')
text2 = QLabel('?')
text3 = QLabel('?')
button1 = QPushButton('click')
button2 = QPushButton('click')
button3 = QPushButton('click')
# Designs:
master_layout = QVBoxLayout()
row1 = QHBoxLayout()
row2 = QHBoxLayout()
row3 = QHBoxLayout()

row1.addWidget(title_text, alignment=Qt.AlignmentFlag.AlignCenter)

row2.addWidget(text1, alignment=Qt.AlignmentFlag.AlignCenter)
row2.addWidget(text2, alignment=Qt.AlignmentFlag.AlignCenter)
row2.addWidget(text3, alignment=Qt.AlignmentFlag.AlignCenter)

row3.addWidget(button1, alignment=Qt.AlignmentFlag.AlignCenter)
row3.addWidget(button2, alignment=Qt.AlignmentFlag.AlignCenter)
row3.addWidget(button3, alignment=Qt.AlignmentFlag.AlignCenter)

master_layout.addLayout(row1)
master_layout.addLayout(row2)
master_layout.addLayout(row3)

main_window.setLayout(master_layout)

# functions

def display_word(label:QLabel):
    word = choice(random_words)
    label.setText(word)

# Events:
button1.clicked.connect(lambda: display_word(text1))
button2.clicked.connect(lambda: display_word(text2))
button3.clicked.connect(lambda: display_word(text3))

# Running the app:
main_window.show()
app.exec()