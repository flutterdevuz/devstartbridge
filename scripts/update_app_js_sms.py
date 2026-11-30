with open('web/app.js', 'r', encoding='utf-8') as f:
    content = f.read()

# Function to inject
autofill_fn = """
window._currentOtpCode = '5555';

function autoFillOtpCode(customCode) {
  const code = (customCode || window._currentOtpCode || '5555').toString().trim();
  const digits = code.split('');
  for (let i = 1; i <= 4; i++) {
    const el = document.getElementById('otp-' + i);
    if (el) el.value = digits[i - 1] || '';
  }
  const btn = document.getElementById('btn-otp-submit');
  if (btn) btn.focus();
}

function showSiteSmsNotification(code) {
  window._currentOtpCode = code;
  const siteCode = document.getElementById('site-sms-code-val');
  if (siteCode) siteCode.textContent = code;
  const siteBadge = document.getElementById('site-sms-badge');
  if (siteBadge) siteBadge.style.display = 'flex';

  const pushCode = document.getElementById('push-code-val');
  if (pushCode) pushCode.textContent = code;
  const pushBox = document.getElementById('phone-push-notification');
  if (pushBox) {
    pushBox.style.display = 'flex';
    clearTimeout(window._pushTimer);
    window._pushTimer = setTimeout(() => {
      pushBox.style.display = 'none';
    }, 12000);
  }
}
"""

# In sendPhoneCode:
old_ok_block = """      const targetText = document.getElementById('target-phone-text');

      if (targetText) {

        targetText.textContent = rawPhone;

      }



      const box1 = document.getElementById('otp-1');

      if (box1) setTimeout(() => box1.focus(), 150);"""

new_ok_block = """      const targetText = document.getElementById('target-phone-text');

      if (targetText) {

        targetText.textContent = rawPhone;

      }

      showSiteSmsNotification(data.test_code || '5555');

      const box1 = document.getElementById('otp-1');

      if (box1) setTimeout(() => box1.focus(), 150);"""

norm = content.replace('\r\n', '\n')
old_ok_block_norm = old_ok_block.replace('\r\n', '\n')
new_ok_block_norm = new_ok_block.replace('\r\n', '\n')

if old_ok_block_norm in norm:
    norm = norm.replace(old_ok_block_norm, new_ok_block_norm)
    # prepend autofill_fn before sendPhoneCode
    norm = norm.replace('async function sendPhoneCode()', autofill_fn + '\nasync function sendPhoneCode()')
    with open('web/app.js', 'w', encoding='utf-8', newline='\r\n') as f:
        f.write(norm.replace('\n', '\r\n'))
    print("Successfully added SMS push notification and autoFillOtpCode to web/app.js!")
else:
    print("Could not find old_ok_block in web/app.js")
