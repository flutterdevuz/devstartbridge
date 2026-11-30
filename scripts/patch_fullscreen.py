import os

file_path = os.path.join('web', 'index.html')
with open(file_path, 'r', encoding='utf-8') as f:
    c = f.read()

# 1. Insert header
header_html = '''
      <!-- FULLSCREEN TOP NAVIGATION HEADER (DevStartBridge, Step Tracker, Close Button) -->
      <div id="onboard-fullscreen-header" class="onboard-fullscreen-header" style="display:none;">
        <div class="onboard-fs-brand">
          <svg width="32" height="32" viewBox="0 0 36 36" fill="none">
            <rect width="36" height="36" rx="10" fill="url(#brandGradHeader)"/>
            <path d="M10 18L15 23L26 12" stroke="#ffffff" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
            <defs>
              <linearGradient id="brandGradHeader" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stop-color="#38bdf8"/>
                <stop offset="100%" stop-color="#0284c7"/>
              </linearGradient>
            </defs>
          </svg>
          <span>DevStartBridge</span>
        </div>
        <div class="onboard-fs-steps">
          <div class="onboard-fs-step-item active" id="fs-step-nav-1" onclick="goToStartupStep(1)">
            <span class="onboard-fs-step-num">1</span>
            <span class="onboard-fs-step-text">Startup haqida</span>
          </div>
          <div class="onboard-fs-step-line"></div>
          <div class="onboard-fs-step-item" id="fs-step-nav-2" onclick="goToStartupStep(2)">
            <span class="onboard-fs-step-num">2</span>
            <span class="onboard-fs-step-text">Auditoriya va bosqich</span>
          </div>
          <div class="onboard-fs-step-line"></div>
          <div class="onboard-fs-step-item" id="fs-step-nav-3" onclick="goToStartupStep(3)">
            <span class="onboard-fs-step-num">3</span>
            <span class="onboard-fs-step-text">AI tahlil</span>
          </div>
          <div class="onboard-fs-step-line"></div>
          <div class="onboard-fs-step-item" id="fs-step-nav-4" onclick="goToStartupStep(4)">
            <span class="onboard-fs-step-num">4</span>
            <span class="onboard-fs-step-text">Tahlil natijasi</span>
          </div>
        </div>
        <button type="button" class="onboard-fs-close-btn" onclick="closeAuthModal()" title="Onboardingdan chiqish">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
          <span>Chiqish</span>
        </button>
      </div>
'''
target1 = '<button class="auth-modal-close" onclick="closeAuthModal()">&times;</button>'
if target1 in c and 'onboard-fullscreen-header' not in c:
    c = c.replace(target1, target1 + '\n' + header_html, 1)
    print('Header inserted successfully')

# 2. Add class onboard-step-card
c = c.replace('<div id="startup-onboard-step1" style="display:none;">', '<div id="startup-onboard-step1" class="onboard-step-card" style="display:none;">')
c = c.replace('<div id="startup-onboard-step2" style="display:none;">', '<div id="startup-onboard-step2" class="onboard-step-card" style="display:none;">')
c = c.replace('<div id="startup-onboard-step3" style="display:none; text-align:left; padding: 10px 0;">', '<div id="startup-onboard-step3" class="onboard-step-card" style="display:none; text-align:left; padding: 10px 0;">')
c = c.replace('<div id="startup-onboard-step4" style="display:none;">', '<div id="startup-onboard-step4" class="onboard-step-card" style="display:none;">')
print('Classes added')

# 3. Add AI checklist in step 3
checklist_html = '''
              <div class="ai-checklist-items" style="margin-top: 24px; display: flex; flex-direction: column; gap: 12px;">
                <div class="ai-checklist-item" id="ai-check-1" style="display: flex; align-items: center; gap: 10px; font-size: 14.5px; color: #0284c7; font-weight: 600;">
                  <span id="ai-check-icon-1" style="font-size: 18px;">🔹</span> <span>G'oya unikaligi va mohiyati tekshirilmoqda</span>
                </div>
                <div class="ai-checklist-item" id="ai-check-2" style="display: flex; align-items: center; gap: 10px; font-size: 14.5px; color: #64748b;">
                  <span id="ai-check-icon-2" style="font-size: 18px;">⏳</span> <span>Bozor ehtiyoji va auditoriya ko'lami tahlil qilinmoqda</span>
                </div>
                <div class="ai-checklist-item" id="ai-check-3" style="display: flex; align-items: center; gap: 10px; font-size: 14.5px; color: #64748b;">
                  <span id="ai-check-icon-3" style="font-size: 18px;">⏳</span> <span>Texnik amalga oshirish imkoniyatlari baholanmoqda</span>
                </div>
                <div class="ai-checklist-item" id="ai-check-4" style="display: flex; align-items: center; gap: 10px; font-size: 14.5px; color: #64748b;">
                  <span id="ai-check-icon-4" style="font-size: 18px;">⏳</span> <span>Kerakli jamoa tarkibi va mos mutaxassislar saralanmoqda</span>
                </div>
              </div>
'''
p_text = "Loyiha haqidagi berilgan ma'lumotlarni tahlil qilib sizga mos tavsiyalarni taqdim etadi"
idx = c.find(p_text)
if idx != -1 and 'ai-checklist-items' not in c:
    end_p = c.find('</p>', idx) + 4
    c = c[:end_p] + '\n' + checklist_html + c[end_p:]
    print('Checklist added')

# 4. Push close button
btn_target = '<button type="button" class="push-action-btn" onclick="autoFillOtpCode(); event.stopPropagation();">Kiritish</button>'
btn_replacement = '<button type="button" class="push-action-btn" onclick="autoFillOtpCode(); event.stopPropagation();">Kiritish</button>\n    <button type="button" class="push-close-btn" title="Yopish" onclick="document.getElementById(\'phone-push-notification\').style.display=\'none\'; event.stopPropagation();">&times;</button>'
if btn_target in c and 'push-close-btn' not in c:
    c = c.replace(btn_target, btn_replacement, 1)
    print('Push close button added')

# 5. Version bump
c = c.replace('src="app.js?v=3.0"', 'src="app.js?v=3.5"')
c = c.replace('src="app.js?v=3.1"', 'src="app.js?v=3.5"')
print('Version bumped to 3.5')

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(c)

print('Patch applied successfully!')
