from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import cv2

import database
from ai_detector import AIDetector
from config import SNAPSHOT_DIR, VIDEO_SOURCE
from logic_engine import CampusGateLogic


def parse_args():
    parser = argparse.ArgumentParser(description="AI Campus Gate CCTV Tracking and Logging System")
    parser.add_argument(
        "--source",
        type=str,
        default=str(VIDEO_SOURCE),
        help="Video source: webcam index (0), video file path ('data/test.mp4'), or RTSP stream URL ('rtsp://...')",
    )
    parser.add_argument(
        "--no-display",
        action="store_true",
        help="Run system in headless mode without opening GUI window",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    # Determine source type (int for webcam index, str for file or RTSP stream)
    raw_source = args.source.strip()
    if raw_source.isdigit():
        source: int | str = int(raw_source)
    else:
        source = raw_source

    print("=========================================================")
    print("      AI CAMPUS CCTV TRACKING & LOGGING SYSTEM          ")
    print("=========================================================")
    print(f"[INFO] Initializing Database at: {database.DATABASE_URL}")
    database.init_db()

    print(f"[INFO] Initializing YOLOv8 AI Detector & ByteTrack...")
    detector = AIDetector()
    gate_logic = CampusGateLogic()

    print(f"[INFO] Opening Video Stream: {source}")
    cap = cv2.VideoCapture(source)

    if not cap.isOpened():
        print(f"[ERROR] Failed to open video source: {source}", file=sys.stderr)
        sys.exit(1)

    window_name = "Campus Gate AI CCTV - Detection & Tracking"
    if not args.no_display:
        cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(window_name, 960, 540)

    fps_count = 0
    fps_start_time = time.time()
    current_fps = 0.0

    print("[INFO] CCTV Stream Running... Press 'q' or 'ESC' to exit.")
    print("---------------------------------------------------------")

    try:
        while True:
            ret, frame = cap.read()

            if not ret or frame is None:
                # If reading video file, loop back to start
                if isinstance(source, str) and Path(source).exists():
                    print("[INFO] Video file reached end. Looping stream...")
                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    continue
                else:
                    print("[WARNING] Frame read returned empty or stream disconnected. Retrying...")
                    time.sleep(0.5)
                    continue

            # Step 1: AI Object Detection & ByteTrack Multi-Object Tracking
            detections = detector.process_frame(frame)

            # Step 2: Spatial Line Zone Crossing Update
            events = gate_logic.update(detections, frame)

            # Step 3: Database Logging & Crop Snapshot Saving
            for event in events:
                log_entry = database.log_event(
                    track_id=event["track_id"],
                    object_type=event["class_name"],
                    direction=event["direction"],
                    frame=frame,
                    bbox=event["bbox"],
                    confidence=event["confidence"],
                )
                print(
                    f"[EVENT LOGGED] ID: #{log_entry.id} | Track: #{log_entry.track_id} | "
                    f"Class: {log_entry.object_type.upper()} | Dir: {log_entry.direction} | "
                    f"Crop: {log_entry.snapshot_path}"
                )

            # Calculate FPS
            fps_count += 1
            if time.time() - fps_start_time >= 1.0:
                current_fps = fps_count / (time.time() - fps_start_time)
                fps_count = 0
                fps_start_time = time.time()

            # Step 4: Visual Annotations
            annotated_frame = gate_logic.draw_annotations(frame, detections)

            # Render FPS overlay on screen
            cv2.putText(
                annotated_frame,
                f"FPS: {current_fps:.1f}",
                (annotated_frame.shape[1] - 120, 26),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2,
            )

            # Step 5: Display Frame
            if not args.no_display:
                cv2.imshow(window_name, annotated_frame)
                key = cv2.waitKey(1) & 0xFF
                if key == ord("q") or key == 27:  # 'q' or ESC
                    print("[INFO] Exit key pressed by user.")
                    break

    except KeyboardInterrupt:
        print("\n[INFO] Stopped by user (KeyboardInterrupt).")

    finally:
        cap.release()
        if not args.no_display:
            cv2.destroyAllWindows()

        stats = database.get_log_stats()
        print("\n=========================================================")
        print("                 SYSTEM SUMMARY REPORT                  ")
        print("=========================================================")
        print(f" Total Logged Events: {stats['total_events']}")
        print(f" Entry Count:        {stats['total_entry']}")
        print(f" Exit Count:         {stats['total_exit']}")
        print(f" Object Breakdown:   {stats['by_object_type']}")
        print(f" Snapshots Saved:    {SNAPSHOT_DIR}")
        print("=========================================================")


if __name__ == "__main__":
    main()
