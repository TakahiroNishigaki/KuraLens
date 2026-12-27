"""KuraLensの計測用に、ダミーのサムネを作る"""

import random
import time
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QGuiApplication, QImage, QLinearGradient, QPainter


COUNT = 300 # 出力画像枚数
SIZE = 1024 # 画像サイズ
OUT_DIR = Path(__file__).resolve().parent.parent / "dummy_data" / "project_300"

def make_noise(rng):
    """写真のようなファイルサイズに近づけるための、ざらざらした画像を作る。"""
    data = rng.randbytes(SIZE * SIZE)
    return QImage(data, SIZE, SIZE, SIZE, QImage.Format.Format_Grayscale8).copy()


def make_image(index, rng, noise):
    """グラデーションの背景に、図形と番号を描いた画像を1枚作る。"""
    image = QImage(SIZE, SIZE, QImage.Format.Format_RGB888)
    hue = rng.randrange(360)

    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)

    # 背景
    gradient = QLinearGradient(0, 0, SIZE, SIZE)
    gradient.setColorAt(0, QColor.fromHsv(hue, 90, 220))
    gradient.setColorAt(1, QColor.fromHsv((hue + 40) % 360, 160, 90))
    painter.fillRect(image.rect(), gradient)

    # 図形
    painter.setPen(Qt.PenStyle.NoPen)
    for _ in range(12):
        painter.setBrush(QColor.fromHsv(rng.randrange(360), 140, 200, 170))
        center = QPointF(rng.randrange(SIZE), rng.randrange(SIZE))
        radius = rng.randrange(60, 220)
        if rng.random() < 0.5:
            painter.drawEllipse(center, radius, radius)
        else:
            painter.drawRect(QRectF(center.x(), center.y(), radius, radius))

    # ざらつき
    painter.setOpacity(0.06)
    painter.drawImage(0, 0, noise)
    painter.setOpacity(1.0)

    # 番号
    painter.setPen(QColor("white"))
    painter.setFont(QFont("Arial", 160, QFont.Weight.Bold))
    painter.drawText(image.rect(), Qt.AlignmentFlag.AlignCenter, f"{index:04d}")
    painter.end()
    return image


def main():
    app = QGuiApplication([])  # 文字を描くために必要
    rng = random.Random(1)     # 毎回同じ画像になるように、乱数を固定する
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    noise = make_noise(rng)

    start = time.perf_counter()
    for index in range(1, COUNT + 1):
        path = OUT_DIR / f"asset_{index:04d}.png"
        if not make_image(index, rng, noise).save(str(path)):
            raise RuntimeError(f"保存できませんでした: {path}")
        if index % 50 == 0:
            print(f"{index} / {COUNT} 枚")

    files = list(OUT_DIR.glob("*.png"))
    total_mb = sum(f.stat().st_size for f in files) / 1024 / 1024
    print(f"完了: {len(files)}枚、合計 {total_mb:.0f}MB、{time.perf_counter() - start:.0f}秒")
    print(f"場所: {OUT_DIR}")


if __name__ == "__main__":
    main()