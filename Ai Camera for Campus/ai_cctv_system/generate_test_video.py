"""Generate a test video file with objects moving across the gate line."""
import os
import cv2
import numpy as np

def create_test_video(output_path="data/test.mp4", width=640, height=480, fps=30, duration=10):
    """Create a test video with objects crossing the gate line vertically."""
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

    print(f"Generating test video: {output_path}")

    total_frames = fps * duration
    for frame_num in range(total_frames):
        frame = np.zeros((height, width, 3), dtype=np.uint8)

        # Draw grid background
        for i in range(0, width, 50):
            cv2.line(frame, (i, 0), (i, height), (30, 30, 30), 1)
        for i in range(0, height, 50):
            cv2.line(frame, (0, i), (width, i), (30, 30, 30), 1)

        # Object 1 (Person walking top to bottom across line y=240)
        progress = (frame_num % (total_frames // 2)) / (total_frames // 2)
        if (frame_num // (total_frames // 2)) % 2 == 0:
            y1 = int(50 + progress * 320)  # Move DOWN (50 -> 370)
        else:
            y1 = int(370 - progress * 320) # Move UP (370 -> 50)

        cv2.rectangle(frame, (180, y1), (240, y1 + 90), (0, 255, 0), -1)
        cv2.putText(frame, "Person", (180, max(20, y1 - 10)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        # Object 2 (Car moving bottom to top across line y=240)
        if (frame_num // (total_frames // 2)) % 2 == 0:
            y2 = int(370 - progress * 320) # Move UP (370 -> 50)
        else:
            y2 = int(50 + progress * 320)  # Move DOWN (50 -> 370)

        cv2.rectangle(frame, (400, y2), (500, y2 + 80), (255, 150, 0), -1)
        cv2.putText(frame, "Car", (400, max(20, y2 - 10)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        # Draw gate line indicator at 50% height (y=240)
        cv2.line(frame, (32, 240), (608, 240), (0, 255, 255), 2)
        cv2.putText(frame, "VIRTUAL GATE LINE", (220, 230), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
        cv2.putText(frame, f"Frame: {frame_num+1}/{total_frames}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 1)

        out.write(frame)

    out.release()
    print(f"[OK] Test video created: {output_path}")

if __name__ == "__main__":
    create_test_video()
