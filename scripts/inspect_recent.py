import json

path = r"C:\Users\user\.gemini\antigravity\brain\7637755f-3a76-45dd-a1db-c061add78c97\.system_generated\logs\transcript.jsonl"
with open(path, "r", encoding="utf-8") as f:
    lines = f.readlines()
    for i in range(max(0, len(lines)-30), len(lines)):
        data = json.loads(lines[i])
        print(f"Index {i} | Type: {data.get('type')} | Content len: {len(data.get('content', ''))} | Tools: {[tc.get('function', {}).get('name') for tc in data.get('tool_calls', [])]}")
        if data.get('content') and len(data.get('content')) < 300:
            print("  Content:", data.get('content'))
