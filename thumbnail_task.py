import os

from PySide6.QtCore import QObject, QRunnable, Qt, Signal
from PySide6.QtGui import QImage

from settings import SMALL_IMAGE_SIZE


# Signal専用のクラス
class TaskSignals(QObject):
    # 結果データ渡し用
    result = Signal(int, QImage)


class BackgroundTask(QRunnable):
    def __init__(self, row, src_path, dst_path):
        super().__init__()
        # シグナル用クラスのインスタンスをもたせる
        self.signals = TaskSignals()
        self.row = row
        self.src_path = src_path
        self.dst_path = dst_path

    def run(self):
        # 縮小版の画像を保存
        small_image = create_small_image(
            id(self), self.row, self.src_path, self.dst_path
        )
        self.signals.result.emit(self.row, small_image)


def create_small_image(id, row, src_path, dst_path):
    # 縮小版の画像を保存
    small_image = QImage(src_path).scaled(
        SMALL_IMAGE_SIZE,
        SMALL_IMAGE_SIZE,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation,
    )
    temp_path = f"{dst_path}.{id}.tmp"
    small_image.save(temp_path, "PNG")
    os.replace(temp_path, dst_path)

    return small_image
