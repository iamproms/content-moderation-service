import httpx
import sys
import os
import asyncio

async def test_image(file_path):
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return

    print(f"📤 Uploading {file_path} to Gatekeeper...")
    
    url = "http://localhost:8000/v1/moderate/file"
    
    try:
        async with httpx.AsyncClient() as client:
            files = {'file': open(file_path, 'rb')}
            # Optional: Add text context
            # data = {'text': 'Check this image'} 
            
            response = await client.post(url, files=files)
            
            if response.status_code == 200:
                print("✅ Result:")
                print(response.json())
            else:
                print(f"❌ Error {response.status_code}: {response.text}")
                
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        print("Ensure the server is running: 'uvicorn app.main:app --port 8000'")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scripts/test_local_image.py <path_to_image>")
        sys.exit(1)
        
    asyncio.run(test_image(sys.argv[1]))
