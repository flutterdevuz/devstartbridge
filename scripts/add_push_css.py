with open('web/style.css', 'r', encoding='utf-8') as f:
    css = f.read()

sms_css = """
/* ==============================================================================
   REAL SMS SIMULATION PUSH NOTIFICATION (SAYTGA KELUVCHI SMS KOD)
   ============================================================================== */
.phone-push-notification {
  position: fixed;
  top: 24px;
  right: 24px;
  z-index: 9999999;
  background: rgba(15, 23, 42, 0.95);
  backdrop-filter: blur(12px);
  color: #ffffff;
  border: 1px solid rgba(56, 189, 248, 0.4);
  border-radius: 16px;
  padding: 14px 18px;
  display: flex;
  align-items: center;
  gap: 14px;
  box-shadow: 0 16px 36px rgba(0, 0, 0, 0.35), 0 0 20px rgba(2, 132, 199, 0.25);
  animation: slideDownIn 0.35s cubic-bezier(0.16, 1, 0.3, 1);
  max-width: 440px;
  cursor: pointer;
  transition: transform 0.2s ease;
}

.phone-push-notification:hover {
  transform: translateY(-2px);
}

@keyframes slideDownIn {
  from { opacity: 0; transform: translateY(-30px) scale(0.95); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}

.push-icon {
  width: 42px;
  height: 42px;
  background: linear-gradient(135deg, #0284c7 0%, #0369a1 100%);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 22px;
  flex-shrink: 0;
  box-shadow: 0 4px 12px rgba(2, 132, 199, 0.35);
}

.push-text {
  flex: 1;
}

.push-title {
  font-size: 13px;
  font-weight: 700;
  color: #93c5fd;
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 3px;
}

.push-time {
  font-size: 11px;
  color: #94a3b8;
  font-weight: 400;
}

.push-body {
  font-size: 13.5px;
  color: #f1f5f9;
  line-height: 1.35;
}

.push-body b {
  color: #38bdf8;
  font-size: 16px;
  letter-spacing: 2px;
  font-weight: 800;
  background: rgba(56, 189, 248, 0.15);
  padding: 1px 6px;
  border-radius: 6px;
}

.push-action-btn {
  background: #0284c7;
  color: #ffffff;
  border: none;
  border-radius: 10px;
  padding: 8px 14px;
  font-size: 12.5px;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
  transition: background 0.15s ease;
}

.push-action-btn:hover {
  background: #0369a1;
}
"""

if '.phone-push-notification' not in css:
    css += "\n" + sms_css
    with open('web/style.css', 'w', encoding='utf-8') as f:
        f.write(css)
    print("Added push notification CSS to web/style.css!")
else:
    print("CSS already present!")
