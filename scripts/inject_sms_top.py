with open('web/app.js', 'r', encoding='utf-8') as f:
    code = f.read()

# Define functions right at the top
top_code = """
window._currentOtpCode = '5555';

function autoFillOtpCode(customCode) {
  const c = (customCode || window._currentOtpCode || '5555').toString().trim();
  const digits = c.split('');
  for (let i = 1; i <= 4; i++) {
    const el = document.getElementById('otp-' + i);
    if (el) el.value = digits[i - 1] || '';
  }
}

function showSiteSmsNotification(code) {
  const c = (code || '5555').toString().trim();
  window._currentOtpCode = c;

  const siteCode = document.getElementById('site-sms-code-val');
  if (siteCode) siteCode.textContent = c;
  const siteBadge = document.getElementById('site-sms-badge');
  if (siteBadge) siteBadge.style.display = 'flex';

  const pushCode = document.getElementById('push-code-val');
  if (pushCode) pushCode.textContent = c;
  const pushBox = document.getElementById('phone-push-notification');
  if (pushBox) {
    pushBox.style.display = 'flex';
  }

  // Also auto-fill inputs immediately so user sees it right away!
  autoFillOtpCode(c);
}
"""

# Ensure it is at the very top of web/app.js
if 'function showSiteSmsNotification' not in code:
    code = top_code + "\n" + code
else:
    # Replace existing definition
    import re
    code = re.sub(r'window\._currentOtpCode[\s\S]*?function showSiteSmsNotification[\s\S]*?\}\s*\}', top_code, code)

with open('web/app.js', 'w', encoding='utf-8') as f:
    f.write(code)

print("Updated web/app.js successfully!")
