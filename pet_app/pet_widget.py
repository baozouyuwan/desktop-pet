import os

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap, QMovie
from PySide6.QtWidgets import QLabel


class PetWidget(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._movie = None
        self._pixmap = None
        self._current_path = None
        self.setStyleSheet("background: transparent;")
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_OpaquePaintEvent, False)

    def load_image(self, file_path, size=128):
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Image not found: {file_path}")

        suffix = os.path.splitext(file_path)[1].lower()
        if suffix == ".gif":
            return self._load_animated(file_path)
        elif suffix in (".png", ".jpg", ".jpeg", ".bmp", ".webp"):
            return self._load_static(file_path, size)
        else:
            raise ValueError(f"Unsupported format: {suffix}")

    def _load_static(self, file_path, size):
        pixmap = QPixmap(file_path)
        if pixmap.isNull():
            raise ValueError("Could not load image. File may be corrupted.")
        scaled = pixmap.scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self._clear_current()
        self._pixmap = scaled
        self.setPixmap(scaled)
        self._current_path = file_path
        self.setFixedSize(scaled.size())
        return True

    def _load_animated(self, file_path):
        movie = QMovie(file_path)
        if not movie.isValid():
            raise ValueError("Could not load GIF. File may be corrupted.")
        self._clear_current()
        self._movie = movie
        self.setMovie(movie)
        movie.setCacheMode(QMovie.CacheAll)
        movie.start()
        self._current_path = file_path
        frame = movie.frameRect()
        self.setFixedSize(frame.size())
        return True

    def _clear_current(self):
        if self._movie:
            self._movie.stop()
            self._movie = None
        self._pixmap = None
        self.clear()

    def current_path(self):
        return self._current_path
