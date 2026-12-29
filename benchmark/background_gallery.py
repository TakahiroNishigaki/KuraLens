"""対策1: 見える分だけ読む一覧画面。表示までの時間と、スクロール中の停止を測る。"""
import os
import sys
import time
from pathlib import Path

from PySide6.QtCore import QAbstractListModel, QModelIndex, QSize, Qt, QTimer,QRunnable,QObject,Signal,Slot,QThreadPool
from PySide6.QtGui import QPixmap,QImage
from PySide6.QtWidgets import QApplication, QLabel, QListView, QPushButton, QVBoxLayout, QWidget,QComboBox

PROJECT_NAME_LIST = ["100", "300", "1000"]
CURRENT_PROJECT = "1000"
IMAGE_ROOT = Path(__file__).resolve().parent.parent / "dummy_data"
THUMB_SIZE = 160
SMALL_IMAGE_SIZE = 256
THREADPOOL = QThreadPool.globalInstance()
print(THREADPOOL.maxThreadCount())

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
        small_image = QImage(self.src_path).scaled(
            SMALL_IMAGE_SIZE, SMALL_IMAGE_SIZE,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        temp_path = f"{self.dst_path}.{id(self)}.tmp"
        small_image.save(temp_path, "PNG")
        os.replace(temp_path, self.dst_path)
        # small_image.save(self.dst_path)
        self.signals.result.emit(self.row, small_image)



class ThumbnailModel(QAbstractListModel):
    """一覧から聞かれたことに答える係。画像は、聞かれたときに初めて読む。"""

    def __init__(self, paths, small_image_dir):
        super().__init__()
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
                THREADPOOL.start(task)
                return self.placeholder
            else:
                self.cache[row] = QPixmap(small_image_path).scaled(
                    THUMB_SIZE, THUMB_SIZE,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
        return self.cache.get(row)

    def on_loaded(self, row, image):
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

class VisibleGallery(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("KuraLens - 見える分だけ | Small Image Version")
        self.resize(1100, 750)

        self.clock = QLabel()
        self.combo_box = QComboBox()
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

        self.combo_box.addItems(PROJECT_NAME_LIST)
        combo_box_index = self.combo_box.findText(CURRENT_PROJECT)
        self.combo_box.setCurrentIndex(combo_box_index)

        layout = QVBoxLayout(self)
        for widget in (self.clock, self.combo_box, self.button, self.result, self.view):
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

        # プロジェクトごとのdirを作る
        current_project = self.combo_box.currentText()
        image_dir = Path(IMAGE_ROOT / f"project_{current_project}")
        small_image_dir = Path(IMAGE_ROOT / f"project_{current_project}_256")
        small_image_dir.mkdir(parents=True, exist_ok=True)

        # ここでは画像を読まない。パスの一覧だけを渡す
        paths = sorted(image_dir.glob("*.png"))
        THREADPOOL.clear()
        self.model = ThumbnailModel(paths, small_image_dir)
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
