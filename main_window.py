"""対策1: 見える分だけ読む一覧画面。表示までの時間と、スクロール中の停止を測る。"""
import os
import sys
import time
from pathlib import Path

from PySide6.QtCore import QAbstractListModel, QModelIndex, QSize, Qt, QTimer,QRunnable,QObject,Signal,Slot,QThreadPool
from PySide6.QtGui import QPixmap,QImage
from PySide6.QtWidgets import QApplication, QLabel, QListView, QPushButton, QVBoxLayout, QWidget,QComboBox,QMainWindow

from settings import THUMB_SIZE, PROJECT_NAME_LIST,IMAGE_ROOT
from thumbnail_view import ThumbnailView
from thumbnail_model import ThumbnailModel


class VisibleGallery(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("KuraLens - 見える分だけ | Small Image Version")
        self.resize(1100, 750)

        self.threadpool = QThreadPool.globalInstance()
        self.current_project = "300"

        self.clock = QLabel()
        self.combo_box = QComboBox()
        self.button = QPushButton("プロジェクトを開く")
        self.button.clicked.connect(self.open_project)
        self.result = QLabel("ボタンを押すと計測します")

        self.model = None
        self.view = ThumbnailView()

        self.combo_box.addItems(PROJECT_NAME_LIST)
        combo_box_index = self.combo_box.findText(self.current_project)
        self.combo_box.setCurrentIndex(combo_box_index)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(self)
        for widget in (self.clock, self.combo_box, self.button, self.result, self.view):
            layout.addWidget(widget)
        central_widget.setLayout(layout)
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

        # プロジェクトごとのdirを作る
        current_project = self.combo_box.currentText()
        image_dir = Path(IMAGE_ROOT / f"project_{current_project}")
        small_image_dir = Path(IMAGE_ROOT / f"project_{current_project}_256")
        small_image_dir.mkdir(parents=True, exist_ok=True)

        # ここでは画像を読まない。パスの一覧だけを渡す
        paths = sorted(image_dir.glob("*.png"))
        self.threadpool.clear()
        self.model = ThumbnailModel(self.threadpool, paths, small_image_dir)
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