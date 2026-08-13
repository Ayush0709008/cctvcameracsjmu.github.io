from __future__ import annotations

import threading
import time
import sys

import cv2
import numpy as np
from flask import Flask, Response, jsonify, render_template, request

import database
from ai_detector import AIDetector
from logic_engine import CampusGateLogic

# Setup logging to file
log_file = open("debug.log", "w", buffering=1)
def log_msg(msg):
    timestamp = time.strftime("%H:%M:%S")
    line = f"[{timestamp}] {msg}\n"
    log_file.write(line)
    log_file.flush()
    print(line, end='')
    sys.stdout.flush()

log_msg("=== Flask app started ===")

app = Flask(__name__, template_folder="templates", static_folder="static")


class CameraManager:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.running = False
        self.status = "Ready"
        self.source = "0"
        self.latest_frame = self._placeholder_frame("Waiting for camera...")
        self.cap = None
        self.thread = None
        self.detector = AIDetector()
        self.gate_logic = CampusGateLogic()
        self.in_count = 0
        self.out_count = 0
        self.total_events = 0
        self.demo_frame_count = 0

    @staticmethod
    def _blank_frame():
        return np.zeros((480, 640, 3), dtype=np.uint8)

    @staticmethod
    def _placeholder_frame(text: str):
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.putText(frame, text, (120, 240), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0, 255, 255), 2)
        return frame

    @staticmethod
    def _generate_demo_frame(frame_num: int):
        """Generate a synthetic demo frame with moving objects."""
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Draw grid background
        for i in range(0, 640, 50):
            cv2.line(frame, (i, 0), (i, 480), (30, 30, 30), 1)
        for i in range(0, 480, 50):
            cv2.line(frame, (0, i), (640, i), (30, 30, 30), 1)
        
        # Draw moving rectangle (person walking left-right)
        x = int((frame_num % 240) * (480 / 240))
        cv2.rectangle(frame, (x, 150), (x + 60, 300), (0, 255, 0), 2)
        cv2.putText(frame, "Person", (x, 140), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        
        # Draw moving circle
        y = int(150 + 100 * np.sin(frame_num / 50))
        cx = int(320 + 150 * np.cos(frame_num / 80))
        cv2.circle(frame, (cx, int(y)), 25, (0, 0, 255), 2)
        cv2.putText(frame, "Object", (cx - 25, int(y) - 40), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
        
        # Draw detection zone line (from config)
        cv2.line(frame, (80, 360), (560, 360), (255, 0, 0), 2)
        cv2.putText(frame, "Detection Zone", (250, 345), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1)
        
        # Draw frame info
        cv2.putText(frame, f"DEMO MODE - Frame {frame_num}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
        
        return frame

    def start(self, source_type: str = "webcam", source_value: str = "0") -> dict:
        with self.lock:
            if self.running:
                return self.get_status()

            # Handle demo mode
            if source_type.lower() == "demo":
                self.source = "DEMO"
                self.status = "Demo mode running..."
                self.latest_frame = self._placeholder_frame("Starting demo...")
                self.cap = None
                self.running = True
                self.demo_frame_count = 0
                self.thread = threading.Thread(target=self._run_demo_loop, daemon=True)
                self.thread.start()
                return self.get_status()

            source = "0" if source_type.lower() == "webcam" else (source_value or "data/test.mp4")
            try:
                source_int = int(str(source).strip()) if str(source).strip().isdigit() else str(source).strip()
            except ValueError:
                source_int = str(source).strip()

            self.source = str(source_int)
            self.status = "Starting camera..."
            self.latest_frame = self._placeholder_frame("Starting camera...")

            camera_candidates = []
            if source_type.lower() == "webcam":
                camera_candidates = [source_int, 0, 1, 2, 3]
            else:
                camera_candidates = [source_int]

            log_msg(f"Opening source. Type={source_type}, Candidates={camera_candidates}")
            
            opened_cap = None
            for candidate in camera_candidates:
                log_msg(f"Trying camera index: {candidate}")
                cap = cv2.VideoCapture(candidate)
                if not cap.isOpened():
                    log_msg(f"Camera {candidate} failed to open")
                    continue
                
                log_msg(f"Camera {candidate} opened, testing frame capture...")
                for attempt in range(10):
                    ret, frame = cap.read()
                    if ret and frame is not None and frame.size > 0:
                        log_msg(f"SUCCESS! Got valid frame from camera {candidate}: shape={frame.shape}")
                        opened_cap = cap
                        self.latest_frame = frame.copy()
                        self.source = str(candidate)
                        break
                    log_msg(f"Attempt {attempt+1}: ret={ret}, frame is None={frame is None}, frame.size={frame.size if frame is not None else 'N/A'}")
                    time.sleep(0.1)
                
                if opened_cap is not None:
                    log_msg(f"Using camera {candidate}")
                    break
                
                log_msg(f"Camera {candidate} failed after 10 attempts")
                cap.release()

            if opened_cap is None:
                log_msg(f"ERROR: Failed to open ANY camera source")
                self.running = False
                self.status = "Failed to open source"
                self.latest_frame = self._placeholder_frame("Camera not available")
                raise RuntimeError(f"Unable to open source: {source_int}")

            log_msg(f"Successfully opened camera, starting capture thread")
            self.cap = opened_cap
            self.running = True
            self.thread = threading.Thread(target=self._run_loop, daemon=True)
            self.thread.start()
            return self.get_status()

    def stop(self) -> dict:
        with self.lock:
            self.running = False
            self.status = "Stopping..."
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        if self.thread is not None and self.thread.is_alive():
            self.thread.join(timeout=2)
        self.status = "Ready"
        return self.get_status()

    def _run_loop(self) -> None:
        log_msg(f"Camera loop started for source: {self.source}")
        frame_count = 0
        consecutive_errors = 0
        
        while self.running:
            if self.cap is None:
                log_msg("Cap is None, breaking")
                break
            
            try:
                ret, frame = self.cap.read()
                
                if not ret or frame is None:
                    consecutive_errors += 1
                    if consecutive_errors % 10 == 0:
                        log_msg(f"Frame read failed (error #{consecutive_errors}), ret={ret}, frame is None")
                    if consecutive_errors > 30:
                        log_msg(f"Too many errors, stopping")
                        self.status = "Stream error"
                        self.running = False
                        self.latest_frame = self._placeholder_frame("Camera failed")
                        break
                    time.sleep(0.05)
                    continue
                
                consecutive_errors = 0
                
                if frame.size == 0:
                    log_msg("Frame size is 0, skipping")
                    self.latest_frame = self._placeholder_frame("Camera warming up...")
                    time.sleep(0.05)
                    continue

                try:
                    # Try to process with detector, but fallback to raw frame if it fails
                    detections = self.detector.process_frame(frame)
                    events = self.gate_logic.update(detections, frame)

                    for event in events:
                        direction = str(event["direction"]).upper()
                        if direction == "ENTRY":
                            self.in_count += 1
                        elif direction == "EXIT":
                            self.out_count += 1
                        self.total_events += 1
                        database.log_event(
                            track_id=event["track_id"],
                            object_type=event["class_name"],
                            direction=direction,
                            frame=frame,
                            bbox=event["bbox"],
                        )
                    
                    annotated = self.gate_logic.draw_annotations(frame, detections)
                    self.latest_frame = annotated
                except Exception as detector_error:
                    # Detector failed, just show raw frame
                    log_msg(f"Detector error: {detector_error}, showing raw frame instead")
                    self.latest_frame = frame.copy()
                
                self.status = "Live"
                frame_count += 1
                if frame_count % 60 == 0:
                    log_msg(f"Processed {frame_count} frames successfully")
                    
                time.sleep(0.033)  # ~30 FPS
                
            except Exception as loop_error:
                log_msg(f"Loop exception: {loop_error}")
                consecutive_errors += 1
                time.sleep(0.1)

        if self.cap is not None:
            self.cap.release()
            self.cap = None
        self.running = False
        self.status = "Ready"
        log_msg(f"Camera loop ended. Processed {frame_count} frames total")

    def _run_demo_loop(self) -> None:
        """Run demo mode with synthetic frames."""
        log_msg("Demo mode loop started")
        while self.running:
            frame = self._generate_demo_frame(self.demo_frame_count)
            
            # Process frame through detector and logic
            detections = self.detector.process_frame(frame)
            events = self.gate_logic.update(detections, frame)

            for event in events:
                direction = str(event["direction"]).upper()
                if direction == "ENTRY":
                    self.in_count += 1
                elif direction == "EXIT":
                    self.out_count += 1
                self.total_events += 1
                database.log_event(
                    track_id=event["track_id"],
                    object_type=event["class_name"],
                    direction=direction,
                    frame=frame,
                    bbox=event["bbox"],
                )

            annotated = self.gate_logic.draw_annotations(frame, detections)
            self.latest_frame = annotated
            self.status = "Demo - Live"
            self.demo_frame_count += 1
            time.sleep(0.033)  # ~30 FPS

        self.running = False
        self.status = "Ready"
        log_msg("Demo mode loop ended")

    def get_status(self) -> dict:
        return {
            "running": self.running,
            "source": self.source,
            "status": self.status,
            "in_count": self.in_count,
            "out_count": self.out_count,
            "total_events": self.total_events,
        }

    def get_logs(self) -> list[dict]:
        with database.SessionLocal() as session:
            rows = session.query(database.CampusAccessLog).order_by(database.CampusAccessLog.timestamp.desc()).limit(10).all()
        return [
            {
                "id": row.id,
                "timestamp": row.timestamp.isoformat(),
                "track_id": row.track_id,
                "object_type": row.object_type,
                "direction": row.direction,
                "snapshot_path": row.snapshot_path,
            }
            for row in rows
        ]


camera_manager = CameraManager()

def generate_video_feed():
    log_msg("Video feed started")
    frame_count = 0
    while True:
        try:
            frame = camera_manager.latest_frame
            if frame is None:
                frame = camera_manager._placeholder_frame("Waiting for camera...")
            
            # Ensure frame is valid
            if frame.size == 0:
                frame = camera_manager._placeholder_frame("Camera warming up...")
            
            ok, buffer = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
            if not ok:
                log_msg("JPEG encode failed")
                time.sleep(0.05)
                continue
            
            data = buffer.tobytes()
            if not data:
                log_msg("Buffer is empty")
                time.sleep(0.05)
                continue
            
            frame_count += 1
            if frame_count % 100 == 0:
                log_msg(f"Video feed sent {frame_count} frames")
            
            yield (b"--frame\r\n" b"Content-Type: image/jpeg\r\n\r\n" + data + b"\r\n")
            time.sleep(0.03)
            
        except Exception as e:
            log_msg(f"Video feed error: {e}")
            time.sleep(0.1)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/video_feed")
def video_feed():
    return Response(generate_video_feed(), mimetype="multipart/x-mixed-replace; boundary=frame")


@app.route("/api/status")
def api_status():
    return jsonify(camera_manager.get_status())


@app.route("/api/logs")
def api_logs():
    return jsonify(camera_manager.get_logs())


@app.route("/api/start", methods=["POST"])
def api_start():
    data = request.get_json(silent=True) or {}
    source_type = str(data.get("source_type", "webcam")).strip() or "webcam"
    source_value = str(data.get("source_value", "0")).strip() or "0"
    log_msg(f"API start called: source_type={source_type}, source_value={source_value}")
    try:
        response = camera_manager.start(source_type=source_type, source_value=source_value)
        log_msg(f"Start successful: {response}")
        return jsonify({"ok": True, "status": response})
    except Exception as exc:
        log_msg(f"Start failed: {exc}")
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.route("/api/stop", methods=["POST"])
def api_stop():
    log_msg("API stop called")
    response = camera_manager.stop()
    return jsonify({"ok": True, "status": response})


if __name__ == "__main__":
    log_msg("Initializing database")
    database.init_db()
    log_msg("Starting Flask server")
    app.run(host="0.0.0.0", port=5000, debug=False)
