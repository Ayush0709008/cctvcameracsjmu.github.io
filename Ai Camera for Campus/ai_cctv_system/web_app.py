from __future__ import annotations

import os
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np
import psutil
import supervision as sv
from flask import Flask, Response, jsonify, render_template, request, send_file, send_from_directory

import database
import settings_manager
from ai_detector import AIDetector
from config import DEFAULT_CAMERA, SNAPSHOT_DIR
from logic_engine import CampusGateLogic

app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["TEMPLATES_AUTO_RELOAD"] = True


class SingleCameraPipeline:
    """Independent Camera Pipeline Instance for a single CCTV channel."""

    def __init__(self, camera_id: str, name: str, source: str) -> None:
        self.camera_id = camera_id
        self.name = name
        self.source = source
        self.running = False
        self.status = "Ready"
        self.latest_frame = self._placeholder_frame(f"Waiting for {self.name}...")
        self.cap = None
        self.thread = None
        self.detector = AIDetector()
        self.gate_logic = CampusGateLogic(camera_id=camera_id)
        self.demo_frame_count = 0

    def _placeholder_frame(self, text: str):
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        for y in range(480):
            val = int(12 + (y / 480.0) * 16)
            frame[y, :] = (val, val + 4, val + 10)

        for i in range(0, 640, 40):
            cv2.line(frame, (i, 0), (i, 480), (25, 30, 45), 1)
        for i in range(0, 480, 40):
            cv2.line(frame, (0, i), (640, i), (25, 30, 45), 1)

        cv2.putText(frame, text, (60, 240), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 242, 254), 2, cv2.LINE_AA)
        return frame

    def _generate_demo_frame(self, frame_num: int):
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        for i in range(0, 640, 40):
            cv2.line(frame, (i, 0), (i, 480), (25, 30, 45), 1)
        for i in range(0, 480, 40):
            cv2.line(frame, (0, i), (640, i), (25, 30, 45), 1)

        cycle = (frame_num // 120) % 2
        progress = (frame_num % 120) / 120.0

        if cycle == 0:
            y1 = int(80 + progress * 280)
            y2 = int(360 - progress * 280)
        else:
            y1 = int(360 - progress * 280)
            y2 = int(80 + progress * 280)

        cv2.rectangle(frame, (180, y1), (240, y1 + 90), (0, 255, 0), -1)
        cv2.putText(frame, "Person #1", (180, max(20, y1 - 8)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 0), 1)

        cv2.rectangle(frame, (400, y2), (500, y2 + 80), (255, 150, 0), -1)
        cv2.putText(frame, "Car #2", (400, max(20, y2 - 8)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 150, 0), 1)

        cv2.putText(frame, f"[{self.name}] DEMO SIMULATION", (15, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 242, 254), 2)
        return frame, y1, y2

    def start(self, source_type: str = "webcam", source_value: str | None = None) -> dict:
        if self.running:
            self.stop()
            time.sleep(0.1)

        if source_value:
            self.source = source_value

        if source_type.lower() == "demo" or self.source == "demo":
            self.status = "Demo Live"
            self.running = True
            self.demo_frame_count = 0
            self.thread = threading.Thread(target=self._run_demo_loop, daemon=True)
            self.thread.start()
            return self.get_status()

        source = "0" if source_type.lower() == "webcam" else self.source
        try:
            source_int = int(str(source).strip()) if str(source).strip().isdigit() else str(source).strip()
        except ValueError:
            source_int = str(source).strip()

        try:
            cap = cv2.VideoCapture(source_int)
        except Exception:
            cap = None

        if cap is None or not cap.isOpened():
            print(f"[WARN {self.camera_id}] Unable to open source '{source_int}'. Falling back to Demo Simulation Mode.")
            self.status = "Demo Live (Fallback)"
            self.running = True
            self.demo_frame_count = 0
            self.thread = threading.Thread(target=self._run_demo_loop, daemon=True)
            self.thread.start()
            return self.get_status()

        self.cap = cap
        self.running = True
        self.status = "Live"
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.thread.start()
        return self.get_status()

    def stop(self) -> dict:
        self.running = False
        self.status = "Stopping..."
        if self.cap:
            self.cap.release()
            self.cap = None
        self.status = "Ready"
        self.latest_frame = self._placeholder_frame(f"{self.name} Stopped")
        return self.get_status()

    def _run_loop(self) -> None:
        consecutive_errors = 0
        while self.running:
            if not self.cap:
                break
            try:
                ret, frame = self.cap.read()
                if not ret or frame is None or frame.size == 0:
                    consecutive_errors += 1
                    if consecutive_errors > 15:
                        self.status = "Disconnected"
                        self.running = False
                        break
                    time.sleep(0.05)
                    continue

                consecutive_errors = 0
                try:
                    detections = self.detector.process_frame(frame)
                    events = self.gate_logic.update(detections, frame)

                    for event in events:
                        database.log_event(
                            track_id=event["track_id"],
                            object_type=event["class_name"],
                            direction=event["direction"],
                            frame=frame,
                            bbox=event["bbox"],
                            confidence=event["confidence"],
                            camera_id=self.camera_id,
                            person_code=event.get("person_code", "N/A"),
                            visit_count=event.get("visit_count", 1),
                            speed_kmh=event.get("speed_kmh", 0.0),
                            skin_ratio=event.get("skin_ratio", 100.0),
                            is_masked=event.get("is_masked", False),
                            threat_status=event.get("threat_status", "NORMAL"),
                            threat_category=event.get("threat_category", "NORMAL"),
                            severity_level=event.get("severity_level", "LOW"),
                            license_plate=event.get("license_plate", "N/A"),
                        )

                    annotated = self.gate_logic.draw_annotations(frame, detections)
                    self.latest_frame = annotated
                except Exception as err:
                    print(f"[ERROR {self.camera_id}] {err}")
                    self.latest_frame = frame.copy()

                self.status = "Live"
                time.sleep(0.03)
            except Exception:
                time.sleep(0.1)

        if self.cap:
            self.cap.release()
            self.cap = None
        self.running = False

    def _run_demo_loop(self) -> None:
        while self.running:
            frame, y1, y2 = self._generate_demo_frame(self.demo_frame_count)

            detections = self.detector.process_frame(frame)
            if len(detections) == 0:
                detections = sv.Detections(
                    xyxy=np.array([[180, y1, 240, y1 + 90], [400, y2, 500, y2 + 80]], dtype=np.float32),
                    confidence=np.array([0.88, 0.92], dtype=np.float32),
                    class_id=np.array([0, 2], dtype=np.int64),
                    tracker_id=np.array([1, 2], dtype=np.int64),
                )

            events = self.gate_logic.update(detections, frame)

            for event in events:
                database.log_event(
                    track_id=event["track_id"],
                    object_type=event["class_name"],
                    direction=event["direction"],
                    frame=frame,
                    bbox=event["bbox"],
                    confidence=event["confidence"],
                    camera_id=self.camera_id,
                    person_code=event.get("person_code", "N/A"),
                    visit_count=event.get("visit_count", 1),
                    speed_kmh=event.get("speed_kmh", 0.0),
                    skin_ratio=event.get("skin_ratio", 100.0),
                    is_masked=event.get("is_masked", False),
                    threat_status=event.get("threat_status", "NORMAL"),
                    threat_category=event.get("threat_category", "NORMAL"),
                    severity_level=event.get("severity_level", "LOW"),
                    license_plate=event.get("license_plate", "N/A"),
                )

            annotated = self.gate_logic.draw_annotations(frame, detections)
            self.latest_frame = annotated
            self.status = "Demo - Live"
            self.demo_frame_count += 1
            time.sleep(0.033)

        self.running = False

    def get_status(self) -> dict:
        counts = self.gate_logic.get_counts()
        return {
            "camera_id": self.camera_id,
            "name": self.name,
            "running": self.running,
            "source": self.source,
            "status": self.status,
            "in_count": counts["in_count"],
            "out_count": counts["out_count"],
            "total_events": counts["total_count"],
            "line_y_ratio": self.gate_logic.line_y_ratio,
        }


class MultiCameraManager:
    """Manager for multiple active CCTV channels loaded dynamically from user settings."""

    def __init__(self) -> None:
        self.pipelines: dict[str, SingleCameraPipeline] = {}
        self.reload_from_settings()

    def reload_from_settings(self) -> None:
        s = settings_manager.load_settings()
        cams = s.get("cameras", [])

        current_ids = {c["id"] for c in cams}
        for cam_id in list(self.pipelines.keys()):
            if cam_id not in current_ids:
                self.pipelines[cam_id].stop()
                del self.pipelines[cam_id]

        for cfg in cams:
            cam_id = cfg["id"]
            if cam_id not in self.pipelines:
                self.pipelines[cam_id] = SingleCameraPipeline(
                    camera_id=cam_id,
                    name=cfg.get("name", cam_id),
                    source=str(cfg.get("source", "0")),
                )
            else:
                self.pipelines[cam_id].name = cfg.get("name", cam_id)
                self.pipelines[cam_id].source = str(cfg.get("source", "0"))

    def get_pipeline(self, camera_id: str = DEFAULT_CAMERA) -> SingleCameraPipeline:
        self.reload_from_settings()
        if camera_id in self.pipelines:
            return self.pipelines[camera_id]
        if self.pipelines:
            return next(iter(self.pipelines.values()))
        pipe = SingleCameraPipeline("cam_1", "Gate 01 - Main Entrance", "0")
        self.pipelines["cam_1"] = pipe
        return pipe

    def get_all_statuses(self) -> list[dict]:
        self.reload_from_settings()
        return [pipe.get_status() for pipe in self.pipelines.values()]

    def start_all(self) -> list[dict]:
        self.reload_from_settings()
        res = []
        for pipe in self.pipelines.values():
            try:
                st = pipe.start(source_type="demo" if pipe.source == "demo" else "webcam")
                res.append(st)
            except Exception as err:
                res.append({"camera_id": pipe.camera_id, "error": str(err)})
        return res

    def stop_all(self) -> list[dict]:
        res = []
        for pipe in self.pipelines.values():
            res.append(pipe.stop())
        return res

    def start_camera(self, camera_id: str, source_type: str = "webcam", source_value: str | None = None) -> dict:
        pipe = self.get_pipeline(camera_id)
        return pipe.start(source_type=source_type, source_value=source_value)

    def stop_camera(self, camera_id: str) -> dict:
        pipe = self.get_pipeline(camera_id)
        return pipe.stop()

    def sync_gate_line(self, ratio: float) -> None:
        for pipe in self.pipelines.values():
            pipe.gate_logic.set_line_y_ratio(ratio)

    def reload_all_settings(self) -> None:
        for pipe in self.pipelines.values():
            pipe.gate_logic.reload_settings()


multi_cam_manager = MultiCameraManager()


def generate_video_feed(camera_id: str = DEFAULT_CAMERA):
    pipeline = multi_cam_manager.get_pipeline(camera_id)
    while True:
        try:
            frame = pipeline.latest_frame
            if frame is None or frame.size == 0:
                frame = pipeline._placeholder_frame("Stream warming up...")

            ok, buffer = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
            if not ok:
                time.sleep(0.03)
                continue

            yield (b"--frame\r\n" b"Content-Type: image/jpeg\r\n\r\n" + buffer.tobytes() + b"\r\n")
            time.sleep(0.03)
        except Exception:
            time.sleep(0.05)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/video_feed")
@app.route("/video_feed/<camera_id>")
def video_feed(camera_id: str = DEFAULT_CAMERA):
    return Response(generate_video_feed(camera_id), mimetype="multipart/x-mixed-replace; boundary=frame")


@app.route("/snapshot/<path:filename>")
@app.route("/snapshots/<path:filename>")
def serve_snapshot(filename: str):
    clean_filename = Path(filename).name
    file_path = SNAPSHOT_DIR / clean_filename
    if not file_path.exists():
        # Dynamic Cyber ROI Fallback Snapshot
        frame = np.zeros((180, 240, 3), dtype=np.uint8)
        for y in range(180):
            val = int(15 + (y / 180.0) * 20)
            frame[y, :] = (val, val + 5, val + 15)
        cv2.rectangle(frame, (10, 10), (230, 170), (0, 242, 254), 1)
        cv2.putText(frame, "ROI SNAPSHOT", (45, 85), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 242, 254), 2, cv2.LINE_AA)
        cv2.putText(frame, clean_filename[:18], (35, 115), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (148, 163, 184), 1, cv2.LINE_AA)
        ok, buf = cv2.imencode(".jpg", frame)
        return Response(buf.tobytes(), mimetype="image/jpeg")
    return send_from_directory(str(SNAPSHOT_DIR), clean_filename)


