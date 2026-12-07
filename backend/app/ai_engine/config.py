
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

MODEL_NAME = "yolo11n.pt"

MODEL_PATH = BASE_DIR / MODEL_NAME

DEVICE = "cpu"

DEFAULT_CONFIDENCE = 0.25

DEFAULT_IOU = 0.45

SUPPORTED_IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp"
}

SUPPORTED_VIDEO_EXTENSIONS = {
    ".mp4",
    ".avi",
    ".mov",
    ".mkv"
}

MAX_IMAGE_SIZE_MB = 15

MAX_VIDEO_SIZE_MB = 100

OUTPUT_DIR = BASE_DIR / "outputs"

UPLOAD_DIR = BASE_DIR / "uploads"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
