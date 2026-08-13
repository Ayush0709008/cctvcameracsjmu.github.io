from __future__ import annotations

import os
from pathlib import Path

# Base directory of the project
BASE_DIR = Path(__file__).resolve().parent

# Multi-CCTV Camera Definitions
CAMERAS = {
    "cam_1": {
        "id": "cam_1",
        "name": "Gate 01 - Main Entrance",
        "source": os.getenv("CCTV_SOURCE_CAM1", "0"),
        "line_ratio_start": (0.05, 0.50),
        "line_ratio_end": (0.95, 0.50),
    },
    "cam_2": {
        "id": "cam_2",
        "name": "Gate 02 - North Entrance",
        "source": os.getenv("CCTV_SOURCE_CAM2", "data/test.mp4"),
        "line_ratio_start": (0.05, 0.50),
        "line_ratio_end": (0.95, 0.50),
    },
    "cam_3": {
        "id": "cam_3",
        "name": "Gate 03 - Service Entrance",
        "source": os.getenv("CCTV_SOURCE_CAM3", "demo"),
        "line_ratio_start": (0.05, 0.50),
        "line_ratio_end": (0.95, 0.50),
    },
}

# Default Active Camera
DEFAULT_CAMERA = "cam_1"

# Video / Camera Stream Settings
VIDEO_SOURCE = os.getenv("CCTV_VIDEO_SOURCE", "0")
if isinstance(VIDEO_SOURCE, str) and VIDEO_SOURCE.strip().isdigit():
    VIDEO_SOURCE = int(VIDEO_SOURCE.strip())

# YOLO Detection Settings
YOLO_MODEL_PATH = os.getenv("YOLO_MODEL_PATH", str(BASE_DIR / "yolov8n.pt"))
CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.25"))
IOU_THRESHOLD = float(os.getenv("IOU_THRESHOLD", "0.45"))

# Target COCO class IDs: 0 = person, 2 = car, 3 = motorcycle, 5 = bus, 7 = truck, 43 = knife, 76 = scissors
TARGET_CLASSES = [0, 2, 3, 5, 7, 43, 76]
CLASS_NAMES = {
    0: "person",
    2: "car",
    3: "motorcycle",
    5: "bus",
    7: "truck",
    43: "weapon (knife)",
    76: "weapon (scissors)",
}

# Virtual Gate Line Relative Screen Ratio (x_ratio, y_ratio)
LINE_RATIO_START = (0.05, 0.50)
LINE_RATIO_END = (0.95, 0.50)
LINE_START = (80, 360)
LINE_END = (560, 360)

# Threat Categories & Severity Levels
THREAT_CATEGORIES = {
    "NORMAL": "Normal Access",
    "THREAT_MASKED": "Threat: Masked Person",
    "THREAT_NO_PLATE": "Threat: Vehicle Without Number Plate",
    "CRITICAL_WEAPON": "Critical Threat: Weapon / Gun Detected",
}

# Re-ID & Threat Parameters
REID_SIMILARITY_THRESHOLD = 0.78  # Cosine similarity threshold for Person Re-ID
MASK_SKIN_RATIO_THRESHOLD = 0.35  # Skin coverage threshold for Mask Threat classification

# Duplicate Event Filter (seconds to suppress duplicate events for the same object track ID)
DUPLICATE_FILTER_SECONDS = 3

# Storage & Database Settings
DATABASE_PATH = BASE_DIR / "cctv_logs.db"
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

SNAPSHOT_DIR = BASE_DIR / "data" / "snapshots"
EXPORT_DIR = BASE_DIR / "data" / "exports"

# Ensure required directories exist
SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
EXPORT_DIR.mkdir(parents=True, exist_ok=True)
