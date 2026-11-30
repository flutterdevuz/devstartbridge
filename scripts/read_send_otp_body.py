with open('web/app.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for j in range(1945, min(len(lines), 2000)):
    print(f"  {j+1}: {lines[j]}", end="")
