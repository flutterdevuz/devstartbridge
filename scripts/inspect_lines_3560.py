import json

path = r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.system_generated\logs\transcript_full.jsonl"
with open(path, "r", encoding="utf-8") as f:
    for i, line in enumerate(f):
        if 3557 <= i <= 3585:
            data = json.loads(line)
            print(f"Index {i} | Type: {data.get('type')}")
            if data.get('content'):
                print("Content:", data.get('content')[:300])
            if data.get('thinking'):
                print("Thinking:", data.get('thinking')[:300])
