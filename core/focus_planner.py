from PyQt6.QtCore import Qt,QSize
from PyQt6.QtWidgets import QMainWindow, QWidget, QApplication, QGridLayout, QVBoxLayout, QHBoxLayout,QToolButton,QMenu,QComboBox,QInputDialog,QTimeEdit,QCheckBox,QPushButton,QScrollArea,QDialog,QFormLayout,QDialogButtonBox,QLabel,QButtonGroup,QFrame,QSizePolicy
from PyQt6.QtGui import QIcon
from PyQt6 import QtSvg  # to keep Qt's SVG plugin bundled in final .exe
import sys
from pathlib import Path
from Core.focus_app_qss import style

# helper func to resolve paths :: most works in dev and in production
def resource_path(relative_path: str) -> str:
    base_path = getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)
    return str(Path(base_path) / relative_path)

class FocusPlanner(QMainWindow):
    def __init__(self, /, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle('Focus Planner')
        self.resize(960,540)
        main_window = QWidget(parent=self)

    # Objects:
        # top-left:
        self.top_label = QLabel('Today')
        self.bell_svg = QLabel()
        bell_svg_path = resource_path("icons/Alarm-Bell-Ring.svg")
        self.bell_svg.setPixmap(QIcon(bell_svg_path).pixmap(QSize(20, 20)))
        self.bell_svg.setFixedSize(20, 20)
        self.reminder_on_label = QLabel('Reminders on')
        # top-right:
        self.row_1_col_2 = QHBoxLayout()
        self.row_1_col_2.setSpacing(14)

        self.days_container = QFrame()
        self.days_container.setObjectName("daysContainer")
        days_pill_layout = QHBoxLayout(self.days_container)
        days_pill_layout.setContentsMargins(0, 0, 0, 0)
        days_pill_layout.setSpacing(0)

        self.days_btn_group = QButtonGroup(self)
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

        for idx, day in enumerate(days):
            btn = QPushButton(day)
            btn.setCheckable(True)
            btn.setObjectName("dayBtn")
            days_pill_layout.addWidget(btn)
            self.days_btn_group.addButton(btn, idx)

        self.days_btn_group.button(2).setChecked(True)  # Wed checked as in Figma

                # 1. Prevent the wrapper QFrame from stretching vertically
        self.days_container.setSizePolicy(
            QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed
        )

                # 2. Align it vertically centered inside self.row_1_col_2
        self.row_1_col_2.addWidget(
            self.days_container, alignment=Qt.AlignmentFlag.AlignVCenter
)

        # | pipe separator:
        separator = QFrame()
        separator.setObjectName("headerSeparator")
        separator.setFrameShape(QFrame.Shape.VLine)
        separator.setFixedHeight(28)

        self.settings = QLabel()
        settings_svg_path = resource_path("icons/Settings.svg")
        self.settings.setPixmap(QIcon(settings_svg_path).pixmap(QSize(22, 22)))
        self.settings.setFixedSize(22, 22)


    # Design:
        # defining the layouts:
        self.master_layout = QVBoxLayout()
        self.row1 = QHBoxLayout()
        self.row2 = QHBoxLayout()
        self.row_1_col_1 = QVBoxLayout()
        # row 1 col 2 is defined higher.
        self.row_1_col_1_row2 = QHBoxLayout()

        # populating the layouts:
        self.row_1_col_1.addWidget(self.top_label)
        self.row_1_col_1_row2.addWidget(self.bell_svg)
        self.row_1_col_1_row2.addWidget(self.reminder_on_label)
        self.row_1_col_1.addLayout(self.row_1_col_1_row2)
        self.row1.addLayout(self.row_1_col_1)
        self.row1.addStretch()  # <-- Pushes row_1_col_2 all the way to the right!
        self.row1.addLayout(self.row_1_col_2)
            # ro 1 col 2 already has recieved days button group.
        self.row_1_col_2.addWidget(separator)

        self.row_1_col_2.addWidget(self.settings)
        self.master_layout.addLayout(self.row1, 50)
        self.master_layout.addLayout(self.row2, 50)



            # Styles:
        main_window.setObjectName("mainWindow")
        self.top_label.setObjectName("todayTitle")
        self.reminder_on_label.setObjectName("reminderLabel")
        self.master_layout.setContentsMargins(36, 28, 36, 28)
        main_window.setStyleSheet(style)

        main_window.setLayout(self.master_layout)
        self.setCentralWidget(main_window)



if __name__ == '__main__':
    app = QApplication([])
    window = FocusPlanner()
    window.show()
    app.exec()