@app.route("/api/snapshot")
@app.route("/api/snapshot/<camera_id>")
def api_snapshot(camera_id: str = DEFAULT_CAMERA):
    pipeline = multi_cam_manager.get_pipeline(camera_id)
    frame = pipeline.latest_frame
    if frame is None or frame.size == 0:
        frame = pipeline._placeholder_frame("CCTV Snapshot")

    ok, buffer = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
    if not ok:
        return jsonify({"ok": False, "error": "Failed to capture snapshot"}), 500

    filename = f"cctv_snapshot_{camera_id}_{int(time.time())}.jpg"
    return Response(
        buffer.tobytes(),
        mimetype="image/jpeg",
        headers={
            "Content-Type": "image/jpeg",
            "Content-Disposition": f"attachment; filename={filename}"
        }
    )


@app.route("/api/cameras")
def api_cameras():
    return jsonify(multi_cam_manager.get_all_statuses())


@app.route("/api/cameras/start_all", methods=["POST"])
def api_cameras_start_all():
    return jsonify({"ok": True, "statuses": multi_cam_manager.start_all()})


@app.route("/api/cameras/stop_all", methods=["POST"])
def api_cameras_stop_all():
    return jsonify({"ok": True, "statuses": multi_cam_manager.stop_all()})


@app.route("/api/cameras/start/<cam_id>", methods=["POST"])
def api_cameras_start(cam_id: str):
    return jsonify({"ok": True, "running": multi_cam_manager.start_camera(cam_id)})


