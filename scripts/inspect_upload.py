import json

path = r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.system_generated\logs\transcript.jsonl"
with open(path, "r", encoding="utf-8") as f:
    for i, line in enumerate(f):
        data = json.loads(line)
        s = json.dumps(data)
        if "media_1793288661191_ddab4387" in s or "media_1793288642427_431677c9" in s:
            print(f"Line {i}: Type: {data.get('type')}")
            print("Content:", data.get("content", "")[:400])
