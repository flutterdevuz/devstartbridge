import subprocess
import time
import json
import urllib.request
import asyncio
import os
import base64
import websockets

artifact_dir = r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97"
chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
user_data = r"C:\Users\user\Desktop\devstart brige\chrome_test_profile"

async def main():
    proc = subprocess.Popen([
        chrome_path,
        "--headless=new",
        "--remote-debugging-port=9222",
        f"--user-data-dir={user_data}",
        "--window-size=1440,900",
        "http://127.0.0.1:6678/"
    ])

    time.sleep(2.5)

    try:
        req = urllib.request.urlopen("http://127.0.0.1:9222/json")
        targets = json.loads(req.read().decode())
        target = targets[0]
        ws_url = target['webSocketDebuggerUrl']
        print("Connected to CDP:", ws_url)

        async with websockets.connect(ws_url) as ws:
            msg_id = 1
            
            async def send_cmd(method, params=None):
                nonlocal msg_id
                cid = msg_id
                msg_id += 1
                await ws.send(json.dumps({"id": cid, "method": method, "params": params or {}}))
                while True:
                    resp = json.loads(await ws.recv())
                    if resp.get("id") == cid:
                        return resp.get("result", {})

            # Enable Page and Runtime
            await send_cmd("Page.enable")
            await send_cmd("Runtime.enable")

            # Wait 1s for load
            await asyncio.sleep(1)

            # Test 1: SMS notification
            await send_cmd("Runtime.evaluate", {"expression": "showSiteSmsNotification('3154');"})
            await asyncio.sleep(0.5)
            res = await send_cmd("Page.captureScreenshot")
            with open(os.path.join(artifact_dir, "live_sms_notification.png"), "wb") as f:
                f.write(base64.b64decode(res["data"]))
            print("Saved live_sms_notification.png")

            # Test 2: Fullscreen Step 1
            await send_cmd("Runtime.evaluate", {"expression": "openStartupOnboardingModal();"})
            await asyncio.sleep(0.5)
            res = await send_cmd("Page.captureScreenshot")
            with open(os.path.join(artifact_dir, "live_onboard_step1_fullscreen.png"), "wb") as f:
                f.write(base64.b64decode(res["data"]))
            print("Saved live_onboard_step1_fullscreen.png")

            # Test 3: Fullscreen Step 2
            await send_cmd("Runtime.evaluate", {"expression": "goToStartupStep(2);"})
            await asyncio.sleep(0.5)
            res = await send_cmd("Page.captureScreenshot")
            with open(os.path.join(artifact_dir, "live_onboard_step2_fullscreen.png"), "wb") as f:
                f.write(base64.b64decode(res["data"]))
            print("Saved live_onboard_step2_fullscreen.png")

            # Test 4: Fullscreen Step 3
            await send_cmd("Runtime.evaluate", {"expression": "goToStartupStep(3);"})
            await asyncio.sleep(0.5)
            res = await send_cmd("Page.captureScreenshot")
            with open(os.path.join(artifact_dir, "live_onboard_step3_fullscreen.png"), "wb") as f:
                f.write(base64.b64decode(res["data"]))
            print("Saved live_onboard_step3_fullscreen.png")

            # Test 5: Fullscreen Step 4
            await send_cmd("Runtime.evaluate", {"expression": "goToStartupStep(4);"})
            await asyncio.sleep(0.5)
            res = await send_cmd("Page.captureScreenshot")
            with open(os.path.join(artifact_dir, "live_onboard_step4_fullscreen.png"), "wb") as f:
                f.write(base64.b64decode(res["data"]))
            print("Saved live_onboard_step4_fullscreen.png")

    finally:
        proc.terminate()

if __name__ == "__main__":
    asyncio.run(main())