@app.route("/api/cameras/stop/<cam_id>", methods=["POST"])
def api_cameras_stop(cam_id: str):
    return jsonify({"ok": True, "running": multi_cam_manager.stop_camera(cam_id)})



@app.route("/api/cameras/sync_gate_line", methods=["POST"])
def api_cameras_sync_gate_line():
    data = request.get_json(silent=True) or {}
    ratio = float(data.get("y_ratio", 0.50))
    multi_cam_manager.sync_gate_line(ratio)
    return jsonify({"ok": True, "y_ratio": ratio})


@app.route("/api/lockdown", methods=["POST"])
def api_lockdown():
    data = request.get_json(silent=True) or {}
    reason = str(data.get("reason", "MANUAL OPERATOR LOCKDOWN")).strip()
    res = database.trigger_emergency_lockdown(reason)
    return jsonify(res)


@app.route("/api/cameras/add", methods=["POST"])
def api_cameras_add():
    data = request.get_json(silent=True) or {}
    cam_id = str(data.get("id", "")).strip()
    name = str(data.get("name", "")).strip()
    source = str(data.get("source", "0")).strip()

    if not cam_id or not name:
        return jsonify({"ok": False, "error": "Camera ID and Name are required"}), 400

    settings_manager.add_camera_config(cam_id, name, source)
    multi_cam_manager.reload_from_settings()
    return jsonify({"ok": True, "cameras": multi_cam_manager.get_all_statuses()})


