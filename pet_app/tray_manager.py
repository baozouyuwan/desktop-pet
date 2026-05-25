from PySide6.QtGui import QIcon, QAction, QPixmap
from PySide6.QtWidgets import QSystemTrayIcon, QMenu, QFileDialog, QMessageBox

from .resources import DEFAULT_PET_PATH, PET_SIZE_OPTIONS, SUPPORTED_EXTENSIONS


class TrayManager:
    def __init__(self, main_window, settings):
        self._window = main_window
        self._settings = settings

        if not QSystemTrayIcon.isSystemTrayAvailable():
            return

        self._tray = QSystemTrayIcon(self._window)
        self._tray.setToolTip("Desktop Pet")
        self._update_icon()
        self._build_menu()
        self._tray.activated.connect(self._on_activated)
        self._tray.show()

    def _update_icon(self):
        icon_path = self._window.current_pet_path()
        if icon_path:
            pixmap = QPixmap(icon_path)
        else:
            pixmap = QPixmap(DEFAULT_PET_PATH)
        if not pixmap.isNull():
            scaled = pixmap.scaled(32, 32)
            self._tray.setIcon(QIcon(scaled))

    def _build_menu(self):
        menu = QMenu()

        show_action = QAction("Show / Hide Pet", menu)
        show_action.triggered.connect(self._toggle_visibility)
        menu.addAction(show_action)

        menu.addSeparator()

        change_action = QAction("Change Pet Image...", menu)
        change_action.triggered.connect(self._on_select_image)
        menu.addAction(change_action)

        menu.addSeparator()

        size_menu = QMenu("Pet Size", menu)
        current_size = self._settings.pet_size()
        for s in PET_SIZE_OPTIONS:
            size_action = QAction(f"{s}px", size_menu)
            size_action.setCheckable(True)
            size_action.setChecked(s == current_size)
            size_action.triggered.connect(lambda checked, sz=s: self._on_change_size(sz))
            size_menu.addAction(size_action)
        menu.addMenu(size_menu)

        reset_action = QAction("Reset Position", menu)
        reset_action.triggered.connect(self._on_reset_position)
        menu.addAction(reset_action)

        menu.addSeparator()

        about_action = QAction("About", menu)
        about_action.triggered.connect(self._show_about)
        menu.addAction(about_action)

        menu.addSeparator()

        quit_action = QAction("Quit", menu)
        quit_action.triggered.connect(self._on_quit)
        menu.addAction(quit_action)

        self._tray.setContextMenu(menu)
        self._menu = menu

    def _toggle_visibility(self):
        self._window.setVisible(not self._window.isVisible())

    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.DoubleClick:
            self._toggle_visibility()

    def _on_select_image(self):
        ext_filter = "Images (*.png *.jpg *.jpeg *.gif *.bmp *.webp)"
        file_path, _ = QFileDialog.getOpenFileName(
            None, "Select Pet Image", "", ext_filter
        )
        if file_path:
            self._window.change_pet_image(file_path)
            self._update_icon()

    def _on_change_size(self, size):
        self._window.change_pet_size(size)
        self._rebuild_menu()

    def _on_reset_position(self):
        screen = self._window.screen().availableGeometry()
        x = (screen.width() - self._window.width()) // 2
        y = (screen.height() - self._window.height()) // 2
        self._window.move(x, y)
        self._settings.set_window_position(x, y)

    def _show_about(self):
        QMessageBox.about(
            None, "About Desktop Pet",
            "<h2>Desktop Pet</h2>"
            "<p>A cute desktop companion.</p>"
            "<p>Right-click to customize. Drag to move.<br>"
            "Supports PNG, JPG, GIF images.</p>"
        )

    def _rebuild_menu(self):
        self._build_menu()

    def _on_quit(self):
        self._settings.set_window_position(self._window.x(), self._window.y())
        from PySide6.QtWidgets import QApplication
        QApplication.instance().quit()

    def notify_image_missing(self):
        if hasattr(self, "_tray"):
            self._tray.showMessage(
                "Desktop Pet",
                "Your custom pet image was not found. Using default pet.",
                QSystemTrayIcon.Warning,
                5000,
            )
