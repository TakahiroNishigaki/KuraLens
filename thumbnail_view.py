from PySide6.QtCore import QSize
from PySide6.QtWidgets import QListView

from settings import THUMB_SIZE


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
