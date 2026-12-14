import os
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication,QWidget,QPushButton,QListWidget,QComboBox,QLabel,QVBoxLayout,QHBoxLayout,QFileDialog,QErrorMessage
from PyQt6.QtGui import QPixmap
from PIL import Image,ImageEnhance,ImageFilter


class ImageApp(QWidget):
    def __init__(self):
        # App settings:
        super().__init__()
        self.resize(900, 600)
        self.editor = Editor(self)
        self.working_directory = ''

        # Objects here:
        self.file_not_found = QErrorMessage(self)
        self.select_folder_button = QPushButton('Select Folder')
        self.items_list = QListWidget()
        self.left_button = QPushButton('Left')
        self.right_button = QPushButton('Right')
        self.mirror_button = QPushButton('Mirror')
        self.Sharpness_button = QPushButton('Sharpness')
        self.gray_buttton = QPushButton('Gray')
        self.saturation_button = QPushButton('Saturation')
        self.contrast_button = QPushButton('Contrast')
        self.blur_button = QPushButton('Blur')
        self.image_holder = QLabel('image placeholder')
        self.image_holder.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.choose_filter_option = QComboBox()
        self.choose_filter_option.addItem('Original')
        self.choose_filter_option.addItem('Left')
        self.choose_filter_option.addItem('Right')
        self.choose_filter_option.addItem('Mirror')
        self.choose_filter_option.addItem('Sharpness')
        self.choose_filter_option.addItem('Gray')
        self.choose_filter_option.addItem('Saturation')
        self.choose_filter_option.addItem('Contrast')
        self.choose_filter_option.addItem('Blur')


        self.master_layout = QHBoxLayout()
        self.col1 = QVBoxLayout()
        self.col2 = QVBoxLayout()
        self.col1.maximumSize()

        # Designs:
        self.col1.addWidget(self.select_folder_button)
        self.col1.addWidget(self.items_list)
        self.col1.addWidget(self.choose_filter_option)
        self.col1.addWidget(self.left_button)
        self.col1.addWidget(self.right_button)
        self.col1.addWidget(self.mirror_button)
        self.col1.addWidget(self.Sharpness_button)
        self.col1.addWidget(self.gray_buttton)
        self.col1.addWidget(self.saturation_button)
        self.col1.addWidget(self.contrast_button)
        self.col1.addWidget(self.blur_button)

        self.col2.addWidget(self.image_holder)

        self.master_layout.addLayout(self.col1, 20)
        self.master_layout.addLayout(self.col2, 80)

        self.setLayout(self.master_layout)

        # Event Handlers:
        self.select_folder_button.clicked.connect(self.get_work_dorectory)
        self.items_list.currentRowChanged.connect(self.load_image)
        self.left_button.clicked.connect(self.editor.left)
        self.right_button.clicked.connect(self.editor.right)
        self.mirror_button.clicked.connect(self.editor.mirror)
        self.Sharpness_button.clicked.connect(self.editor.sharpness)
        self.gray_buttton.clicked.connect(self.editor.gray)
        self.saturation_button.clicked.connect(self.editor.saturation)
        self.contrast_button.clicked.connect(self.editor.contrast)
        self.blur_button.clicked.connect(self.editor.blur)
        self.choose_filter_option.currentIndexChanged.connect(self.search_filter)

    # Functions:
        # Filter Files and Extesions
    def filter(self, files, extensions):
        result = []
        for file in files:
            for ext in extensions:
                if file.endswith(ext):
                    result.append(file)
        return result
        # Choose Current Work Directory
    def get_work_dorectory(self):
        self.working_directory = QFileDialog.getExistingDirectory()
        if not self.working_directory:
            return
        extensions = ['.jpg', '.jpeg', '.png']
        filenames = self.filter(os.listdir(self.working_directory), extensions)
        self.items_list.clear()
        for filename in filenames:
            self.items_list.addItem(filename)

    def load_image(self):
        if self.items_list.currentRow() >= 0:
            filename = self.items_list.currentItem().text() # type: ignore
            self.editor.load_image(filename)
            self.editor.show_image(os.path.join(self.working_directory, self.editor.filename)) # type: ignore

    def search_filter(self):
        if self.items_list.currentRow() >= 0:
            filter_name = self.choose_filter_option.currentText()
            self.editor.apply_filter(filter_name=filter_name)






    # Editor:
