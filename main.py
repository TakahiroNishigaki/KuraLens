import sys
from pathlib import Path

from PySide6.QtCore import QAbstractListModel, QModelIndex, QSize, Qt, QTimer,QRunnable,QObject,Signal,Slot,QThreadPool
from PySide6.QtGui import QPixmap,QImage
from PySide6.QtWidgets import QApplication, QLabel, QListView, QPushButton, QVBoxLayout, QWidget,QComboBox

from main_window import VisibleGallery

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = VisibleGallery()
    window.show()
    sys.exit(app.exec())
