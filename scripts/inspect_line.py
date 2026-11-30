import json

path = r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.system_generated\logs\transcript_full.jsonl"
with open(path, "r", encoding="utf-8") as f:
    for i, line in enumerate(f):
        if i == 3556:
            data = json.loads(line)
            print("Line 3556 thinking snippet:")
            print(data.get("thinking", "")[:2000])
            break
