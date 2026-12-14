from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtWidgets import QApplication, QWidget, QLabel, QPushButton, QTreeView, QVBoxLayout, QHBoxLayout,QLineEdit,QMainWindow,QMessageBox,QHeaderView,QCheckBox,QSizePolicy,QFileDialog
from PyQt6.QtGui import QStandardItemModel, QDoubleValidator,QIntValidator,QStandardItem,QDesktopServices,QIcon  
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from Core.legacy.interest_rate_calc_style import style,style2
import os
import csv
import ctypes
from pathlib import Path
import sys

myappid = "kamycorp.InterestRateCalculator.windowsmode.v0.9" 
ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)

class FinanceApp(QMainWindow):
    def __init__( self):
        super().__init__()
        self.setWindowTitle('interest rate calculator v0.9.3')
        self.resize(800,600)
        def resource_path(relative_path: str) -> Path:
            if hasattr(sys, "_MEIPASS"):
                return Path(sys._MEIPASS) / relative_path
            return Path(__file__).resolve().parent / relative_path

        # Inside your window __init__:
        icon_path = resource_path("favicon.ico")
        app_icon = QIcon(str(icon_path))
        self.setWindowIcon(app_icon)

        main_window = QWidget()

        # Objects:
        initial_investment_validator = QDoubleValidator(0.00, 999999999.99, 2)
        initial_investment_validator.setNotation(QDoubleValidator.Notation.StandardNotation)
        rate_validator = QDoubleValidator(0.00, 99.99, 2)
        rate_validator.setNotation(QDoubleValidator.Notation.StandardNotation)
        year_validator = QIntValidator(1, 10, self)


        self.rate_text = QLabel('interest Rate (%): ')
        self.rate_input = QLineEdit()
        self.rate_input.setValidator(rate_validator)

        self.initial_text = QLabel('Initial Investment: ')
        self.initial_input = QLineEdit()
        self.initial_input.setValidator(initial_investment_validator)

        self.year_text = QLabel('Hold Period (years): ')
        self.year_input = QLineEdit()
        self.year_input.setValidator(year_validator)

        self.darm_mode_text = QLabel('Dark Mode: ')
        self.dark_mode_check = QCheckBox()
        self.dark_mode_check.setCheckState(Qt.CheckState.Unchecked)

        self.model = QStandardItemModel()
        self.tree_view = QTreeView()
        self.tree_view.setModel(self.model)
        # 1. Disable the horizontal scrollbar
        self.tree_view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        # 2. Force all columns to stretch and fit the available width
        self.tree_view.header().setSectionResizeMode(QHeaderView.ResizeMode.Stretch) #type: ignore
        self.tree_view.setEditTriggers(QTreeView.EditTrigger.NoEditTriggers)
        self.model.setHorizontalHeaderLabels(['Year','Return'])

        self.calc_btn = QPushButton('Calculate')
        self.clear_btn = QPushButton('Clear')
        self.save_btn = QPushButton('Save')



        # CSS tags:
        self.calc_btn = QPushButton('Calculate')
        self.clear_btn = QPushButton('Clear')
        self.clear_btn.setObjectName('clearBtn')  # Links to QPushButton#clearBtn
        self.save_btn = QPushButton('Save')
        self.save_btn.setObjectName('saveBtn') # Links to QPushButton#saveBtn
          

        self.figure = plt.figure()
        self.canvas = FigureCanvas(self.figure)
        # Allow the canvas to shrink and expand dynamically with the Qt layout
        self.canvas.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.canvas.setMinimumSize(0, 0)  # Prevents it from forcing a huge minimum width
        self.canvas.updateGeometry()

        # ... after self.setCentralWidget(main_window) ...
        self.setStyleSheet(style2)
        if not self.dark_mode_check.isChecked:
            self.style_chart()  

        # Design:
        self.master_layout = QVBoxLayout()
        self.row1 = QHBoxLayout()
        self.row2 = QHBoxLayout()
        self.col1 = QVBoxLayout()
        self.col2 = QVBoxLayout()

        self.row1.addWidget(self.rate_text)
        self.row1.addWidget(self.rate_input)
        self.row1.addWidget(self.initial_text)
        self.row1.addWidget(self.initial_input)
        self.row1.addWidget(self.year_text)
        self.row1.addWidget(self.year_input)
        self.row1.addWidget(self.darm_mode_text)
        self.row1.addWidget(self.dark_mode_check)

        self.col1.addWidget(self.tree_view)
        self.col1.addWidget(self.calc_btn)
        self.col1.addWidget(self.clear_btn)
        self.col1.addWidget(self.save_btn)

        self.col2.addWidget(self.canvas)


        self.row2.addLayout(self.col1, 30)
        self.row2.addLayout(self.col2, 70)

        self.master_layout.addLayout(self.row1)
        self.master_layout.addLayout(self.row2)

        main_window.setLayout(self.master_layout)
        self.setCentralWidget(main_window)

        self.save_btn.hide() 


        # Events:
        self.calc_btn.clicked.connect(self.calc_interest)
        self.clear_btn.clicked.connect(self.reset)
        self.save_btn.clicked.connect(self.save)
        self.dark_mode_check.checkStateChanged.connect(self.color_scheme)

    # Functions:
    def calc_interest(self):
        initial_investment = 0
        try:
            initial_investment = float(self.initial_input.text().strip().replace(',',''))
            interest_rate = float(self.rate_input.text().strip().replace(',',''))
            num_years = int(self.year_input.text())
        except ValueError:
            QMessageBox.warning(self, 'Input Error', 'Please provide vaid numbers!')
            return

        total = initial_investment
        for year in range(1, num_years+1):
            total += total * (interest_rate/100)
            item_year = QStandardItem(str(year))
            item_total = QStandardItem("{:.2f}".format(total))
            self.model.appendRow([item_year,item_total])

        self.figure.clear()
        ax = self.figure.subplots()
        self.figure.set_layout_engine("constrained")  # Automatically fits labels inside canvas bounds
        years = list(range(1, num_years+1))
        totals = [initial_investment * (1 + interest_rate/100) ** year for year in years]
        ax.plot(years, totals)
        ax.set_title('Return on Investment')
        ax.set_xlabel('Year')
        ax.set_ylabel('Total')
        self.canvas.draw()
        self.style_chart()
        self.canvas.draw()

        if self.save_btn.isHidden():
            self.save_btn.show()
        

    def reset(self):
        self.initial_input.clear()
        self.rate_input.clear()
        self.year_input.clear()
        self.model.clear()
        self.figure.clear()
        self.canvas.draw()
        if self.save_btn.isVisible():
            self.save_btn.hide() 
        self.style_chart()
        self.canvas.draw()

    def style_chart(self):
        is_dark = self.dark_mode_check.isChecked()

        fig_bg     = "#0f172a" if is_dark else "#f8fafc"
        ax_bg      = "#1e293b" if is_dark else "#ffffff"
        text_color = "#f1f5f9" if is_dark else "#0f172a"
        muted      = "#94a3b8" if is_dark else "#475569"
        grid_color = "#334155" if is_dark else "#cbd5e1"
        line_color = "#10b981" if is_dark else "#059669"

        self.figure.patch.set_facecolor(fig_bg)

        if self.figure.axes:
            ax = self.figure.axes[0]
            ax.set_facecolor(ax_bg)
            ax.title.set_color(text_color)
            ax.xaxis.label.set_color(muted)
            ax.yaxis.label.set_color(muted)
            ax.tick_params(colors=muted, which="both")

            for spine in ax.spines.values():
                spine.set_edgecolor(grid_color)

            ax.grid(True, color=grid_color, linestyle="--", linewidth=0.7, alpha=0.8)

            for line in ax.get_lines():
                line.set_color(line_color)

    def color_scheme(self):
        if not self.dark_mode_check.isChecked():
           self.setStyleSheet(style2)
        else:
            self.setStyleSheet(style)
        self.style_chart()
        self.canvas.draw()
           

    def save(self):
        file_path,_ = QFileDialog.getSaveFileName(
    self,
    "Save Interest Table",
    "interest.csv",                      # Default suggested filename
    "All Files (*)"   # File type filter
)
        if not file_path:
            return
        interest_csv = {}
        folder_path = os.path.dirname(file_path)
        for row in range(self.model.rowCount()):
            year_item = self.model.item(row, 0).text()
            return_item = self.model.item(row, 1).text()
            interest_csv[year_item] = return_item

            initial_investment = self.initial_input.text()
            rate = self.rate_input.text()
        try:    
            with open(os.path.splitext(file_path)[0] + '.csv', mode="w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([f"Your initial investment was {initial_investment} dollars with a rate of {rate}%"])
                writer.writerow(["year", "return"])  # Header row
                for year_item, return_item in interest_csv.items():
                    writer.writerow([year_item, return_item])
            self.canvas.figure.savefig(os.path.splitext(file_path)[0] + '.png', dpi=300, bbox_inches="tight")
            QDesktopServices.openUrl(QUrl.fromLocalFile(folder_path))    
        except OSError:
            QMessageBox.critical(self, 'Error', "Can't save the files.\nPossible fixes:Check Permission, Disk Space,\n Use another folder, Use standard characters for your file name")



if __name__ == '__main__':
    app = QApplication([])
    my_app = FinanceApp()
    my_app.show()
    app.exec()