@app.route("/api/cameras/<cam_id>", methods=["DELETE"])
def api_cameras_delete(cam_id: str):
    settings_manager.remove_camera_config(cam_id)
    multi_cam_manager.reload_from_settings()
    return jsonify({"ok": True, "cameras": multi_cam_manager.get_all_statuses()})


@app.route("/api/status")
@app.route("/api/status/<camera_id>")
def api_status(camera_id: str = DEFAULT_CAMERA):
    pipeline = multi_cam_manager.get_pipeline(camera_id)
    return jsonify(pipeline.get_status())


@app.route("/api/threats")
def api_threats():
    return jsonify(database.get_threat_alerts(20))


@app.route("/api/logs", methods=["GET", "POST", "DELETE"])
def api_logs():
    try:
        if request.method in ("POST", "DELETE"):
            data = request.get_json(silent=True) or {}
            log_id = data.get("log_id") or request.args.get("log_id")
            delete_all = data.get("all", False) or request.args.get("all") in ("true", "1")
            
            if log_id is not None:
                try:
                    deleted = database.delete_access_log(int(log_id))
                    return jsonify({"ok": True, "deleted": deleted, "log_id": log_id})
                except ValueError:
                    return jsonify({"ok": False, "error": "Invalid log_id"}), 400
            else:
                res = database.delete_all_access_logs()
                return jsonify(res)

        camera_id = request.args.get("camera_id")
        return jsonify(database.get_recent_logs(50, camera_id=camera_id))
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500


