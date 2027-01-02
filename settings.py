from pathlib import Path

PROJECT_NAME_LIST = ["100", "300", "1000"]
IMAGE_ROOT = Path(__file__).resolve().parent / "dummy_data"
THUMB_SIZE = 160
SMALL_IMAGE_SIZE = 256
DB_PATH = Path(__file__).resolve().parent / "kuralens.db"
SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"