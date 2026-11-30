with open('web/app.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'sendOtpCode' in l:
        print(f"Found sendOtpCode at {i+1}:")
        for j in range(i, min(len(lines), i+45)):
            print(f"  {j+1}: {lines[j]}", end="")
        break