@app.route("/api/logs/delete", methods=["POST", "DELETE"])
@app.route("/api/logs/clear", methods=["POST", "DELETE"])
def api_clear_logs():
    try:
        data = request.get_json(silent=True) or {}
        log_id = data.get("log_id") or request.args.get("log_id")
        if log_id is not None:
            deleted = database.delete_access_log(int(log_id))
            return jsonify({"ok": True, "deleted": deleted, "log_id": log_id})
        res = database.delete_all_access_logs()
        return jsonify(res)
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500


@app.route("/api/stats")
def api_stats():
    return jsonify(database.get_log_stats())


@app.route("/api/hourly_stats")
def api_hourly_stats():
    return jsonify(database.get_hourly_traffic_stats())


@app.route("/api/visitors", methods=["GET", "POST", "PUT", "DELETE"])
def api_visitors():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        code = str(data.get("person_code", "")).strip()
        name = str(data.get("full_name", "Anonymous Visitor")).strip()
        role = str(data.get("role", "VISITOR")).strip()
        status = str(data.get("status", "REGULAR")).strip()
        notes = str(data.get("notes", "")).strip()

        if not code:
            return jsonify({"ok": False, "error": "Person Code is required"}), 400

        res = database.add_person_profile(code, name, role, status, notes)
        return jsonify(res)

    elif request.method == "PUT":
        data = request.get_json(silent=True) or {}
        code = str(data.get("person_code", "")).strip()
        name = str(data.get("full_name", "")).strip()
        role = str(data.get("role", "VISITOR")).strip()
        status = str(data.get("status", "REGULAR")).strip()
        notes = str(data.get("notes", "")).strip()

        if not code:
            return jsonify({"ok": False, "error": "Person Code is required"}), 400

        updated = database.update_person_profile(code, name, role, status, notes)
        return jsonify({"ok": True, "updated": updated})

    elif request.method == "DELETE":
        data = request.get_json(silent=True) or {}
        if data.get("all") is True or data.get("person_code") == "ALL":
            res = database.delete_all_person_profiles()
            return jsonify(res)

        code = str(data.get("person_code", "")).strip()
        if not code:
            return jsonify({"ok": False, "error": "Person Code is required"}), 400

        deleted = database.delete_person_profile(code)
        return jsonify({"ok": True, "deleted": deleted})

    return jsonify(database.get_frequent_visitors(50))


@app.route("/api/settings", methods=["GET", "POST"])
def api_settings():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        updated = settings_manager.save_settings(data)
        multi_cam_manager.reload_all_settings()
        return jsonify({"ok": True, "settings": updated})
    return jsonify(settings_manager.load_settings())


@app.route("/api/watchlist", methods=["GET", "POST", "DELETE"])
def api_watchlist():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        plate = str(data.get("plate_text", "")).strip()
        status = str(data.get("status", "BLACKLIST")).strip()
        owner = str(data.get("owner_name", "Unknown")).strip()
        notes = str(data.get("notes", "")).strip()

        if not plate:
            return jsonify({"ok": False, "error": "Plate text is required"}), 400

        res = database.add_watchlist_entry(plate, status, owner, notes)
        return jsonify(res)

    elif request.method == "DELETE":
        data = request.get_json(silent=True) or {}
        plate = str(data.get("plate_text", "")).strip()
        if not plate:
            return jsonify({"ok": False, "error": "Plate text is required"}), 400

        deleted = database.remove_watchlist_entry(plate)
        return jsonify({"ok": True, "deleted": deleted})

    return jsonify(database.get_watchlist())


