with open('web/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

target = """        <!-- STEP 2: 4-DIGIT OTP VERIFICATION (FIGMA SKRINSHOT 2) -->
        <div id="auth-step-verify" style="display:none;">
          <h3 class="auth-modal-title">Sizga xabar yubordik. Kodni kiriting</h3>
          <p class="auth-modal-sub" id="otp-target-sub"><span id="target-phone-text">+998 91 234 57 89</span> raqamiga kod yuborildi</p>

          <div class="otp-boxes-container">"""

replacement = """        <!-- STEP 2: 4-DIGIT OTP VERIFICATION (FIGMA SKRINSHOT 2) -->
        <div id="auth-step-verify" style="display:none;">
          <h3 class="auth-modal-title">Sizga xabar yubordik. Kodni kiriting</h3>
          <p class="auth-modal-sub" id="otp-target-sub"><span id="target-phone-text">+998 91 234 57 89</span> raqamiga kod yuborildi</p>

          <!-- Saytning o'zida keluvchi SMS xabar bloki -->
          <div id="site-sms-badge" style="display:none; margin: 10px 0 16px; padding: 10px 14px; background: #e0f2fe; border: 1px solid #7dd3fc; border-radius: 12px; font-size: 13.5px; color: #0369a1; align-items: center; justify-content: space-between;">
            <span>💬 <strong>Tasdiqlash kodi:</strong> <span id="site-sms-code-val" style="font-weight: 800; font-size: 16px; letter-spacing: 2px; color: #0284c7;">5555</span></span>
            <button type="button" onclick="autoFillOtpCode()" style="background: #0284c7; color:#fff; border:none; padding:5px 12px; border-radius:8px; font-size:12px; font-weight:600; cursor:pointer;">Avto kiritish</button>
          </div>

          <div class="otp-boxes-container">"""

# Also add floating push notification before </body>
push_banner = """
  <!-- Saytga keluvchi suzuvchi SMS Push-bildirishnoma -->
  <div id="phone-push-notification" class="phone-push-notification" style="display:none;" onclick="autoFillOtpCode()">
    <div class="push-icon">💬</div>
    <div class="push-text">
      <div class="push-title">SMS • DevStartBridge <span class="push-time">Hozirgina</span></div>
      <div class="push-body">Tasdiqlash kodingiz: <b id="push-code-val">5555</b>. Bosib avto-kiritish mumkin.</div>
    </div>
    <button type="button" class="push-action-btn" onclick="autoFillOtpCode(); event.stopPropagation();">Kiritish</button>
  </div>
</body>"""

norm = content.replace('\r\n', '\n')
if target in norm:
    norm = norm.replace(target, replacement)
    norm = norm.replace('</body>', push_banner)
    with open('web/index.html', 'w', encoding='utf-8', newline='\r\n') as f:
        f.write(norm.replace('\n', '\r\n'))
    print("Successfully updated web/index.html with SMS banners!")
else:
    print("Target not found in web/index.html")
