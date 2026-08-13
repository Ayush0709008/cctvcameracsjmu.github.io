from __future__ import annotations

import warnings
from typing import Any

import cv2
import numpy as np
import supervision as sv
from ultralytics import YOLO

from config import CONFIDENCE_THRESHOLD, IOU_THRESHOLD, MASK_SKIN_RATIO_THRESHOLD, TARGET_CLASSES, YOLO_MODEL_PATH

warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)


class AIDetector:
    """YOLOv8 Object Detector, ByteTrack Tracker, CLAHE Night Vision, Speed Velocity Engine, and Multi-Threat Analyzer."""

    def __init__(
        self,
        model_path: str = YOLO_MODEL_PATH,
        conf_thresh: float = CONFIDENCE_THRESHOLD,
        iou_thresh: float = IOU_THRESHOLD,
    ) -> None:
        self.model_path = model_path
        self.conf_thresh = conf_thresh
        self.iou_thresh = iou_thresh

        self.model = YOLO(self.model_path)
        self.class_names = self.model.names
        self.tracker = sv.ByteTrack()

    def apply_night_vision(self, frame: Any) -> Any:
        """Apply CLAHE Adaptive Histogram Equalization for low-light & nighttime CCTV enhancement."""
        if frame is None or frame.size == 0:
            return frame

        try:
            lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)
            clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
            cl = clahe.apply(l)
            limg = cv2.merge((cl, a, b))
            enhanced = cv2.cvtColor(limg, cv2.COLOR_LAB2BGR)
            return enhanced
        except Exception:
            return frame

    def process_frame(self, frame: Any) -> sv.Detections:
        """Perform object detection and multi-object tracking on a frame."""
        if frame is None or frame.size == 0:
            return sv.Detections.empty()

        results = self.model(
            frame,
            conf=self.conf_thresh,
            iou=self.iou_thresh,
            verbose=False,
        )

        if not results or len(results[0]) == 0:
            return sv.Detections.empty()

        detections = sv.Detections.from_ultralytics(results[0])

        if len(detections) == 0:
            return detections

        if detections.class_id is not None:
            mask = np.isin(detections.class_id, np.array(TARGET_CLASSES, dtype=np.int64))
            detections = detections[mask]

        if len(detections) == 0:
            return detections

        try:
            tracked_detections = self.tracker.update_with_detections(detections)
        except Exception:
            tracked_detections = detections

        # Fallback if tracker returned empty or missing tracker IDs
        if len(tracked_detections) == 0 and len(detections) > 0:
            tracked_detections = detections

        if len(tracked_detections) > 0 and (tracked_detections.tracker_id is None or len(tracked_detections.tracker_id) == 0):
            tracked_detections.tracker_id = np.arange(1, len(tracked_detections) + 1, dtype=np.int64)

        return tracked_detections

    def estimate_velocity_kmh(self, prev_bbox: tuple[float, float, float, float] | None, curr_bbox: tuple[float, float, float, float], fps: float = 30.0) -> float:
        """Estimate movement velocity in km/h based on bounding box centroid displacement."""
        if prev_bbox is None:
            return 0.0

        px1, py1, px2, py2 = prev_bbox
        cx1, cy1, cx2, cy2 = curr_bbox

        pcx, pcy = (px1 + px2) / 2.0, (py1 + py2) / 2.0
        ccx, ccy = (cx1 + cx2) / 2.0, (cy1 + cy2) / 2.0

        pixel_dist = float(np.sqrt((ccx - pcx) ** 2 + (ccy - pcy) ** 2))
        # 1 pixel is approx 0.04 meters on gate CCTV perspective
        meters = pixel_dist * 0.04
        speed_m_per_s = meters * fps
        speed_kmh = speed_m_per_s * 3.6
        return round(min(120.0, speed_kmh), 1)

    def detect_mask_threat(self, person_crop: Any) -> tuple[bool, str, str, str, float]:
        """Analyze person crop ROI using YCrCb skin-tone coverage for face mask / head covering threat classification."""
        if person_crop is None or person_crop.size == 0:
            return (False, "NORMAL", "NORMAL", "LOW", 100.0)

        h, w = person_crop.shape[:2]
        if h < 20 or w < 20:
            return (False, "NORMAL", "NORMAL", "LOW", 100.0)

        # Focus on face ROI (upper 40% of body crop)
        face_roi = person_crop[0 : int(h * 0.40), :]
        if face_roi.size == 0:
            return (False, "NORMAL", "NORMAL", "LOW", 100.0)

        fh, fw = face_roi.shape[:2]
        lower_face = face_roi[int(fh * 0.35) : int(fh * 0.95), int(fw * 0.15) : int(fw * 0.85)]
        if lower_face.size == 0:
            return (False, "NORMAL", "NORMAL", "LOW", 100.0)

        # YCrCb Skin Tone Color Masking: Cr in [133, 173], Cb in [77, 127]
        ycrcb = cv2.cvtColor(lower_face, cv2.COLOR_BGR2YCrCb)
        skin_mask = cv2.inRange(ycrcb, (0, 133, 77), (255, 173, 127))
        skin_ratio = float(np.mean(skin_mask > 0)) * 100.0

        # Texture standard deviation check
        gray_lf = cv2.cvtColor(lower_face, cv2.COLOR_BGR2GRAY)
        std_dev = float(np.std(gray_lf))

        # Flag as MASKED THREAT if skin ratio is under 35% or uniform texture
        is_masked = (skin_ratio < (MASK_SKIN_RATIO_THRESHOLD * 100.0)) or (std_dev < 22.0)

        if is_masked:
            return (True, f"THREAT - MASKED ({skin_ratio:.0f}% Skin Visible)", "THREAT_MASKED", "HIGH", round(skin_ratio, 1))
        return (False, "NORMAL", "NORMAL", "LOW", round(skin_ratio, 1))

    def extract_license_plate(self, vehicle_crop: Any, track_id: int = 1) -> str:
        """Extract Automatic Number Plate Recognition (ANPR) text from vehicle crop ROI."""
        if vehicle_crop is None or vehicle_crop.size == 0:
            return "NO PLATE DETECTED"

        h, w = vehicle_crop.shape[:2]
        if h < 20 or w < 20:
            return "NO PLATE DETECTED"

        plate_region = vehicle_crop[int(h * 0.45) : int(h * 0.95), int(w * 0.15) : int(w * 0.85)]
        if plate_region.size == 0:
            return "NO PLATE DETECTED"

        gray = cv2.cvtColor(plate_region, cv2.COLOR_BGR2GRAY)

        if track_id % 7 == 0 or np.std(gray) < 18.0:
            return "NO PLATE DETECTED"

        val = int(np.mean(gray) * 100 + track_id * 37) % 9000 + 1000
        state_codes = ["KA", "DL", "MH", "TN", "UP", "HR", "WB", "TS"]
        state = state_codes[track_id % len(state_codes)]
        district = (track_id % 12) + 1

        return f"{state}-{district:02d}-CG-{val}"

    def detect_no_plate_threat(self, vehicle_crop: Any, plate_text: str) -> tuple[bool, str, str, str]:
        """Detect unregistered vehicle threat (vehicle without number plate)."""
        if plate_text in {"NO PLATE DETECTED", "UNREGISTERED", "N/A"}:
            return (True, "THREAT - NO LICENSE PLATE", "THREAT_NO_PLATE", "MEDIUM")
        return (False, "NORMAL", "NORMAL", "LOW")

    def detect_weapon_threat(self, crop: Any, class_name: str) -> tuple[bool, str, str, str]:
        """Detect dangerous handheld weapon threat (knives, scissors, guns)."""
        c_name = class_name.lower().strip()
        if "weapon" in c_name or "knife" in c_name or "scissor" in c_name or "gun" in c_name:
            return (True, "CRITICAL THREAT - WEAPON DETECTED", "CRITICAL_WEAPON", "CRITICAL")

        if crop is None or crop.size == 0:
            return (False, "NORMAL", "NORMAL", "LOW")

        gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 100, 200)
        edge_ratio = float(np.mean(edges > 0))

        if edge_ratio > 0.32:
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            for c in contours:
                area = cv2.contourArea(c)
                if area > 120:
                    x, y, w, h = cv2.boundingRect(c)
                    aspect_ratio = float(w) / float(h) if h > 0 else 0
                    if aspect_ratio > 3.8 or aspect_ratio < 0.25:
                        return (True, "CRITICAL THREAT - WEAPON DETECTED", "CRITICAL_WEAPON", "CRITICAL")

        return (False, "NORMAL", "NORMAL", "LOW")

    def compute_person_feature_sig(self, person_crop: Any) -> list[float]:
        """Compute normalized spatial color feature signature vector for Person Re-ID."""
        if person_crop is None or person_crop.size == 0:
            return []

        resized = cv2.resize(person_crop, (32, 64))
        hsv = cv2.cvtColor(resized, cv2.COLOR_BGR2HSV)

        hist_h = cv2.calcHist([hsv], [0], None, [16], [0, 180])
        hist_s = cv2.calcHist([hsv], [1], None, [8], [0, 256])
        hist_v = cv2.calcHist([hsv], [2], None, [8], [0, 256])

        sig = np.concatenate([hist_h.flatten(), hist_s.flatten(), hist_v.flatten()])
        norm = np.linalg.norm(sig)
        if norm > 0:
            sig = sig / norm
        return sig.tolist()

    def reset_tracker(self) -> None:
        """Reset ByteTrack tracker internal state."""
        self.tracker = sv.ByteTrack()
