with open('web/app.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for j in range(2000, min(len(lines), 2060)):
    print(f"  {j+1}: {lines[j]}", end="")
