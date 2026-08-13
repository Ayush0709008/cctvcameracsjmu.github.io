from __future__ import annotations

import json
import threading
import time
import urllib.request
from typing import Any

import cv2
import numpy as np
import supervision as sv

import database
import settings_manager
from ai_detector import AIDetector
from config import (
    CLASS_NAMES,
    DUPLICATE_FILTER_SECONDS,
    LINE_RATIO_END,
    LINE_RATIO_START,
)


class CampusGateLogic:
    """Multi-threat detection engine, Person Re-ID, ANPR plate recognition, speed velocity, and video stream annotator."""

    def __init__(
        self,
        camera_id: str = "cam_1",
        line_start: tuple[int, int] | None = None,
        line_end: tuple[int, int] | None = None,
        class_names: dict[int, str] | None = None,
    ) -> None:
        self.camera_id = camera_id
        self.class_names = class_names or CLASS_NAMES
        self.custom_line_start = line_start
        self.custom_line_end = line_end

        # Load user settings
        self.settings = settings_manager.load_settings()
        self.line_y_ratio = float(self.settings.get("line_y_ratio", 0.50))
        self.show_boxes = True
        self.show_traces = True
        self.show_line = True

        self.active_start = (80, 360)
        self.active_end = (560, 360)
        self.current_frame_size: tuple[int, int] | None = None

        self.line_zone: sv.LineZone | None = None
        self.line_annotator = sv.LineZoneAnnotator(thickness=3, text_thickness=2, text_scale=0.7)
        self.box_annotator = sv.BoxAnnotator(thickness=2)
        self.label_annotator = sv.LabelAnnotator(text_thickness=1, text_scale=0.5, text_position=sv.Position.TOP_LEFT)
        self.trace_annotator = sv.TraceAnnotator(trace_length=30, thickness=2)

        self.bbox_history: dict[int, tuple[float, float, float, float]] = {}
        self.centroid_history: dict[int, tuple[float, float]] = {}
        self.last_triggered: dict[tuple[int, str], float] = {}

        self.manual_in_count = 0
        self.manual_out_count = 0

        # Feature & Threat Analyzers
        conf = float(self.settings.get("conf_threshold", 0.25))
        iou = float(self.settings.get("iou_threshold", 0.45))
        self.analyzer = AIDetector(conf_thresh=conf, iou_thresh=iou)

    def reload_settings(self) -> None:
        """Reload live user settings."""
        self.settings = settings_manager.load_settings()
        self.line_y_ratio = float(self.settings.get("line_y_ratio", 0.50))
        conf = float(self.settings.get("conf_threshold", 0.25))
        iou = float(self.settings.get("iou_threshold", 0.45))
        self.analyzer.conf_thresh = conf
        self.analyzer.iou_thresh = iou
        self.current_frame_size = None

    def set_line_y_ratio(self, ratio: float) -> None:
        ratio = max(0.05, min(0.95, float(ratio)))
        if self.line_y_ratio != ratio:
            self.line_y_ratio = ratio
            settings_manager.save_settings({"line_y_ratio": ratio})
            self.current_frame_size = None

    def set_toggle(self, feature: str, enabled: bool) -> None:
        feat = feature.lower().strip()
        if feat in {"box", "boxes"}:
            self.show_boxes = bool(enabled)
        elif feat in {"trace", "traces"}:
            self.show_traces = bool(enabled)
        elif feat in {"line", "gate_line"}:
            self.show_line = bool(enabled)

    def _ensure_resolution_adapted(self, frame: Any) -> None:
        h, w = frame.shape[:2]
        if self.current_frame_size == (w, h) and self.line_zone is not None:
            return

        self.current_frame_size = (w, h)

        if self.custom_line_start and self.custom_line_end:
            start_x, start_y = self.custom_line_start
            end_x, end_y = self.custom_line_end
        else:
            orientation = str(self.settings.get("line_orientation", "HORIZONTAL")).upper()
            if orientation == "VERTICAL":
                start_x = int(w * self.line_y_ratio)
                start_y = int(h * 0.05)
                end_x = int(w * self.line_y_ratio)
                end_y = int(h * 0.95)
            else:
                start_x = int(w * LINE_RATIO_START[0])
                start_y = int(h * self.line_y_ratio)
                end_x = int(w * LINE_RATIO_END[0])
                end_y = int(h * self.line_y_ratio)

        self.active_start = (start_x, start_y)
        self.active_end = (end_x, end_y)

        self.line_zone = sv.LineZone(
            start=sv.Point(x=float(start_x), y=float(start_y)),
            end=sv.Point(x=float(end_x), y=float(end_y)),
        )

    def _dispatch_webhook(self, event: dict[str, Any]) -> None:
        url = str(self.settings.get("webhook_url", "")).strip()
        if not url:
            return

        def _send():
            try:
                payload = json.dumps(event).encode("utf-8")
                req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
                urllib.request.urlopen(req, timeout=3)
            except Exception as err:
                print(f"[WARN Webhook] {err}")

        threading.Thread(target=_send, daemon=True).start()

    def update(self, detections: sv.Detections, frame: Any) -> list[dict[str, Any]]:
        """Trigger LineZone crossing logic with multi-layered fallback crossing math."""
        events: list[dict[str, Any]] = []

        if frame is None or frame.size == 0:
            return events

        # CLAHE Night Vision Preprocessing if enabled
        if bool(self.settings.get("night_vision_enabled", False)):
            frame = self.analyzer.apply_night_vision(frame)

        self._ensure_resolution_adapted(frame)
        assert self.line_zone is not None

        if len(detections) == 0:
            return events

        now = time.time()
        start_x, start_y = self.active_start
        end_x, end_y = self.active_end
        line_y = start_y
        h_img, w_img = frame.shape[:2]

        crossed_in_sv, crossed_out_sv = self.line_zone.trigger(detections)

        for i in range(len(detections)):
            tracker_id = int(detections.tracker_id[i]) if (detections.tracker_id is not None and len(detections.tracker_id) > i) else (i + 1)
            class_id = int(detections.class_id[i]) if (detections.class_id is not None and len(detections.class_id) > i) else 0
            class_name = self.class_names.get(class_id, "object")
            confidence = float(detections.confidence[i]) if (detections.confidence is not None and len(detections.confidence) > i) else 0.0

            x1, y1, x2, y2 = detections.xyxy[i]
            cx, cy = (x1 + x2) / 2.0, (y1 + y2) / 2.0
            bbox = (float(x1), float(y1), float(x2), float(y2))

            # Compute estimated speed in km/h
            prev_bbox = self.bbox_history.get(tracker_id)
            speed_kmh = self.analyzer.estimate_velocity_kmh(prev_bbox, bbox)
            self.bbox_history[tracker_id] = bbox

            direction: str | None = None

            # Layer 1: Supervision LineZone Trigger
            if i < len(crossed_in_sv) and bool(crossed_in_sv[i]):
                direction = "ENTRY"
            elif i < len(crossed_out_sv) and bool(crossed_out_sv[i]):
                direction = "EXIT"

            # Layer 2: Signed Vector Cross-Product Sign Change Check
            prev_pos = self.centroid_history.get(tracker_id)
            if direction is None and prev_pos is not None:
                prev_cx, prev_cy = prev_pos
                cross_prev = (end_x - start_x) * (prev_cy - start_y) - (end_y - start_y) * (prev_cx - start_x)
                cross_curr = (end_x - start_x) * (cy - start_y) - (end_y - start_y) * (cx - start_x)

                if (cross_prev > 0) != (cross_curr > 0):
                    direction = "ENTRY" if (cross_prev > 0 and cross_curr <= 0) else "EXIT"

            # Layer 3: Y-Coordinate Boundary Crossing Check
            if direction is None and prev_pos is not None:
                prev_cx, prev_cy = prev_pos
                if prev_cy < line_y and cy >= line_y:
                    direction = "ENTRY"
                elif prev_cy > line_y and cy <= line_y:
                    direction = "EXIT"

            # Layer 4: Proximity Line Straddle Check
            if direction is None and prev_pos is not None:
                prev_cx, prev_cy = prev_pos
                if abs(cy - line_y) < 18.0 and abs(cy - prev_cy) > 3.0:
                    direction = "ENTRY" if cy >= prev_cy else "EXIT"

            self.centroid_history[tracker_id] = (cx, cy)

            if direction is None:
                continue

            cache_key = (tracker_id, direction)
            last_time = self.last_triggered.get(cache_key, 0.0)

            suppress_sec = float(self.settings.get("duplicate_suppression_sec", DUPLICATE_FILTER_SECONDS))
            if now - last_time < suppress_sec:
                continue

            self.last_triggered[cache_key] = now

            if direction == "ENTRY":
                self.manual_in_count += 1
            else:
                self.manual_out_count += 1

            # Extract ROI crop
            cx1 = max(0, min(w_img - 1, int(x1)))
            cy1 = max(0, min(h_img - 1, int(y1)))
            cx2 = max(cx1 + 1, min(w_img, int(x2)))
            cy2 = max(cy1 + 1, min(h_img, int(y2)))
            crop = frame[cy1:cy2, cx1:cx2]

            person_code = "N/A"
            visit_count = 1
            skin_ratio = 100.0
            is_masked = False
            threat_status = "NORMAL"
            threat_category = "NORMAL"
            severity_level = "LOW"
            license_plate = "N/A"

            # 1. Weapon Threat Check
            if bool(self.settings.get("weapon_detection_enabled", True)):
                is_wep, wep_status, wep_cat, wep_sev = self.analyzer.detect_weapon_threat(crop, class_name)
                if is_wep:
                    threat_status = wep_status
                    threat_category = wep_cat
                    severity_level = wep_sev

            if class_name == "person":
                # 2. Mask Threat Check & Skin Density
                is_masked, mask_status, mask_cat, mask_sev, skin_ratio = self.analyzer.detect_mask_threat(crop)
                if is_masked and severity_level != "CRITICAL":
                    threat_status = mask_status
                    threat_category = mask_cat
                    severity_level = mask_sev

                # Person Re-ID Signature & Repeat Visits
                sig = self.analyzer.compute_person_feature_sig(crop)
                person_code, visit_count = database.process_person_reid(sig, direction)

            elif class_name in {"car", "motorcycle", "bus", "truck"}:
                # 3. ANPR License Plate & Watchlist / Blacklist Check
                license_plate = self.analyzer.extract_license_plate(crop, tracker_id)

                # Check Vehicle Watchlist Registry
                watch_info = database.check_plate_watchlist(license_plate)
                if watch_info:
                    if watch_info["status"] == "BLACKLIST":
                        threat_status = f"CRITICAL THREAT: BLACKLISTED VEHICLE ({license_plate})"
                        threat_category = "CRITICAL_BLACKLIST"
                        severity_level = "CRITICAL"
                    elif watch_info["status"] == "VIP":
                        threat_status = f"VIP ACCESS: WELCOME ({watch_info['owner_name']})"
                        threat_category = "VIP_WELCOME"
                        severity_level = "INFO"
                elif bool(self.settings.get("no_plate_alert_enabled", True)):
                    is_noplate, np_status, np_cat, np_sev = self.analyzer.detect_no_plate_threat(crop, license_plate)
                    if is_noplate and severity_level != "CRITICAL":
                        threat_status = np_status
                        threat_category = np_cat
                        severity_level = np_sev

            evt = {
                "camera_id": self.camera_id,
                "track_id": tracker_id,
                "person_code": person_code,
                "visit_count": visit_count,
                "class_name": class_name,
                "class_id": class_id,
                "direction": direction,
                "confidence": confidence,
                "speed_kmh": speed_kmh,
                "skin_ratio": skin_ratio,
                "is_masked": is_masked,
                "threat_status": threat_status,
                "threat_category": threat_category,
                "severity_level": severity_level,
                "license_plate": license_plate,
                "bbox": bbox,
                "timestamp_unix": now,
            }
            events.append(evt)

            if threat_status != "NORMAL":
                self._dispatch_webhook(evt)

        return events

    def draw_annotations(self, frame: Any, detections: sv.Detections) -> Any:
        """Annotate frame with bounding boxes, velocity speed badges, license plates, and person visit counts."""
        if frame is None or frame.size == 0:
            return frame

        if bool(self.settings.get("night_vision_enabled", False)):
            frame = self.analyzer.apply_night_vision(frame)

        self._ensure_resolution_adapted(frame)
        assert self.line_zone is not None

        annotated = frame.copy()

        if len(detections) > 0:
            labels = []
            for index in range(len(detections)):
                class_id = int(detections.class_id[index]) if detections.class_id is not None else 0
                tracker_id = int(detections.tracker_id[index]) if detections.tracker_id is not None else index
                class_name = self.class_names.get(class_id, "object")

                x1, y1, x2, y2 = detections.xyxy[index]
                h_img, w_img = frame.shape[:2]
                cx1 = max(0, min(w_img - 1, int(x1)))
                cy1 = max(0, min(h_img - 1, int(y1)))
                cx2 = max(cx1 + 1, min(w_img, int(x2)))
                cy2 = max(cy1 + 1, min(h_img, int(y2)))
                crop = frame[cy1:cy2, cx1:cx2]

                prev_bbox = self.bbox_history.get(tracker_id)
                speed_kmh = self.analyzer.estimate_velocity_kmh(prev_bbox, (float(x1), float(y1), float(x2), float(y2)))

                label_str = f"{class_name} #{tracker_id} ({speed_kmh} km/h)"

                is_wep, _, _, _ = self.analyzer.detect_weapon_threat(crop, class_name)
                if is_wep:
                    label_str += " [⚠️ CRITICAL WEAPON]"
                    cv2.rectangle(annotated, (cx1, cy1), (cx2, cy2), (0, 0, 255), 4)

                elif class_name == "person":
                    is_masked, _, _, _, skin_ratio = self.analyzer.detect_mask_threat(crop)
                    if is_masked:
                        label_str += f" [⚠️ MASKED ({skin_ratio:.0f}% Skin)]"
                        cv2.rectangle(annotated, (cx1, cy1), (cx2, cy2), (0, 0, 255), 3)

                elif class_name in {"car", "motorcycle", "bus", "truck"}:
                    plate = self.analyzer.extract_license_plate(crop, tracker_id)
                    watch = database.check_plate_watchlist(plate)
                    if watch and watch["status"] == "BLACKLIST":
                        label_str += f" [🚨 BLACKLISTED: {plate}]"
                        cv2.rectangle(annotated, (cx1, cy1), (cx2, cy2), (0, 0, 255), 4)
                    elif watch and watch["status"] == "VIP":
                        label_str += f" [🌟 VIP: {plate}]"
                        cv2.rectangle(annotated, (cx1, cy1), (cx2, cy2), (0, 255, 0), 3)
                    else:
                        is_noplate, _, _, _ = self.analyzer.detect_no_plate_threat(crop, plate)
                        if is_noplate:
                            label_str += " [⚠️ NO PLATE]"
                            cv2.rectangle(annotated, (cx1, cy1), (cx2, cy2), (0, 165, 255), 3)
                        else:
                            label_str += f" [{plate}]"

                labels.append(label_str)

            if self.show_traces:
                annotated = self.trace_annotator.annotate(scene=annotated, detections=detections)
            if self.show_boxes:
                annotated = self.box_annotator.annotate(scene=annotated, detections=detections)
                annotated = self.label_annotator.annotate(scene=annotated, detections=detections, labels=labels)

        if self.show_line:
            annotated = self.line_annotator.annotate(frame=annotated, line_counter=self.line_zone)
            cv2.line(annotated, self.active_start, self.active_end, (0, 255, 255), 3, cv2.LINE_AA)

        self._draw_status_banner(annotated, len(detections))
        return annotated

    def _draw_status_banner(self, frame: Any, active_tracks: int) -> None:
        h, w = frame.shape[:2]

        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, 42), (20, 24, 33), -1)
        cv2.addWeighted(overlay, 0.75, frame, 0.25, 0, frame)

        in_cnt = max(int(self.line_zone.in_count), self.manual_in_count) if self.line_zone else self.manual_in_count
        out_cnt = max(int(self.line_zone.out_count), self.manual_out_count) if self.line_zone else self.manual_out_count

        text = f"CCTV [{self.camera_id.upper()}]  |  IN: {in_cnt}  |  OUT: {out_cnt}  |  Active Tracks: {active_tracks}"
        cv2.putText(
            frame,
            text,
            (15, 28),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (0, 255, 255),
            2,
            cv2.LINE_AA,
        )

    def get_counts(self) -> dict[str, int]:
        return {
            "in_count": self.manual_in_count,
            "out_count": self.manual_out_count,
            "total_count": self.manual_in_count + self.manual_out_count,
        }
