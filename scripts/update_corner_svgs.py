import sqlite3

svg1 = '<svg viewBox="0 0 361 215" width="100%" height="100%" fill="currentColor" preserveAspectRatio="none"><circle cx="330" cy="24" r="28"/><path d="M 361 54 C 322 58 290 85 290 120 C 290 142 300 158 312 168 L 361 138 Z"/></svg>'
svg2 = '<svg viewBox="0 0 361 215" width="100%" height="100%" fill="currentColor" preserveAspectRatio="none"><path d="M 312 0 L 298 52 C 295 66 295 76 295 85 L 314 112 L 348 91 C 350 68 353 60 361 10 L 361 0 Z"/><path d="M 319 125 C 314 128 314 134 320 136 L 361 105 L 361 94 Z"/></svg>'
svg3 = '<svg viewBox="0 0 361 215" width="100%" height="100%" fill="currentColor" preserveAspectRatio="none"><path d="M 278 -14 Q 284 3 302 10 Q 284 17 278 34 Q 272 17 254 10 Q 272 3 278 -14 Z"/><path d="M 345 -28 Q 355 12 390 22 Q 355 32 345 72 Q 335 32 300 22 Q 335 12 345 -28 Z"/></svg>'

# 1. Update SQLite DB
import json
conn = sqlite3.connect('devstart_bridge.db')
c = conn.cursor()
c.execute("SELECT value FROM site_settings WHERE key = 'steps'")
row = c.fetchone()
if row:
    d = json.loads(row[0])
    d["step1_icon"] = svg1
    d["step2_icon"] = svg2
    d["step3_icon"] = svg3
    c.execute("UPDATE site_settings SET value = ? WHERE key = 'steps'", (json.dumps(d),))
    conn.commit()
    print("Updated db steps settings with exact corner-hugging SVGs!")
conn.close()

# 2. Update web/index.html
with open('web/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

import re
# Replace svg in step-box 1, 2, 3
# In step-box light-blue 1:
html = re.sub(
    r'(<div class="step-box light-blue">\s*<div class="step-watermark">\s*)<svg[^>]*>.*?</svg>',
    r'\g<1>' + svg1,
    html,
    count=1,
    flags=re.DOTALL
)

# In step-box light-blue 2:
# We need to replace the second one
parts = html.split('<!-- Qadam 02 -->')
if len(parts) == 2:
    part2 = re.sub(
        r'(<div class="step-box light-blue">\s*<div class="step-watermark">\s*)<svg[^>]*>.*?</svg>',
        r'\g<1>' + svg2,
        parts[1],
        count=1,
        flags=re.DOTALL
    )
    html = parts[0] + '<!-- Qadam 02 -->' + part2

# In step-box blue-gradient 3:
html = re.sub(
    r'(<div class="step-box blue-gradient">\s*<div class="step-watermark">\s*)<svg[^>]*>.*?</svg>',
    r'\g<1>' + svg3,
    html,
    count=1,
    flags=re.DOTALL
)

with open('web/index.html', 'w', encoding='utf-8') as f:
    f.write(html)
print("Updated web/index.html with exact corner SVGs!")

# 3. Update web/app.js
with open('web/app.js', 'r', encoding='utf-8') as f:
    app_js = f.read()

app_js = re.sub(
    r'const defaultSvg1 = \'.*?\';',
    f"const defaultSvg1 = '{svg1}';",
    app_js
)
app_js = re.sub(
    r'const defaultSvg2 = \'.*?\';',
    f"const defaultSvg2 = '{svg2}';",
    app_js
)
app_js = re.sub(
    r'const defaultSvg3 = \'.*?\';',
    f"const defaultSvg3 = '{svg3}';",
    app_js
)

with open('web/app.js', 'w', encoding='utf-8') as f:
    f.write(app_js)
print("Updated web/app.js with exact corner SVGs!")
