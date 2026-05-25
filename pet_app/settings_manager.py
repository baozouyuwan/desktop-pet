import json
import os

from .resources import APP_DIR, SETTINGS_PATH, DEFAULT_PET_PATH, DEFAULT_PET_SIZE


class SettingsManager:
    def __init__(self):
        os.makedirs(APP_DIR, exist_ok=True)
        self._settings = self._load()

    def _defaults(self):
        return {
            "pet_image_path": "",
            "window_x": None,
            "window_y": None,
            "pet_size": DEFAULT_PET_SIZE,
        }

    def _load(self):
        if not os.path.exists(SETTINGS_PATH):
            return self._defaults()
        try:
            with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (json.JSONDecodeError, OSError):
            return self._defaults()
        defaults = self._defaults()
        for key in defaults:
            if key in data:
                defaults[key] = data[key]
        return defaults

    def _save(self):
        try:
            with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
                json.dump(self._settings, f, indent=2)
        except OSError:
            pass

    def get(self, key, default=None):
        return self._settings.get(key, default)

    def set(self, key, value):
        self._settings[key] = value
        self._save()

    def image_path(self):
        path = self._settings.get("pet_image_path", "")
        if path and os.path.exists(path):
            return path
        if os.path.exists(DEFAULT_PET_PATH):
            return DEFAULT_PET_PATH
        return ""

    def set_image_path(self, path):
        self.set("pet_image_path", path)

    def window_position(self):
        x = self._settings.get("window_x")
        y = self._settings.get("window_y")
        if x is not None and y is not None:
            return (x, y)
        return None

    def set_window_position(self, x, y):
        self._settings["window_x"] = x
        self._settings["window_y"] = y
        self._save()

    def pet_size(self):
        return self._settings.get("pet_size", DEFAULT_PET_SIZE)

    def set_pet_size(self, size):
        self.set("pet_size", size)
