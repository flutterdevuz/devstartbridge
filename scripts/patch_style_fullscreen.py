import os

css_path = os.path.join('web', 'style.css')
with open(css_path, 'r', encoding='utf-8') as f:
    css = f.read()

fullscreen_css = '''
/* ==============================================================================
   DEVSTARTBRIDGE GLOBAL FULLSCREEN MODAL ARCHITECTURE (TO'LIQ EKRAN REJIMI)
   ============================================================================== */
.auth-modal-backdrop {
  position: fixed !important;
  inset: 0 !important;
  width: 100vw !important;
  height: 100vh !important;
  background: #f8fafc !important;
  backdrop-filter: none !important;
  -webkit-backdrop-filter: none !important;
  z-index: 999999 !important;
  display: none;
  overflow: hidden !important;
  padding: 0 !important;
  margin: 0 !important;
}

.auth-modal-backdrop.show,
.auth-modal-backdrop.open {
  display: flex !important;
  flex-direction: column !important;
}

.auth-modal-card {
  position: relative !important;
  background: #f8fafc !important;
  width: 100vw !important;
  max-width: 100vw !important;
  height: 100vh !important;
  min-height: 100vh !important;
  max-height: 100vh !important;
  border-radius: 0 !important;
  margin: 0 !important;
  padding: 0 !important;
  box-shadow: none !important;
  border: none !important;
  display: flex !important;
  flex-direction: column !important;
  overflow: hidden !important;
  animation: none !important;
}

.auth-modal-close {
  display: none !important;
}

/* Fullscreen Top Header */
.onboard-fullscreen-header {
  height: 72px !important;
  min-height: 72px !important;
  width: 100% !important;
  background: #ffffff !important;
  border-bottom: 1px solid #e2e8f0 !important;
  display: flex !important;
  align-items: center !important;
  justify-content: space-between !important;
  padding: 0 48px !important;
  box-sizing: border-box !important;
  box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04) !important;
  z-index: 100 !important;
  flex-shrink: 0 !important;
}

.onboard-fs-brand {
  display: flex;
  align-items: center;
  gap: 12px;
  font-family: var(--font-serif);
  font-weight: 800;
  font-size: 21px;
  color: #0b253e;
  letter-spacing: -0.3px;
}

.onboard-fs-steps {
  display: flex;
  align-items: center;
  gap: 14px;
}

.onboard-fs-step-item {
  display: flex;
  align-items: center;
  gap: 9px;
  font-size: 14px;
  font-weight: 600;
  color: #94a3b8;
  cursor: pointer;
  padding: 6px 14px;
  border-radius: 9999px;
  transition: all 0.2s ease;
}

.onboard-fs-step-item.active {
  color: #0284c7;
  font-weight: 700;
  background: #e0f2fe;
}

.onboard-fs-step-num {
  width: 26px;
  height: 26px;
  border-radius: 50%;
  background: #e2e8f0;
  color: #64748b;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 800;
}

.onboard-fs-step-item.active .onboard-fs-step-num {
  background: #0284c7;
  color: #ffffff;
  box-shadow: 0 0 0 3px rgba(2, 132, 199, 0.25);
}

.onboard-fs-step-item.completed .onboard-fs-step-num {
  background: #10b981;
  color: #ffffff;
}

.onboard-fs-step-line {
  width: 28px;
  height: 2px;
  background: #cbd5e1;
  border-radius: 2px;
}

.onboard-fs-close-btn {
  background: #f8fafc;
  border: 1.5px solid #e2e8f0;
  border-radius: 12px;
  padding: 8px 20px;
  font-size: 14px;
  font-weight: 700;
  color: #475569;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: all 0.2s ease;
}

.onboard-fs-close-btn:hover {
  background: #fee2e2;
  border-color: #fca5a5;
  color: #dc2626;
}

/* Fullscreen Scrollable Body Wrapper */
.auth-modal-body-wrapper {
  flex: 1 !important;
  width: 100% !important;
  height: calc(100vh - 72px) !important;
  overflow-y: auto !important;
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  padding: 36px 24px 60px !important;
  box-sizing: border-box !important;
  background: #f8fafc !important;
}

/* Big Grand Content Card */
.auth-modal-content-box {
  width: 100% !important;
  max-width: 1100px !important;
  background: #ffffff !important;
  border-radius: 28px !important;
  padding: 50px 60px !important;
  box-shadow: 0 16px 50px rgba(15, 23, 42, 0.08), 0 2px 8px rgba(15, 23, 42, 0.04) !important;
  border: 1px solid #e2e8f0 !important;
  box-sizing: border-box !important;
  display: flex !important;
  align-items: center !important;
  gap: 52px !important;
  margin: auto !important;
}

.auth-modal-left {
  flex: 1.2 !important;
  min-width: 0 !important;
}

.auth-modal-right {
  width: 380px !important;
  height: 380px !important;
  border-radius: 24px !important;
  overflow: hidden !important;
  background: #eef5fb !important;
  flex-shrink: 0 !important;
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
}

.auth-3d-img {
  width: 100% !important;
  height: 100% !important;
  object-fit: contain !important;
}

/* Big Typography */
.auth-modal-title {
  font-size: 34px !important;
  font-weight: 800 !important;
  color: #0b253e !important;
  font-family: var(--font-serif) !important;
  letter-spacing: -0.5px !important;
  margin: 0 0 10px 0 !important;
  line-height: 1.25 !important;
}

.auth-modal-sub {
  font-size: 15.5px !important;
  color: #64748b !important;
  line-height: 1.55 !important;
  margin: 0 0 26px 0 !important;
}

/* Big Role Selection Cards (User Screenshot Fix!) */
.role-cards-container {
  display: grid !important;
  grid-template-columns: 1fr 1fr !important;
  gap: 18px !important;
  margin-bottom: 26px !important;
}

.role-choice-card {
  border: 2px solid #e2e8f0 !important;
  border-radius: 20px !important;
  padding: 26px 20px !important;
  min-height: 140px !important;
  gap: 14px !important;
  transition: all 0.2s ease !important;
  cursor: pointer !important;
  background: #ffffff !important;
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
  justify-content: center !important;
}

.role-choice-card:hover {
  border-color: #38bdf8 !important;
  transform: translateY(-2px) !important;
  box-shadow: 0 8px 24px rgba(2, 132, 199, 0.12) !important;
}

.role-choice-card.active {
  border-color: #0284c7 !important;
  background: #f0f9ff !important;
  box-shadow: 0 8px 26px rgba(2, 132, 199, 0.22) !important;
}

.role-choice-title {
  font-size: 17.5px !important;
  font-weight: 700 !important;
  color: #0b253e !important;
}

/* Big Inputs & Buttons */
.auth-pill-input {
  height: 56px !important;
  font-size: 17px !important;
  border-radius: 14px !important;
  padding: 0 20px !important;
  border: 1.5px solid #cbd5e1 !important;
}

.btn-auth-submit {
  height: 54px !important;
  font-size: 16.5px !important;
  font-weight: 700 !important;
  border-radius: 14px !important;
  background: linear-gradient(135deg, #0284c7 0%, #0369a1 100%) !important;
  box-shadow: 0 4px 18px rgba(2, 132, 199, 0.4) !important;
  width: 100% !important;
  cursor: pointer !important;
  transition: all 0.2s ease !important;
}

.btn-auth-submit:hover {
  transform: translateY(-1px) !important;
  box-shadow: 0 6px 24px rgba(2, 132, 199, 0.5) !important;
}

.otp-boxes-container {
  gap: 14px !important;
  margin-bottom: 12px !important;
}

.otp-box {
  width: 68px !important;
  height: 66px !important;
  font-size: 28px !important;
  border-radius: 16px !important;
  border: 2px solid #cbd5e1 !important;
}

.otp-box:focus {
  border-color: #0284c7 !important;
  box-shadow: 0 0 0 4px rgba(2, 132, 199, 0.2) !important;
}

/* When on Onboarding steps (Step 1, 2, 3, 4): full width of content box */
.onboard-step-card {
  width: 100% !important;
}
'''

with open(css_path, 'a', encoding='utf-8') as f:
    f.write('\n' + fullscreen_css)

print('CSS updated successfully!')
