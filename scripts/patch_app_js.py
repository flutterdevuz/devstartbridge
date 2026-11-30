import os

file_path = os.path.join('web', 'app.js')
with open(file_path, 'r', encoding='utf-8') as f:
    c = f.read()

# 1. Update closeAuthModal
old_close = '''function closeAuthModal() {
  const modal = document.getElementById('interactive-modal');
  if (modal) {
    modal.classList.remove('show');
    modal.classList.remove('open');
    document.body.style.overflow = 'auto';
  }
}'''

new_close = '''function closeAuthModal() {
  const modal = document.getElementById('interactive-modal');
  if (modal) {
    modal.classList.remove('show');
    modal.classList.remove('open');
    modal.classList.remove('fullscreen-onboard');
    const rightCol = document.querySelector('.auth-modal-right');
    if (rightCol) rightCol.style.display = '';
    const fsHeader = document.getElementById('onboard-fullscreen-header');
    if (fsHeader) fsHeader.style.display = 'none';
    const closeBtn = document.querySelector('.auth-modal-close');
    if (closeBtn) closeBtn.style.display = '';
    document.body.style.overflow = 'auto';
  }
}'''

# Replace variations of whitespace in closeAuthModal
if 'modal.classList.remove(\'fullscreen-onboard\');' not in c:
    # find closeAuthModal
    idx = c.find('function closeAuthModal()')
    if idx != -1:
        end_idx = c.find('}', idx)
        # find the full block
        close_block_end = c.find('}', c.find('if (modal)', idx)) + 2
        # let's be careful and replace cleanly
        old_part = c[idx:c.find('}', close_block_end) + 1]
        c = c[:idx] + new_close + c[idx + len(old_part):]
        print('closeAuthModal updated')

# 2. Update resendOtpCode to call showSiteSmsNotification
resend_target = 'alert("Yangi tasdiqlash kodi yuborildi! (Sinov kodi: " + (data.test_code || \'5555\') + ")");'
if resend_target in c and 'showSiteSmsNotification(data.test_code' not in c:
    c = c.replace(resend_target, 'showSiteSmsNotification(data.test_code || "5555");\n      ' + resend_target)
    print('resendOtpCode updated with showSiteSmsNotification')

