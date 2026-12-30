"""
KuraLensメイン画面
プロジェクトを選んでアセットを一覧表示する
"""

from pathlib import Path

from PySide6.QtCore import QThreadPool
from PySide6.QtWidgets import (
    QComboBox,
    QMainWindow,
    QVBoxLayout,
    QWidget,
)

from settings import IMAGE_ROOT, PROJECT_NAME_LIST
from thumbnail_model import ThumbnailModel
from thumbnail_view import ThumbnailView


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("KuraLens")
        self.resize(1100, 750)

        self.threadpool = QThreadPool.globalInstance()
        self.current_project = "300"

        self.combo_box = QComboBox()
        self.combo_box.addItems(PROJECT_NAME_LIST)
        combo_box_index = self.combo_box.findText(self.current_project)
        self.combo_box.setCurrentIndex(combo_box_index)
        self.combo_box.currentTextChanged.connect(self.open_project)

        self.model = None
        self.view = ThumbnailView()

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        for widget in (self.combo_box, self.view):
            layout.addWidget(widget)
        central_widget.setLayout(layout)

        self.open_project(self.current_project)

    def open_project(self, current_project):
        # プロジェクトごとのdirを作る
        image_dir = Path(IMAGE_ROOT / f"project_{current_project}")
        small_image_dir = Path(IMAGE_ROOT / f"project_{current_project}_256")
        small_image_dir.mkdir(parents=True, exist_ok=True)

        # ここでは画像を読まない。パスの一覧だけを渡す
        paths = sorted(image_dir.glob("*.png"))
        self.threadpool.clear()
        self.model = ThumbnailModel(self.threadpool, paths, small_image_dir)
        self.view.setModel(self.model)
