import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))

DATABASE_PATH = os.path.join(BASE_DIR, "app.db")

DEFAULT_LANGUAGE = "fr"
SUPPORTED_LANGUAGES = ["fr", "en"]

APP_NAME = "Facturier Pro"
VERSION = "1.0.0"
