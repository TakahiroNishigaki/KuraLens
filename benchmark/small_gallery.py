"""対策1: 見える分だけ読む一覧画面。表示までの時間と、スクロール中の停止を測る。"""
import os
import sys
import time
from pathlib import Path

from PySide6.QtCore import QAbstractListModel, QModelIndex, QSize, Qt, QTimer
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QApplication, QLabel, QListView, QPushButton, QVBoxLayout, QWidget

IMAGE_DIR = Path(__file__).resolve().parent.parent / "dummy_data" / "project_300"
SMALL_IMAGE_DIR = Path(__file__).resolve().parent.parent / "dummy_data" / "project_small_300"
SMALL_IMAGE_DIR.mkdir(parents=True, exist_ok=True)
THUMB_SIZE = 160
SMALL_IMAGE_SIZE = 256

class ThumbnailModel(QAbstractListModel):
    """一覧から聞かれたことに答える係。画像は、聞かれたときに初めて読む。"""

    def __init__(self, paths):
        super().__init__()
        self.paths = paths
        self.cache = {}  # 一度読んだ画像を覚えておく（行番号 → 画像）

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
            # small imageのパスを作成
            small_image_name = "_".join([self.paths[row].stem, "256.png"])
            small_image_path = os.path.join(SMALL_IMAGE_DIR, small_image_name)

            # 縮小版imageがない場合は作成
            # サイズは256
            if not os.path.exists(small_image_path):
                saved = QPixmap(str(self.paths[row])).scaled(
                    SMALL_IMAGE_SIZE, SMALL_IMAGE_SIZE,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                ).save(small_image_path)

                if not saved:
                    print(f'縮小版イメージの保存に失敗しました {saved = }')

            self.cache[row] = QPixmap(small_image_path).scaled(
                THUMB_SIZE, THUMB_SIZE,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        return self.cache[row]


class VisibleGallery(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("KuraLens - 見える分だけ | Small Image Version")
        self.resize(1100, 750)

        self.clock = QLabel()
        self.button = QPushButton("プロジェクトを開く")
        self.button.clicked.connect(self.open_project)
        self.result = QLabel("ボタンを押すと計測します")

        self.model = None
        self.view = QListView()
        self.view.setViewMode(QListView.ViewMode.IconMode)
        self.view.setResizeMode(QListView.ResizeMode.Adjust)
        self.view.setMovement(QListView.Movement.Static)
        self.view.setIconSize(QSize(THUMB_SIZE, THUMB_SIZE))
        self.view.setGridSize(QSize(THUMB_SIZE + 20, THUMB_SIZE + 40))
        # 「全部同じ大きさ」と伝える。これがないと、大きさを調べるために300枚全部を読んでしまう
        self.view.setUniformItemSizes(True)

        layout = QVBoxLayout(self)
        for widget in (self.clock, self.button, self.result, self.view):
            layout.addWidget(widget)

        self.started = self.last_tick = time.perf_counter()
        self.longest_stop = 0.0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_clock)
        self.timer.start(50)

    def update_clock(self):
        now = time.perf_counter()
        self.longest_stop = max(self.longest_stop, now - self.last_tick)
        self.last_tick = now
        loaded = len(self.model.cache) if self.model else 0
        self.clock.setText(
            f"動作中: {now - self.started:.1f} / 読んだ画像: {loaded}枚"
            f" / 開いた後の最長停止: {self.longest_stop:.2f}秒"
        )

    def open_project(self):
        start = time.perf_counter()

        # ここでは画像を読まない。パスの一覧だけを渡す
        paths = sorted(IMAGE_DIR.glob("*.png"))
        self.model = ThumbnailModel(paths)
        self.view.setModel(self.model)

        self.view.viewport().repaint()  # 対策なしと同じく、描き終わるまで待つ
        seconds = time.perf_counter() - start

        message = (
            f"見える分だけ / {len(paths)}枚中{len(self.model.cache)}枚を読み込み"
            f" / 表示まで {seconds:.3f}秒"
        )
        self.result.setText(message)
        print(message, flush=True)

        # ここから先は、スクロール中の停止だけを測る
        self.last_tick = time.perf_counter()
        self.longest_stop = 0.0


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = VisibleGallery()
    window.show()
    sys.exit(app.exec())
