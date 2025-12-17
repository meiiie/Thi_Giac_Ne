"""
Backend Integration Test
Run from project root: python tests/test_backend.py
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Apply OpenMP fix
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
os.environ["OMP_NUM_THREADS"] = "1"

import time
import requests
import threading

# Test configuration
API_BASE = "http://127.0.0.1:8000/api/v1"
TEST_VIDEO = "data/traffic.mp4"

def test_health():
    """Test if API is responding"""
    print("[TEST] Health check...")
    try:
        r = requests.get(f"{API_BASE}/stats", timeout=5)
        print(f"  Status: {r.status_code}")
        print(f"  Response: {r.json()}")
        return r.status_code == 200
    except Exception as e:
        print(f"  FAILED: {e}")
        return False

def test_start_processing():
    """Test starting video processing"""
    print(f"\n[TEST] Start processing with video: {TEST_VIDEO}")
    
    # Check if video exists
    if not os.path.exists(TEST_VIDEO):
        print(f"  ERROR: Video file does not exist: {TEST_VIDEO}")
        return False
    
    try:
        r = requests.post(
            f"{API_BASE}/start",
            json={"video_path": TEST_VIDEO},
            timeout=10
        )
        print(f"  Status: {r.status_code}")
        print(f"  Response: {r.json()}")
        return r.status_code == 200
    except Exception as e:
        print(f"  FAILED: {e}")
        return False

def test_stats_after_start():
    """Test if stats update after starting"""
    print("\n[TEST] Stats after start...")
    time.sleep(2)  # Wait for processing to begin
    try:
        r = requests.get(f"{API_BASE}/stats", timeout=5)
        data = r.json()
        print(f"  Status: {data.get('status')}")
        print(f"  FPS: {data.get('fps')}")
        print(f"  Frame: {data.get('frame_idx')}")
        return data.get('status') == 'running'
    except Exception as e:
        print(f"  FAILED: {e}")
        return False

def test_feed_stream():
    """Test if MJPEG stream has content"""
    print("\n[TEST] Video feed stream...")
    try:
        r = requests.get(f"{API_BASE}/feed", stream=True, timeout=5)
        print(f"  Status: {r.status_code}")
        print(f"  Content-Type: {r.headers.get('content-type')}")
        
        # Read first chunk
        chunk_count = 0
        for chunk in r.iter_content(chunk_size=10000):
            if chunk:
                chunk_count += 1
                print(f"  Received chunk {chunk_count}: {len(chunk)} bytes")
                if chunk_count >= 3:
                    break
        
        r.close()
        return chunk_count > 0
    except Exception as e:
        print(f"  FAILED: {e}")
        return False

def test_stop():
    """Test stopping processing"""
    print("\n[TEST] Stop processing...")
    try:
        r = requests.post(f"{API_BASE}/stop", timeout=5)
        print(f"  Status: {r.status_code}")
        return r.status_code == 200
    except Exception as e:
        print(f"  FAILED: {e}")
        return False

if __name__ == "__main__":
    print("="*60)
    print("BACKEND INTEGRATION TEST")
    print("="*60)
    
    results = {
        "health": test_health(),
        "start": test_start_processing(),
        "stats_running": test_stats_after_start(),
        "feed": test_feed_stream(),
        "stop": test_stop()
    }
    
    print("\n" + "="*60)
    print("RESULTS:")
    print("="*60)
    for name, passed in results.items():
        status = "PASS" if passed else "FAIL"
        print(f"  {name}: {status}")
    
    if all(results.values()):
        print("\nALL TESTS PASSED!")
    else:
        print("\nSOME TESTS FAILED!")
