from __future__ import annotations

import json
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
SETTINGS_FILE = BASE_DIR / "settings.json"

DEFAULT_SETTINGS: dict[str, Any] = {
    "conf_threshold": 0.25,
    "iou_threshold": 0.45,
    "line_y_ratio": 0.50,
    "line_orientation": "HORIZONTAL",
    "audio_alarm_enabled": True,
    "mask_sensitivity": "STRICT",
    "weapon_detection_enabled": True,
    "no_plate_alert_enabled": True,
    "night_vision_enabled": False,
    "reid_threshold": 0.78,
    "duplicate_suppression_sec": 3,
    "webhook_url": "",
    "snapshot_retention_days": 30,
    "alert_persistence_frames": 15,
    "target_classes": ["person", "car", "motorcycle", "bus", "truck", "weapon (knife)", "weapon (scissors)"],
    "cameras": [
        {"id": "cam_1", "name": "Gate 01 - Main Entrance", "source": "0", "line_ratio": 0.50},
        {"id": "cam_2", "name": "Gate 02 - North Entrance", "source": "data/test.mp4", "line_ratio": 0.50},
        {"id": "cam_3", "name": "Gate 03 - Service Entrance", "source": "demo", "line_ratio": 0.50},
    ],
}


def load_settings() -> dict[str, Any]:
    """Load settings from settings.json or return defaults."""
    if not SETTINGS_FILE.exists():
        _write_to_file(DEFAULT_SETTINGS)
        return DEFAULT_SETTINGS.copy()

    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            merged = DEFAULT_SETTINGS.copy()
            merged.update(data)
            return merged
    except Exception as err:
        print(f"[WARN] Error reading settings.json: {err}. Using defaults.")
        return DEFAULT_SETTINGS.copy()


def save_settings(new_settings: dict[str, Any]) -> dict[str, Any]:
    """Save settings dictionary to settings.json."""
    current = DEFAULT_SETTINGS.copy()
    if SETTINGS_FILE.exists():
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                current.update(data)
        except Exception:
            pass

    current.update(new_settings)
    _write_to_file(current)
    return current


def add_camera_config(cam_id: str, name: str, source: str, line_ratio: float = 0.50) -> dict[str, Any]:
    """Add a new camera channel configuration."""
    s = load_settings()
    cams = s.get("cameras", [])

    # Check if exists
    for c in cams:
        if c["id"] == cam_id:
            c["name"] = name
            c["source"] = source
            c["line_ratio"] = line_ratio
            save_settings({"cameras": cams})
            return s

    cams.append({"id": cam_id, "name": name, "source": source, "line_ratio": line_ratio})
    return save_settings({"cameras": cams})


def remove_camera_config(cam_id: str) -> dict[str, Any]:
    """Remove a camera channel configuration."""
    s = load_settings()
    cams = [c for c in s.get("cameras", []) if c["id"] != cam_id]
    return save_settings({"cameras": cams})


def _write_to_file(data: dict[str, Any]) -> None:
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except Exception as err:
        print(f"[ERROR] Error writing settings.json: {err}")
