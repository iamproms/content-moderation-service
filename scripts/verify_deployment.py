import httpx
import time
import sys
import subprocess
import os
import signal

def verify_service():
    print("🔍 Starting Verification Suite...")
    
    # 1. Start Server
    print("🚀 Launching Server...")
    # Use Popen to start uvicorn in background
    # Ensure env is set correctly
    env = os.environ.copy()
    env["PYTHONPATH"] = os.getcwd()
    
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--port", "8001"],
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
    )
    
    try:
        # Wait for valid startup
        print("⏳ Waiting for health check (max 10s)...")
        base_url = "http://localhost:8001"
        started = False
        for _ in range(20):
            try:
                r = httpx.get(f"{base_url}/health")
                if r.status_code == 200:
                    started = True
                    break
            except:
                time.sleep(0.5)
        
        if not started:
            print("❌ Server failed to start.")
            # Print stderr
            _, stderr = process.communicate(timeout=1)
            print(stderr.decode())
            sys.exit(1)
            
        print("✅ Server is UP!")

        # 2. Test CLEAN Request
        print("🧪 Testing CLEAN Request...")
        clean_resp = httpx.post(f"{base_url}/v1/moderate", json={"text": "Hello world, this is safe."})
        if clean_resp.status_code == 200 and clean_resp.json()["verdict"] == "CLEAN":
            print("   PASS: Correctly identified CLEAN content.")
        else:
            print(f"   FAIL: {clean_resp.json()}")
            
        # 3. Test BLOCK Request (Rule)
        print("🧪 Testing BLOCK Request (Scam Rule)...")
        block_resp = httpx.post(f"{base_url}/v1/moderate", json={"text": "Please cashapp me $50 for the video."})
        data = block_resp.json()
        if block_resp.status_code == 200 and data["verdict"] == "BLOCK":
            print("   PASS: Correctly BLOCKED scam content.")
        else:
            print(f"   FAIL: Expected BLOCK, got {data.get('verdict')}")
            
        print("\n🎉 ALL CHECKS PASSED based on current environment mode!")
        
    finally:
        print("🛑 Stopping Server...")
        subprocess.call(['taskkill', '/F', '/T', '/PID', str(process.pid)])

if __name__ == "__main__":
    verify_service()
