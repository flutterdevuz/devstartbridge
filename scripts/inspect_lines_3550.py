import json

path = r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.system_generated\logs\transcript_full.jsonl"
with open(path, "r", encoding="utf-8") as f:
    for i, line in enumerate(f):
        if i in (3551, 3552, 3553, 3554, 3555, 3556, 3557):
            data = json.loads(line)
            print(f"Index {i} | Type: {data.get('type')}")
            if data.get('content'):
                print("Content:", data.get('content')[:500])
            if data.get('thinking'):
                print("Thinking:", data.get('thinking')[:500])
