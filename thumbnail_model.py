import os
import sys
import time
from pathlib import Path

from PySide6.QtCore import QAbstractListModel, QModelIndex, QSize, Qt, QTimer,QRunnable,QObject,Signal,Slot,QThreadPool
from PySide6.QtGui import QPixmap,QImage
from PySide6.QtWidgets import QApplication, QLabel, QListView, QPushButton, QVBoxLayout, QWidget,QComboBox

from settings import THUMB_SIZE
from thumbnail_task import BackgroundTask


class ThumbnailModel(QAbstractListModel):
    """一覧から聞かれたことに答える係。画像は、聞かれたときに初めて読む。"""

    def __init__(self, threadpool, paths, small_image_dir):
        super().__init__()
        self.threadpool = threadpool
        self.paths = paths
        self.small_image_dir = small_image_dir
        # 一度読んだ画像を覚えておく{行番号: 画像}
        self.cache = {}
        # 二重でBackgroundTaskに発注しないようにするためのset
        self.loading = set()
        # 画像が準備中の時の仮画像
        self.placeholder = QPixmap(THUMB_SIZE, THUMB_SIZE)
        self.placeholder.fill(Qt.GlobalColor.darkGray)
        self.started = time.perf_counter()



    def rowCount(self, parent=QModelIndex()):
        """「全部で何件ある？」に答える。"""
        return 0 if parent.isValid() else len(self.paths)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        """「この行の文字は？」「この行の画像は？」に答える。"""
        if not index.isValid():
            return None
        if role == Qt.ItemDataRole.DisplayRole:
            return self.paths[index.row()].stem
        if role == Qt.ItemDataRole.DecorationRole:
            return self.thumbnail(index.row())
        return None

    def thumbnail(self, row):

        if row not in self.cache:
            # 画像準備中の場合は仮画像を返す
            if row in self.loading:
                return self.placeholder
            # small imageのパスを作成
            small_image_name = "_".join([self.paths[row].stem, "256.png"])
            small_image_path = os.path.join(self.small_image_dir, small_image_name)

            # 縮小版imageがない場合は作成
            # サイズは256
            if not os.path.exists(small_image_path):
                self.loading.add(row)
                task = BackgroundTask(row, str(self.paths[row]), small_image_path)
                task.signals.result.connect(self.on_loaded)
                self.threadpool.start(task)
                return self.placeholder
            else:
                self.cache[row] = QPixmap(small_image_path).scaled(
                    THUMB_SIZE, THUMB_SIZE,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
        return self.cache.get(row)

    def on_loaded(self, row, image):
        print(f'{row = }')
        pixmap = QPixmap.fromImage(image).scaled(
                    THUMB_SIZE, THUMB_SIZE,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
        self.cache[row] = pixmap
        index = self.index(row)
        # modelからviewにrepaintを依頼する
        # 変更は1つしかないので同じindexを2つ入れている
        self.dataChanged.emit(index, index)
        self.loading.discard(row)

        if not self.loading:
            now = time.perf_counter()
            print(f"表示範囲内の画像がすべて表示されるまでの時間: {now - self.started:.3f}")