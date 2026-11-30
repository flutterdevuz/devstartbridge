import os

app_path = os.path.join('web', 'app.js')
with open(app_path, 'r', encoding='utf-8') as f:
    app_js = f.read()

# Make sure openAuthModal resets steps and shows right column
old_reset = '''  document.getElementById('auth-step-phone').style.display = 'block';
  document.getElementById('auth-step-verify').style.display = 'none';
  document.getElementById('auth-step-role').style.display = 'none';
  document.getElementById('auth-step-success').style.display = 'none';'''

new_reset = '''  document.getElementById('auth-step-phone').style.display = 'block';
  document.getElementById('auth-step-verify').style.display = 'none';
  document.getElementById('auth-step-role').style.display = 'none';
  document.getElementById('auth-step-success').style.display = 'none';
  const _s1 = document.getElementById('startup-onboard-step1'); if (_s1) _s1.style.display = 'none';
  const _s2 = document.getElementById('startup-onboard-step2'); if (_s2) _s2.style.display = 'none';
  const _s3 = document.getElementById('startup-onboard-step3'); if (_s3) _s3.style.display = 'none';
  const _s4 = document.getElementById('startup-onboard-step4'); if (_s4) _s4.style.display = 'none';
  const _rightCol = document.querySelector('.auth-modal-right'); if (_rightCol) _rightCol.style.display = 'flex';
  const _t1 = document.getElementById('fs-step-text-1'); if (_t1) _t1.textContent = 'Kirish / Rol';
  const _t2 = document.getElementById('fs-step-text-2'); if (_t2) _t2.textContent = 'Startup haqida';
  updateFullscreenStepNav(1);'''

# Replace variations in app.js
idx = app_js.find("document.getElementById('auth-step-phone').style.display = 'block';")
if idx != -1:
    idx_end = app_js.find("document.getElementById('auth-step-success').style.display = 'none';", idx)
    if idx_end != -1:
        end_part = idx_end + len("document.getElementById('auth-step-success').style.display = 'none';")
        app_js = app_js[:idx] + new_reset + app_js[end_part:]
        print('openAuthModal reset updated!')

with open(app_path, 'w', encoding='utf-8') as f:
    f.write(app_js)

print('app.js updated successfully!')
