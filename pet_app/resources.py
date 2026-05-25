import os

APP_NAME = "Desktop Pet"
APP_DIR = os.path.join(os.getenv("APPDATA") or os.path.expanduser("~"), APP_NAME)
SETTINGS_PATH = os.path.join(APP_DIR, "settings.json")
DEFAULT_PET_PATH = os.path.join(APP_DIR, "default_pet.png")

SUPPORTED_EXTENSIONS = (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp")
ANIMATED_EXTENSIONS = (".gif",)

DEFAULT_PET_SIZE = 128
PET_SIZE_OPTIONS = [64, 128, 192, 256]