@app.route("/api/system_health")
def api_system_health():
    cpu = psutil.cpu_percent(interval=None)
    ram = psutil.virtual_memory().percent
    disk = psutil.disk_usage('/').percent
    uptime = time.time() - psutil.boot_time()
    return jsonify({
        "ok": True,
        "cpu": cpu,
        "ram": ram,
        "disk": disk,
        "uptime": uptime
    })


@app.route("/api/purge_snapshots", methods=["POST"])
def api_purge_snapshots():
    data = request.get_json(silent=True) or {}
    days = int(data.get("retention_days", 30))
    res = database.purge_old_data(days)
    return jsonify(res)


@app.route("/api/start", methods=["POST"])
def api_start():
    data = request.get_json(silent=True) or {}
    camera_id = str(data.get("camera_id", DEFAULT_CAMERA)).strip()
    source_type = str(data.get("source_type", "webcam")).strip()
    source_value = str(data.get("source_value", "")).strip()

    pipeline = multi_cam_manager.get_pipeline(camera_id)
    try:
        res = pipeline.start(source_type=source_type, source_value=source_value)
        return jsonify({"ok": True, "status": res})
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.route("/api/stop", methods=["POST"])
def api_stop():
    data = request.get_json(silent=True) or {}
    camera_id = str(data.get("camera_id", DEFAULT_CAMERA)).strip()
    pipeline = multi_cam_manager.get_pipeline(camera_id)
    res = pipeline.stop()
    return jsonify({"ok": True, "status": res})


@app.route("/api/update_gate_line", methods=["POST"])
def api_update_gate_line():
    data = request.get_json(silent=True) or {}
    camera_id = str(data.get("camera_id", DEFAULT_CAMERA)).strip()
    ratio = float(data.get("y_ratio", 0.50))

    pipeline = multi_cam_manager.get_pipeline(camera_id)
    pipeline.gate_logic.set_line_y_ratio(ratio)
    return jsonify({"ok": True, "camera_id": camera_id, "y_ratio": pipeline.gate_logic.line_y_ratio})


@app.route("/api/toggle_option", methods=["POST"])
def api_toggle_option():
    data = request.get_json(silent=True) or {}
    camera_id = str(data.get("camera_id", DEFAULT_CAMERA)).strip()
    feature = str(data.get("feature", "boxes"))
    enabled = bool(data.get("enabled", True))

    pipeline = multi_cam_manager.get_pipeline(camera_id)
    pipeline.gate_logic.set_toggle(feature, enabled)
    return jsonify({"ok": True, "camera_id": camera_id, "feature": feature, "enabled": enabled})


@app.route("/api/export_csv")
def api_export_csv():
    try:
        csv_path = database.export_to_csv()
        return send_file(csv_path, as_attachment=True, download_name=Path(csv_path).name)
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500


@app.route("/api/dispatch", methods=["GET", "POST"])
def api_dispatch():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        log_id = int(data.get("log_id", 0))
        camera_id = str(data.get("camera_id", "cam_1")).strip()
        unit_name = str(data.get("unit_name", "Patrol Unit 1 Alpha")).strip()
        officer_name = str(data.get("officer_name", "Officer Sharma")).strip()
        threat_type = str(data.get("threat_type", "WEAPON_ALERT")).strip()
        notes = str(data.get("notes", "")).strip()

        res = database.dispatch_officer(
            log_id=log_id,
            camera_id=camera_id,
            unit_name=unit_name,
            officer_name=officer_name,
            threat_type=threat_type,
            notes=notes,
        )
        return jsonify(res)

    return jsonify(database.get_recent_dispatches())


