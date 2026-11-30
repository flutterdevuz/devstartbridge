import json

path = r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.system_generated\logs\transcript_full.jsonl"
with open(path, "r", encoding="utf-8") as f:
    for i, line in enumerate(f):
        if i in (3556, 3558, 3560, 3562, 3566, 3582):
            data = json.loads(line)
            t = data.get("thinking", "")
            if "media_1793288661191" in t or "media_1793288642427" in t or "361" in t:
                print(f"Line {i}:", t[:1000])
