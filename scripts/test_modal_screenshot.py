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
user_data = r"C:\Users\user\Desktop\devstart brige\chrome_test_profile_role"

async def main():
    proc = subprocess.Popen([
        chrome_path,
        "--headless=new",
        "--remote-debugging-port=9223",
        f"--user-data-dir={user_data}",
        "--window-size=1440,900",
        "http://127.0.0.1:6678/"
    ])

    time.sleep(2)

    try:
        req = urllib.request.urlopen("http://127.0.0.1:9223/json")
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

            await send_cmd("Page.enable")
            await send_cmd("Runtime.enable")
            await asyncio.sleep(1)

            # Open modal and show Role step
            await send_cmd("Runtime.evaluate", {
                "expression": """
                    openAuthModal();
                    document.getElementById('auth-step-phone').style.display = 'none';
                    document.getElementById('auth-step-role').style.display = 'block';
                """
            })
            await asyncio.sleep(0.5)

            # Capture screenshot
            res = await send_cmd("Page.captureScreenshot")
            out_file = os.path.join(artifact_dir, "live_role_modal_fullscreen.png")
            with open(out_file, "wb") as f:
                f.write(base64.b64decode(res["data"]))
            print("Successfully captured live_role_modal_fullscreen.png!")

            # Also capture Onboarding Step 1
            await send_cmd("Runtime.evaluate", {
                "expression": "openStartupOnboardingModal();"
            })
            await asyncio.sleep(0.5)

            res2 = await send_cmd("Page.captureScreenshot")
            out_file2 = os.path.join(artifact_dir, "live_onboard_step1_fullscreen.png")
            with open(out_file2, "wb") as f:
                f.write(base64.b64decode(res2["data"]))
            print("Successfully captured live_onboard_step1_fullscreen.png!")

    finally:
        proc.terminate()

if __name__ == "__main__":
    asyncio.run(main())