class Editor:
    def __init__(self, app: "ImageApp"):
        self.app = app
        self.image = None
        self.original = None
        self.filename:str | None = None
        self.save_folder = 'edits/'

    def load_image(self, filename:str):
        self.filename = filename
        self.fullname = os.path.join(self.app.working_directory, self.filename)
        self.image = Image.open(self.fullname)
        self.original = self.image.copy()

    def save_image(self):
        path = os.path.join(self.app.working_directory, self.save_folder)
        if not (os.path.exists(path) or os.path.isdir(path)):
            os.mkdir(path)
        if self.filename == None or self.image == None:
            self.app.file_not_found.showMessage("No file loadad. Please load an image first.")
        else:
            fullname = os.path.join(path, self.filename)
            self.image.save(fullname)

    def show_image(self, path):
        dpr = self.app.image_holder.devicePixelRatioF()
        width = int(self.app.image_holder.width() * dpr)
        height = int(self.app.image_holder.height() * dpr)
        image = QPixmap(path)
        image = image.scaled(width, height, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        image.setDevicePixelRatio(dpr)
        self.app.image_holder.setPixmap(image)



    def left(self):
        self.image = self.image.rotate(90)
        self.save_image()
        image_path = os.path.join(self.app.working_directory, self.save_folder, self.filename)
        self.show_image(image_path)

    def right(self):
        self.image = self.image.rotate(-90)
        self.save_image()
        image_path = os.path.join(self.app.working_directory, self.save_folder, self.filename)
        self.show_image(image_path)

    def mirror(self):
        self.image = self.image.transpose(Image.FLIP_LEFT_RIGHT)
        self.save_image()
        image_path = os.path.join(self.app.working_directory, self.save_folder, self.filename)
        self.show_image(image_path)

    def gray(self):
        self.image = self.image.convert('L')
        self.save_image()
        image_path = os.path.join(self.app.working_directory, self.save_folder, self.filename)
        self.show_image(image_path)

    def sharpness(self):
        self.image = ImageEnhance.Sharpness(self.image).enhance(1.6)
        self.save_image()
        image_path = os.path.join(self.app.working_directory, self.save_folder, self.filename)
        self.show_image(image_path)

    def saturation(self):
        self.image = ImageEnhance.Color(self.image).enhance(1.1)
        self.save_image()
        image_path = os.path.join(self.app.working_directory, self.save_folder, self.filename)
        self.show_image(image_path)

    def contrast(self):
        self.image = ImageEnhance.Contrast(self.image).enhance(1.2)
        self.save_image()
        image_path = os.path.join(self.app.working_directory, self.save_folder, self.filename)
        self.show_image(image_path)

    def blur(self):
        self.image = self.image.filter(ImageFilter.BLUR)
        self.save_image()
        image_path = os.path.join(self.app.working_directory, self.save_folder, self.filename)
        self.show_image(image_path)
                                                               

    def apply_filter(self, filter_name):
        if filter_name == "Original":
            self.image = self.original.copy()
        else:
            filter_mapping = { 
                'Left' : lambda image: image.rotate(90),
                'Right' : lambda image: image.rotate(-90),
                'Mirror' : lambda image: image.transpose(Image.FLIP_LEFT_RIGHT),
                'Sharpness' : lambda image: ImageEnhance.Sharpness(image).enhance(1.6),
                'Gray' : lambda image: self.image.convert('L'),
                'Saturation' : lambda image: ImageEnhance.Color(image).enhance(1.1),
                'Contrast' : lambda image: ImageEnhance.Contrast(image).enhance(1.2),
                'Blur' : lambda image: image.filter(ImageFilter.BLUR),
            }
            filter_function = filter_mapping.get(filter_name)
            if filter_function:
                self.image = filter_function(self.image)
                self.save_image()
                image_path = os.path.join(self.app.working_directory, self.save_folder, self.filename)
                self.show_image(image_path)
            else:
                pass
        self.save_image()
        image_path = os.path.join(self.app.working_directory, self.save_folder, self.filename)
        self.show_image(image_path)


# Image app run:
if __name__ == "__main__":
    app = QApplication([])
    main_window = ImageApp()
    main_window.show()
    app.exec()