@app.route("/api/security_report")
def api_security_report():
    stats = database.get_log_stats()
    threats = database.get_threat_alerts(10)
    dispatches = database.get_recent_dispatches(10)

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>CSJMU Security Matrix - Executive Audit Report</title>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 40px; color: #1e293b; background: #f8fafc; }}
            .header {{ border-bottom: 3px solid #0ea5e9; padding-bottom: 16px; margin-bottom: 24px; display: flex; justify-content: space-between; align-items: center; }}
            h1 {{ margin: 0; color: #0f172a; font-size: 24px; }}
            .sub {{ color: #64748b; font-size: 14px; margin-top: 4px; }}
            .stats-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 30px; }}
            .stat-card {{ background: #ffffff; padding: 16px; border-radius: 8px; border: 1px solid #e2e8f0; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }}
            .stat-label {{ font-size: 12px; color: #64748b; text-transform: uppercase; font-weight: 600; }}
            .stat-val {{ font-size: 28px; font-weight: 800; color: #0284c7; margin-top: 6px; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 16px; background: #ffffff; border-radius: 8px; overflow: hidden; border: 1px solid #e2e8f0; }}
            th, td {{ padding: 12px 16px; text-align: left; font-size: 13px; border-bottom: 1px solid #e2e8f0; }}
            th {{ background: #f1f5f9; font-weight: 700; color: #475569; }}
            .badge {{ padding: 4px 8px; border-radius: 4px; font-weight: 700; font-size: 11px; }}
            .badge-red {{ background: #fee2e2; color: #dc2626; }}
            .badge-green {{ background: #dcfce7; color: #16a34a; }}
            .btn-print {{ padding: 10px 20px; background: #0284c7; color: white; border: none; border-radius: 6px; font-weight: 700; cursor: pointer; }}
            @media print {{ .btn-print {{ display: none; }} body {{ background: white; margin: 0; }} }}
        </style>
    </head>
    <body>
        <div class="header">
            <div>
                <h1>CSJMU AI SECURITY MATRIX — EXECUTIVE AUDIT REPORT</h1>
                <div class="sub">Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} • Autonomous Security Network</div>
            </div>
            <button class="btn-print" onclick="window.print()">🖨️ Print / Save PDF</button>
        </div>

        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-label">Total Access Events</div>
                <div class="stat-val">{stats.get('total_count', 0)}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Entry Count</div>
                <div class="stat-val" style="color: #16a34a;">{stats.get('in_count', 0)}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Exit Count</div>
                <div class="stat-val" style="color: #dc2626;">{stats.get('out_count', 0)}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Security Threat Alerts</div>
                <div class="stat-val" style="color: #eab308;">{stats.get('threat_count', 0)}</div>
            </div>
        </div>

        <h2>🚨 High-Risk Security Threat Log (Recent 10)</h2>
        <table>
            <thead>
                <tr>
                    <th>Log ID</th>
                    <th>Time</th>
                    <th>Camera</th>
                    <th>Object</th>
                    <th>Threat Level</th>
                    <th>ANPR Plate</th>
                </tr>
            </thead>
            <tbody>
                {''.join([f"<tr><td>#{t['id']}</td><td>{t['timestamp']}</td><td>{t['camera_id']}</td><td>{t.get('object_type', 'object')}</td><td><span class='badge badge-red'>{t.get('threat_level', 'CRITICAL')}</span></td><td>{t.get('anpr_plate', 'N/A')}</td></tr>" for t in threats]) or "<tr><td colspan='6'>No critical threats logged.</td></tr>"}
            </tbody>
        </table>

        <h2 style="margin-top: 30px;">🛡️ Security Patrol Officer Dispatches</h2>
        <table>
            <thead>
                <tr>
                    <th>Dispatch ID</th>
                    <th>Time</th>
                    <th>Patrol Unit</th>
                    <th>Officer</th>
                    <th>Threat Code</th>
                    <th>Status</th>
                </tr>
            </thead>
            <tbody>
                {''.join([f"<tr><td>#{d['id']}</td><td>{d['timestamp']}</td><td>{d['unit_name']}</td><td>{d['officer_name']}</td><td>{d['threat_type']}</td><td><span class='badge badge-green'>{d['status']}</span></td></tr>" for d in dispatches]) or "<tr><td colspan='6'>No officer dispatches logged yet.</td></tr>"}
            </tbody>
        </table>
    </body>
    </html>
    """
    return html


if __name__ == "__main__":
    database.init_db()
    print("[INFO] Starting Multi-Camera AI CCTV Server at http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)
