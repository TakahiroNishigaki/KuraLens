"""対策なしの一覧画面。わざと重い作りにして、表示までの時間を測る。"""
import sys
import time
from pathlib import Path

from PySide6.QtCore import QSize, Qt, QTimer
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QApplication, QLabel, QListWidget, QListWidgetItem, QPushButton, QVBoxLayout, QWidget,
)

IMAGE_DIR = Path(__file__).resolve().parent.parent / "dummy_data" / "project_300"
THUMB_SIZE = 160


class SlowGallery(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("KuraLens - 対策なし")
        self.resize(1100, 750)

        self.clock = QLabel()   # 画面が固まると、この数字も止まる
        self.button = QPushButton("プロジェクトを開く")
        self.button.clicked.connect(self.open_project)
        self.result = QLabel("ボタンを押すと計測します")

        self.view = QListWidget()
        self.view.setViewMode(QListWidget.ViewMode.IconMode)
        self.view.setResizeMode(QListWidget.ResizeMode.Adjust)
        self.view.setMovement(QListWidget.Movement.Static)
        self.view.setIconSize(QSize(THUMB_SIZE, THUMB_SIZE))
        self.view.setGridSize(QSize(THUMB_SIZE + 20, THUMB_SIZE + 40))

        layout = QVBoxLayout(self)
        for widget in (self.clock, self.button, self.result, self.view):
            layout.addWidget(widget)

        self.started = time.perf_counter()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_clock)
        self.timer.start(50)

    def update_clock(self):
        self.clock.setText(f"動作中: {time.perf_counter() - self.started:.1f}")

    def open_project(self):
        start = time.perf_counter()
        self.view.clear()

        # 重い原因: 元の大きな画像を、全部読み終わるまで画面に戻らない
        paths = sorted(IMAGE_DIR.glob("*.png"))
        for path in paths:
            pixmap = QPixmap(str(path)).scaled(
                THUMB_SIZE, THUMB_SIZE,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            self.view.addItem(QListWidgetItem(QIcon(pixmap), path.stem))

        self.view.viewport().repaint()  # 実際に描き終わるまで待つ
        seconds = time.perf_counter() - start

        message = f"対策なし / {len(paths)}枚 / 表示まで {seconds:.2f}秒"
        self.result.setText(message)
        print(message, flush=True)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SlowGallery()
    window.show()
    sys.exit(app.exec())
