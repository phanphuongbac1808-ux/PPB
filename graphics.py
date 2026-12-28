"""Vẽ biểu tượng từ tệp SVG đã nhúng vào resources_rc.py."""
from functools import lru_cache
from PyQt5.QtCore import Qt, QRectF
from PyQt5.QtGui import QPixmap, QPainter, QColor, QPen, QFont
from PyQt5.QtSvg import QSvgRenderer


def canvas(side):
    # Vẽ ở độ phân giải gấp đôi để ảnh rõ khi Windows phóng to màn hình.
    picture = QPixmap(2 * side, 2 * side)
    picture.fill(Qt.transparent)
    painter = QPainter(picture)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.scale(2, 2)
    return picture, painter


@lru_cache(maxsize=40)  # Dùng lại ảnh khi cánh quạt quay hết một vòng.
def device_picture(key, on, angle=0):
    mode = "on" if on else "off"
    picture, painter = canvas(144)
    box = QRectF(0, 0, 144, 144)
    svg = QSvgRenderer(f":/home/images/{key}_{mode}.svg")
    svg.render(painter, box)
    if key == "fan":
        # Chỉ xoay cánh quanh tâm ở (72, 58). Chân và lồng quạt đứng yên.
        painter.translate(72, 58)
        painter.rotate(angle)
        painter.translate(-72, -58)
        blades = QSvgRenderer(f":/home/images/rotor_{mode}.svg")
        blades.render(painter, box)
    painter.end()
    return picture


def progress_picture(on_count, total):
    picture, painter = canvas(96)
    box = QRectF(7, 7, 82, 82)
    painter.setPen(QPen(QColor(255, 255, 255, 55), 8))
    painter.drawEllipse(box)
    painter.setPen(QPen(QColor("#9df7dc"), 8, Qt.SolidLine, Qt.RoundCap))
    # Qt đo góc theo đơn vị 1/16 độ. Bắt đầu ở hướng 12 giờ.
    painter.drawArc(box, 90 * 16, -round(360 * 16 * on_count / total))
    font = QFont("Segoe UI")
    font.setPixelSize(21)
    font.setBold(True)
    painter.setFont(font)
    painter.setPen(Qt.white)
    painter.drawText(box, Qt.AlignCenter, f"{on_count / total:.0%}")
    painter.end()
    return picture
