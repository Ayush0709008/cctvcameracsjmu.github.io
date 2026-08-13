import cv2
import time

print("Testing camera access...")
print("=" * 50)

for i in range(5):
    print(f"\nTrying camera index {i}...")
    cap = cv2.VideoCapture(i)
    if not cap.isOpened():
        print(f"  ❌ Camera {i} failed to open")
        continue
    
    print(f"  ✓ Camera {i} opened")
    
    # Try to read a frame
    success_count = 0
    for attempt in range(30):
        ret, frame = cap.read()
        if ret and frame is not None and frame.size > 0:
            success_count += 1
            print(f"  ✓ Frame {attempt+1}: {frame.shape} - SUCCESS")
            break
        else:
            if attempt % 10 == 0:
                print(f"  ⏳ Attempt {attempt+1}/30 - waiting for frame...")
            time.sleep(0.05)
    
    if success_count == 0:
        print(f"  ❌ Camera {i} opened but NO valid frames after 30 attempts")
    
    cap.release()

print("\n" + "=" * 50)
print("Camera test complete. If all cameras failed, try:")
print("1. Close other apps using the camera (Zoom, Teams, etc.)")
print("2. Use a VIDEO FILE instead for testing")
print("3. Check Windows Settings > Privacy > Camera permissions")