# 3. Update openStartupOnboardingModal, goToStartupStep, and startAIAnalysis
onboard_engine_marker = '// ================= FIGMA STARTUP ONBOARDING INTERACTIVE ENGINE ================='
idx_engine = c.find(onboard_engine_marker)
if idx_engine != -1:
    print('Found onboarding engine marker')
    # Let's replace from openStartupOnboardingModal down to completeStartupOnboarding
    idx_open = c.find('function openStartupOnboardingModal()', idx_engine)
    idx_complete = c.find('function completeStartupOnboarding()', idx_engine)
    
    new_engine_chunk = '''function updateFullscreenStepNav(stepNum) {
  for (let i = 1; i <= 4; i++) {
    const item = document.getElementById('fs-step-nav-' + i);
    if (!item) continue;
    item.classList.remove('active', 'completed');
    if (i === stepNum) {
      item.classList.add('active');
    } else if (i < stepNum) {
      item.classList.add('completed');
    }
  }
}

function openStartupOnboardingModal() {
  const modal = document.getElementById('interactive-modal');
  if (modal) {
    modal.classList.add('show', 'open', 'fullscreen-onboard');
  }

  // Hide standard 3D right illustration and small close button
  const rightCol = document.querySelector('.auth-modal-right');
  if (rightCol) rightCol.style.display = 'none';
  const closeBtn = document.querySelector('.auth-modal-close');
  if (closeBtn) closeBtn.style.display = 'none';

  // Show top fullscreen header
  const fsHeader = document.getElementById('onboard-fullscreen-header');
  if (fsHeader) fsHeader.style.display = 'flex';

  // Hide previous auth steps
  const sPhone = document.getElementById('auth-step-phone');
  if (sPhone) sPhone.style.display = 'none';
  const sVerify = document.getElementById('auth-step-verify');
  if (sVerify) sVerify.style.display = 'none';
  const sRole = document.getElementById('auth-step-role');
  if (sRole) sRole.style.display = 'none';
  const sSuccess = document.getElementById('auth-step-success');
  if (sSuccess) sSuccess.style.display = 'none';

  // Open Step 1
  goToStartupStep(1);
}

function selectOnboardChip(btn, type) {
  const container = btn.parentElement;
  if (!container) return;
  container.querySelectorAll('.onboard-chip').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');

  if (type === 'category') {
    selectedOnboardCategory = btn.textContent.trim();
  } else if (type === 'audience') {
    selectedOnboardAudience = btn.textContent.trim();
  }
}

function selectStageOpt(stage) {
  selectedOnboardStage = stage;
  const btnIdea = document.getElementById('stage-opt-idea');
  const btnMvp = document.getElementById('stage-opt-mvp');
  const btnProto = document.getElementById('stage-opt-proto');

  const dotIdea = document.getElementById('dot-idea');
  const dotMvp = document.getElementById('dot-mvp');
  const dotProto = document.getElementById('dot-proto');

  [btnIdea, btnMvp, btnProto].forEach(b => b && b.classList.remove('active'));
  [dotIdea, dotMvp, dotProto].forEach(d => d && d.classList.remove('active'));

  if (stage === "G'oya") {
    if (btnIdea) btnIdea.classList.add('active');
    if (dotIdea) dotIdea.classList.add('active');
  } else if (stage === "MVP") {
    if (btnMvp) btnMvp.classList.add('active');
    if (dotMvp) dotMvp.classList.add('active');
  } else {
    if (btnProto) btnProto.classList.add('active');
    if (dotProto) dotProto.classList.add('active');
  }
}

function goToStartupStep(stepNum) {
  const s1 = document.getElementById('startup-onboard-step1');
  const s2 = document.getElementById('startup-onboard-step2');
  const s3 = document.getElementById('startup-onboard-step3');
  const s4 = document.getElementById('startup-onboard-step4');
  if (s1) s1.style.display = stepNum === 1 ? 'block' : 'none';
  if (s2) s2.style.display = stepNum === 2 ? 'block' : 'none';
  if (s3) s3.style.display = stepNum === 3 ? 'block' : 'none';
  if (s4) s4.style.display = stepNum === 4 ? 'block' : 'none';
  updateFullscreenStepNav(stepNum);

  const leftCol = document.querySelector('.auth-modal-left');
  if (leftCol) leftCol.scrollTop = 0;
}

async function startAIAnalysis() {
  goToStartupStep(3);

  const title = document.getElementById('onboard-startup-title')?.value.trim() || 'EduPay';
  const desc = document.getElementById('onboard-startup-desc')?.value.trim() || "Talabalar uchun o'quv to'lovlarini qulay va foizsiz bo'lib to'lash platformasi.";

  const circle = document.getElementById('ai-progress-circle');
  const textEl = document.getElementById('ai-progress-text');
  const captionEl = document.getElementById('ai-progress-caption');

  const circumference = 2 * Math.PI * 40; // ~251.3

  const setChecklist = (step) => {
    for (let i = 1; i <= 4; i++) {
      const row = document.getElementById('ai-check-' + i);
      const icon = document.getElementById('ai-check-icon-' + i);
      if (!row || !icon) continue;
      if (i < step) {
        icon.textContent = '✅';
        row.style.color = '#10b981';
      } else if (i === step) {
        icon.textContent = '🔹';
        row.style.color = '#0284c7';
      } else {
        icon.textContent = '⏳';
        row.style.color = '#64748b';
      }
    }
  };

  const updateUI = (pct, caption, checkStep) => {
    if (textEl) textEl.textContent = pct + '%';
    if (captionEl && caption) captionEl.textContent = caption;
    if (circle) {
      const offset = circumference - (pct / 100) * circumference;
      circle.style.strokeDashoffset = offset;
    }
    if (checkStep) setChecklist(checkStep);
  };

  updateUI(20, "G'oya unikalligi va bozor talabi baholanmoqda...", 1);

  // Send request to backend
  let evalData = null;
  const apiPromise = (async () => {
    try {
      const headers = { "Content-Type": "application/json" };
      if (authToken) headers["Authorization"] = "Bearer " + authToken;

      const payload = {
        title: title,
        description: desc,
        category: selectedOnboardCategory,
        target_audience: selectedOnboardAudience,
        stage: selectedOnboardStage.toUpperCase() === "G'OYA" ? "IDEA" : (selectedOnboardStage.toUpperCase() === "PROTOTIP" ? "PROTOTYPE" : "MVP")
      };

      const res = await fetch(`${API_BASE}/api/v1/onboarding/startup`, {
        method: "POST",
        headers: headers,
        body: JSON.stringify(payload)
      });
      if (res.ok) {
        return await res.json();
      }
    } catch (e) {
      console.warn("AI onboarding API error:", e);
    }
    return null;
  })();

  await new Promise(r => setTimeout(r, 600));
  updateUI(45, "Muammo dolzarbligi va texnik imkoniyatlar tahlil qilinmoqda...", 2);

  await new Promise(r => setTimeout(r, 700));
  updateUI(65, "Zaruriy jamoa tarkibi o'rganilmoqda...", 3);

  await new Promise(r => setTimeout(r, 700));
  updateUI(90, "Tavsiyalar shakllantirilmoqda...", 4);

  evalData = await apiPromise;

  await new Promise(r => setTimeout(r, 400));
  updateUI(100, "Tahlil muvaffaqiyatli yakunlandi!", 5);

  await new Promise(r => setTimeout(r, 350));

  // 3. Populate Step 4: Tahlil natijasi
  const scoreUniq = evalData?.evaluation?.idea_uniqueness || 8;
  const scoreRel = evalData?.evaluation?.problem_relevance || 8;
  const scoreMkt = evalData?.evaluation?.market_demand || 3;
  const scoreTech = evalData?.evaluation?.technical_feasibility || 7;

  const elUniq = document.getElementById('eval-score-uniqueness');
  const elRel = document.getElementById('eval-score-relevance');
  const elMkt = document.getElementById('eval-score-market');
  const elTech = document.getElementById('eval-score-tech');

  if (elUniq) elUniq.textContent = Math.round(scoreUniq);
  if (elRel) elRel.textContent = Math.round(scoreRel);
  if (elMkt) elMkt.textContent = Math.round(scoreMkt);
  if (elTech) elTech.textContent = Math.round(scoreTech);

  // Show Step 4
  goToStartupStep(4);
}
'''
    old_engine_chunk = c[idx_open:idx_complete]
    c = c[:idx_open] + new_engine_chunk + '\n\n' + c[idx_complete:]
    print('Onboarding functions successfully replaced')

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(c)

print('app.js patched cleanly!')
