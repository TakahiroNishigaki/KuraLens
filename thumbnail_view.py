import time
from pathlib import Path

from PySide6.QtCore import QAbstractListModel, QModelIndex, QSize, Qt, QTimer,QRunnable,QObject,Signal,Slot,QThreadPool
from PySide6.QtGui import QPixmap,QImage
from PySide6.QtWidgets import QApplication, QLabel, QListView, QPushButton, QVBoxLayout, QWidget,QComboBox

from settings import THUMB_SIZE, PROJECT_NAME_LIST

class ThumbnailView(QListView):
    def __init__(self):
        super().__init__()
        self.setViewMode(QListView.ViewMode.IconMode)
        self.setResizeMode(QListView.ResizeMode.Adjust)
        self.setMovement(QListView.Movement.Static)
        self.setIconSize(QSize(THUMB_SIZE, THUMB_SIZE))
        self.setGridSize(QSize(THUMB_SIZE + 20, THUMB_SIZE + 40))
        # 「全部同じ大きさ」と伝える。これがないと、大きさを調べるために300枚全部を読んでしまう
        self.setUniformItemSizes(True)
