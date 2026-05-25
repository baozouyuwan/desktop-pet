from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QPainter, QColor, QPen, QPixmap


def generate_default_pet(size=128, output_path=None):
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)

    # Body
    body_rect = QRectF(8, 12, size - 16, size - 24)
    painter.setBrush(QColor("#FF6B9D"))
    painter.setPen(Qt.NoPen)
    painter.drawEllipse(body_rect)

    # Eyes
    painter.setBrush(QColor("white"))
    left_eye = QRectF(size * 0.28, size * 0.28, size * 0.18, size * 0.18)
    right_eye = QRectF(size * 0.54, size * 0.28, size * 0.18, size * 0.18)
    painter.drawEllipse(left_eye)
    painter.drawEllipse(right_eye)

    # Pupils
    painter.setBrush(QColor("#333333"))
    ps = size * 0.07
    painter.drawEllipse(QRectF(size * 0.34, size * 0.32, ps, ps))
    painter.drawEllipse(QRectF(size * 0.59, size * 0.32, ps, ps))

    # Mouth
    pen = QPen(QColor("#333333"), 2)
    painter.setPen(pen)
    painter.setBrush(Qt.NoBrush)
    mouth_rect = QRectF(size * 0.35, size * 0.52, size * 0.30, size * 0.15)
    painter.drawArc(mouth_rect, 0, 180 * 16)

    # Blush
    painter.setBrush(QColor(255, 150, 150, 80))
    painter.setPen(Qt.NoPen)
    painter.drawEllipse(QRectF(size * 0.15, size * 0.48, size * 0.12, size * 0.08))
    painter.drawEllipse(QRectF(size * 0.73, size * 0.48, size * 0.12, size * 0.08))

    painter.end()

    if output_path:
        pixmap.save(output_path, "PNG")

    return pixmap
