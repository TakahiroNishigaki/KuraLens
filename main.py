import sys

from PySide6.QtWidgets import (
    QApplication,
)

from main_window import VisibleGallery

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = VisibleGallery()
    window.show()
    sys.exit(app.exec())
