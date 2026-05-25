from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QMenu, QFileDialog, QMessageBox,
)

from .pet_widget import PetWidget
from .resources import DEFAULT_PET_PATH, PET_SIZE_OPTIONS, SUPPORTED_EXTENSIONS


class MainWindow(QWidget):
    def __init__(self, settings):
        super().__init__()
        self._settings = settings
        self._dragging = False
        self._drag_offset = None
        self._save_timer = QTimer(self)
        self._save_timer.setSingleShot(True)
        self._save_timer.timeout.connect(self._do_save_position)
        self._init_ui()
        self._restore_state()

    def _init_ui(self):
        self.setWindowFlags(
            Qt.FramelessWindowHint
            | Qt.WindowStaysOnTopHint
            | Qt.Tool
            | Qt.SubWindow
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setFocusPolicy(Qt.NoFocus)
        self.setStyleSheet("background: transparent;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.pet_widget = PetWidget(self)
        layout.addWidget(self.pet_widget)

    def _restore_state(self):
        size = self._settings.pet_size()
        image_path = self._settings.image_path()
        if image_path:
            self._load_image_safe(image_path, size)
        else:
            self._load_image_safe(DEFAULT_PET_PATH, size)

        pos = self._settings.window_position()
        if pos:
            self.move(pos[0], pos[1])
        else:
            screen = self.screen().availableGeometry()
            x = (screen.width() - self.width()) // 2
            y = (screen.height() - self.height()) // 2
            self.move(x, y)

    def _load_image_safe(self, path, size):
        try:
            self.pet_widget.load_image(path, size)
            self.adjustSize()
        except Exception:
            try:
                self.pet_widget.load_image(DEFAULT_PET_PATH, size)
                self.adjustSize()
            except Exception:
                pass

    def change_pet_image(self, file_path):
        size = self._settings.pet_size()
        try:
            self.pet_widget.load_image(file_path, size)
            self.adjustSize()
            self._settings.set_image_path(file_path)
        except ValueError as e:
            QMessageBox.warning(self, "Error", str(e))

    def reload_default(self):
        size = self._settings.pet_size()
        try:
            self.pet_widget.load_image(DEFAULT_PET_PATH, size)
            self.adjustSize()
            self._settings.set_image_path("")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Could not load default pet: {e}")

    def change_pet_size(self, size):
        current_path = self.pet_widget.current_path()
        image_path = current_path if current_path else DEFAULT_PET_PATH
        self._load_image_safe(image_path, size)
        self._settings.set_pet_size(size)

    def current_pet_path(self):
        return self.pet_widget.current_path()

    # -- Drag handling --
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._dragging = True
            self._drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if self._dragging:
            new_pos = event.globalPosition().toPoint() - self._drag_offset
            self.move(new_pos)
            self._save_timer.start(500)
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self._dragging:
            self._dragging = False
            self._save_timer.stop()
            self._do_save_position()
            event.accept()

    def _do_save_position(self):
        self._settings.set_window_position(self.x(), self.y())

    # -- Context menu --
    def contextMenuEvent(self, event):
        menu = QMenu(self)

        change_action = QAction("Change Pet Image...", self)
        change_action.triggered.connect(self._on_select_image)
        menu.addAction(change_action)

        reload_action = QAction("Reload Default Pet", self)
        reload_action.triggered.connect(self.reload_default)
        menu.addAction(reload_action)

        menu.addSeparator()

        size_menu = QMenu("Pet Size", self)
        current_size = self._settings.pet_size()
        for s in PET_SIZE_OPTIONS:
            size_action = QAction(f"{s}px", self)
            size_action.setCheckable(True)
            size_action.setChecked(s == current_size)
            size_action.triggered.connect(lambda checked, sz=s: self.change_pet_size(sz))
            size_menu.addAction(size_action)
        menu.addMenu(size_menu)

        menu.addSeparator()

        hide_action = QAction("Hide Pet", self)
        hide_action.triggered.connect(self.hide)
        menu.addAction(hide_action)

        menu.addSeparator()

        about_action = QAction("About", self)
        about_action.triggered.connect(self._show_about)
        menu.addAction(about_action)

        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(self._quit_app)
        menu.addAction(quit_action)

        menu.exec(event.globalPos())

    def _on_select_image(self):
        ext_filter = "Images (*.png *.jpg *.jpeg *.gif *.bmp *.webp)"
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Pet Image", "", ext_filter
        )
        if file_path:
            self.change_pet_image(file_path)

    def _show_about(self):
        QMessageBox.about(
            self, "About Desktop Pet",
            "<h2>Desktop Pet</h2>"
            "<p>A cute desktop companion.</p>"
            "<p>Right-click to customize. Drag to move.<br>"
            "Supports PNG, JPG, GIF images.</p>"
        )

    def _quit_app(self):
        from PySide6.QtWidgets import QApplication
        self._settings.set_window_position(self.x(), self.y())
        QApplication.instance().quit()

    def closeEvent(self, event):
        self._settings.set_window_position(self.x(), self.y())
        event.accept()
