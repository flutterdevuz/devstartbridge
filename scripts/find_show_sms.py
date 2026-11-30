with open('web/app.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'function showSiteSmsNotification' in l or 'autoFillOtpCode' in l:
        print(f"Found at {i+1}:")
        for j in range(i, min(len(lines), i+30)):
            print(f"  {j+1}: {lines[j]}", end="")
        break
