# Update web/app.js
with open('web/app.js', 'r', encoding='utf-8') as f:
    app_js = f.read()

import re
old_fn = r'function getAppApiBase\(\)\s*\{[\s\S]*?return \'http://127\.0\.0\.1:8000\';\s*\}'
new_fn = """function getAppApiBase() {
  const loc = window.location;
  if (loc && loc.protocol && loc.protocol.startsWith('http')) {
    return '';
  }
  return 'http://127.0.0.1:6678';
}"""

app_js = re.sub(old_fn, new_fn, app_js, count=1)

with open('web/app.js', 'w', encoding='utf-8') as f:
    f.write(app_js)
print("Updated web/app.js getAppApiBase!")

# Update web/admin.js
with open('web/admin.js', 'r', encoding='utf-8') as f:
    admin_js = f.read()

admin_js = re.sub(old_fn, new_fn, admin_js, count=1)
# Also replace any http://127.0.0.1:8000 with http://127.0.0.1:6678 in admin.js
admin_js = admin_js.replace('http://127.0.0.1:8000', 'http://127.0.0.1:6678')

with open('web/admin.js', 'w', encoding='utf-8') as f:
    f.write(admin_js)
print("Updated web/admin.js getAppApiBase!")
