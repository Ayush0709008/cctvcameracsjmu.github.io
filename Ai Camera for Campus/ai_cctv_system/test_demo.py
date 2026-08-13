import requests
import time

print("Testing Demo Mode API...")
try:
    # Test starting demo mode
    resp = requests.post('http://127.0.0.1:5000/api/start', 
                        json={'source_type': 'demo'})
    print("Start Response:", resp.json())
    
    # Give it a moment to start
    time.sleep(2)
    
    # Check status
    resp = requests.get('http://127.0.0.1:5000/api/status')
    status = resp.json()
    print("\nStatus:", status)
    print("Running:", status.get('running'))
    print("Status message:", status.get('status'))
    
    # Get a frame
    resp = requests.get('http://127.0.0.1:5000/video_feed', stream=True)
    if resp.status_code == 200:
        print("\n✓ Video feed is streaming")
        print("Content-Type:", resp.headers.get('content-type'))
    else:
        print(f"\n✗ Video feed error: {resp.status_code}")
        
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
