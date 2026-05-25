import sys
import os

from PySide6.QtWidgets import QApplication

from pet_app.resources import APP_DIR, DEFAULT_PET_PATH
from pet_app.settings_manager import SettingsManager
from pet_app.default_pet import generate_default_pet
from pet_app.main_window import MainWindow
from pet_app.tray_manager import TrayManager


def main():
    os.makedirs(APP_DIR, exist_ok=True)

    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    if not os.path.exists(DEFAULT_PET_PATH):
        generate_default_pet(128, DEFAULT_PET_PATH)

    settings = SettingsManager()
    window = MainWindow(settings)

    tray = TrayManager(window, settings)

    # Check if saved image still exists
    saved_path = settings.image_path()
    if saved_path and not os.path.exists(saved_path):
        tray.notify_image_missing()

    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
