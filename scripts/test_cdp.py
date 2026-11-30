import subprocess
import time
import json
import urllib.request
import asyncio
import os

# Start Chrome in remote debugging mode
chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
user_data = r"C:\Users\user\Desktop\devstart brige\chrome_test_profile"

proc = subprocess.Popen([
    chrome_path,
    "--headless=new",
    "--remote-debugging-port=9222",
    f"--user-data-dir={user_data}",
    "--window-size=1440,900",
    "http://127.0.0.1:6678/"
])

time.sleep(2)

try:
    # Query targets
    req = urllib.request.urlopen("http://127.0.0.1:9222/json")
    targets = json.loads(req.read().decode())
    target = targets[0]
    ws_url = target['webSocketDebuggerUrl']
    print("Connected to target:", ws_url)
    
    # We can use simple websocket client or python websockets library if installed
except Exception as e:
    print("Error:", e)
finally:
    proc.terminate()
