with open('web/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

import re
text = re.sub(
    r'if \(res\.ok\) \{\s*alert\([^)]+\);\s*\}',
    'if (res.ok) {\n      showSiteSmsNotification(data.test_code || "5555");\n    }',
    text
)

with open('web/app.js', 'w', encoding='utf-8') as f:
    f.write(text)
print("Updated resend in app.js!")
