/**
 * DevStartBridge — Jonli Vizual Sayt Muharriri (In-Place / On-Page Visual Editor)
 * Saytning o'zida har qanday matn va ikonkalarni to'g'ridan-to'g'ri bosib o'zgartirish
 */

(function () {
  // Faqat iframe ichida (admin panelda) yoki ?edit_mode=1 bo'lganda ishga tushadi
  const isIframe = window.parent !== window;
  const hasEditParam = new URLSearchParams(window.location.search).has('edit_mode');
  const isEditMode = isIframe || hasEditParam;

  if (!isEditMode) {
    return; // Oddiy foydalanuvchilar uchun hech narsa o'zgarmaydi
  }

  console.log("⚡ DevStartBridge Visual In-Place Editor faollashtirildi!");

  let activeEditingEl = null;
  let activeIconTarget = null;
  let hasUnsavedChanges = false;
  let editModeActive = true;

  function getEditorApiBase() {
    const loc = window.location;
    if (loc && loc.hostname && loc.hostname.endsWith('localhost')) {
      return `${loc.protocol}//api.localhost:${loc.port || '8000'}`;
    }
    if (loc && loc.hostname && loc.hostname.includes('devstartbridge.uz')) {
      return `${loc.protocol}//api.devstartbridge.uz`;
    }
    return '';
  }
  const API_BASE = getEditorApiBase();

  // Preset ikonkalar lug'ati
  const PRESET_ICONS = [
    { id: 'users', label: 'Jamoa', svg: '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#0084d1" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path><circle cx="9" cy="7" r="4"></circle><path d="M23 21v-2a4 4 0 0 0-3-3.87"></path><path d="M16 3.13a4 4 0 0 1 0 7.75"></path></svg>' },
    { id: 'chart', label: 'Grafik', svg: '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#0084d1" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3v18h18"></path><path d="M18 9l-5 5-4-4-3 3"></path></svg>' },
    { id: 'rocket', label: 'Raketa', svg: '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#0084d1" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"></path><path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"></path></svg>' },
    { id: 'star', label: 'Yulduz', svg: '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#0084d1" stroke-width="2"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon></svg>' },
    { id: 'map', label: 'Xarita', svg: '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#0084d1" stroke-width="2"><polygon points="1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6"></polygon><line x1="8" y1="2" x2="8" y2="18"></line><line x1="16" y1="6" x2="16" y2="22"></line></svg>' },
    { id: 'plane', label: 'Parvoz', svg: '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#0084d1" stroke-width="2"><line x1="22" y1="2" x2="11" y2="13"></line><polygon points="22 2 15 22 11 13 2 9 22 2"></polygon></svg>' },
    { id: 'lock', label: 'Qulf', svg: '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#0084d1" stroke-width="2"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect><path d="M7 11V7a5 5 0 0 1 10 0v4"></path></svg>' },
    { id: 'lightbulb', label: 'G\'oya', svg: '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#0084d1" stroke-width="2"><path d="M9 18h6"></path><path d="M10 22h4"></path><path d="M15.09 14c.18-.98.65-1.74 1.41-2.5A4.65 4.65 0 0 0 18 8 6 6 0 0 0 6 8c0 1 .23 2.23 1.5 3.5.76.76 1.23 1.52 1.41 2.5"></path></svg>' },
    { id: 'code', label: 'Kod', svg: '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#0084d1" stroke-width="2"><polyline points="16 18 22 12 16 6"></polyline><polyline points="8 6 2 12 8 18"></polyline></svg>' },
    { id: 'briefcase', label: 'Portfolio', svg: '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#0084d1" stroke-width="2"><rect x="2" y="7" width="20" height="14" rx="2" ry="2"></rect><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"></path></svg>' },
    { id: 'zap', label: 'Tezkor', svg: '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#0084d1" stroke-width="2"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon></svg>' },
    { id: 'shield', label: 'Himoya', svg: '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#0084d1" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path></svg>' }
  ];

  // 1. Muharrir uslublarini kiritish (Styles)
  function injectEditorStyles() {
    if (document.getElementById('in-place-editor-styles')) return;
    const style = document.createElement('style');
    style.id = 'in-place-editor-styles';
    style.textContent = `
      /* ================= IN-PLACE EDITOR STYLES ================= */
      body.visual-edit-mode {
        padding-top: 52px !important;
      }

      body.visual-edit-mode .navbar-floating-wrap {
        top: 62px !important;
      }

      /* Floating Topbar inside Edit Canvas */
      .inline-editor-topbar {
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        height: 50px;
        background: rgba(15, 23, 42, 0.94);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        color: #ffffff;
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0 18px;
        z-index: 999999;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
        border-bottom: 1px solid rgba(255, 255, 255, 0.12);
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      }

      .inline-topbar-left {
        display: flex;
        align-items: center;
        gap: 12px;
      }

      .inline-status-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(56, 189, 248, 0.18);
        border: 1px solid rgba(56, 189, 248, 0.35);
        color: #38bdf8;
        padding: 4px 10px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 700;
      }

      .inline-status-badge.has-unsaved {
        background: rgba(245, 158, 11, 0.2);
        border-color: rgba(245, 158, 11, 0.4);
        color: #f59e0b;
      }

      .inline-hint {
        color: #94a3b8;
        font-size: 12.5px;
      }

      .inline-topbar-right {
        display: flex;
        align-items: center;
        gap: 10px;
      }

      .btn-editor-action {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 6px 14px;
        border-radius: 6px;
        font-size: 12.5px;
        font-weight: 700;
        cursor: pointer;
        border: none;
        transition: all 0.2s;
      }

      .btn-editor-toggle {
        background: rgba(255, 255, 255, 0.12);
        color: #f8fafc;
      }
      .btn-editor-toggle:hover {
        background: rgba(255, 255, 255, 0.2);
      }

      .btn-editor-layout {
        background: rgba(56, 189, 248, 0.16);
        border: 1px solid rgba(56, 189, 248, 0.45);
        color: #38bdf8;
      }
      .btn-editor-layout:hover {
        background: rgba(56, 189, 248, 0.3);
        color: #ffffff;
      }

      /* Layout modal controls */
      .inline-layout-group {
        margin-bottom: 12px;
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 9px 12px;
      }
      .inline-layout-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 6px;
      }
      .inline-layout-label {
        font-size: 12.5px;
        font-weight: 700;
        color: #334155;
      }
      .inline-layout-badge {
        font-size: 12px;
        font-weight: 800;
        color: #0284c7;
        background: #e0f2fe;
        padding: 2px 8px;
        border-radius: 999px;
      }
      .btn-layout-preset {
        padding: 4px 10px;
        font-size: 11.5px;
        font-weight: 700;
        background: #f1f5f9;
        border: 1px solid #cbd5e1;
        border-radius: 6px;
        cursor: pointer;
        color: #334155;
        transition: all 0.15s;
      }
      .btn-layout-preset:hover {
        background: #0284c7;
        color: #ffffff;
        border-color: #0284c7;
      }

      .btn-editor-save {
        background: linear-gradient(135deg, #0284c7 0%, #0369a1 100%);
        color: #ffffff;
        box-shadow: 0 2px 8px rgba(2, 132, 199, 0.4);
      }
      .btn-editor-save:hover {
        background: linear-gradient(135deg, #0369a1 0%, #075985 100%);
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(2, 132, 199, 0.6);
      }

      /* Hover highlight for editable texts */
      body.visual-edit-mode .iped-text {
        position: relative;
        cursor: text;
        transition: outline 0.15s ease, background 0.15s ease;
      }

      body.visual-edit-mode .iped-text:hover {
        outline: 2px dashed #0284c7 !important;
        outline-offset: 3px !important;
        border-radius: 4px;
        background: rgba(2, 132, 199, 0.05);
      }

      body.visual-edit-mode .iped-text:focus {
        outline: 2px solid #0284c7 !important;
        outline-offset: 3px !important;
        border-radius: 4px;
        background: rgba(255, 255, 255, 0.95);
        color: #0f172a;
        box-shadow: 0 4px 15px rgba(2, 132, 199, 0.2);
      }

      /* Hover highlight for editable icons */
      body.visual-edit-mode .iped-icon {
        position: relative;
        cursor: pointer !important;
        transition: all 0.2s ease;
      }

      body.visual-edit-mode .iped-icon:hover {
        outline: 2px dashed #0284c7 !important;
        outline-offset: 4px !important;
        border-radius: 8px;
        transform: scale(1.06);
        box-shadow: 0 0 16px rgba(2, 132, 199, 0.35);
      }

      /* Floating Text Toolbar (Font Size & Color) */
      .inline-text-toolbar {
        position: absolute;
        display: none;
        align-items: center;
        gap: 6px;
        background: #0f172a;
        color: #ffffff;
        padding: 5px 10px;
        border-radius: 8px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
        z-index: 999998;
        font-family: -apple-system, BlinkMacSystemFont, sans-serif;
        font-size: 12px;
        border: 1px solid rgba(255, 255, 255, 0.15);
        transform: translate(-50%, -100%);
        margin-top: -8px;
        white-space: nowrap;
      }

      .inline-text-toolbar.visible {
        display: flex;
        animation: ipedFadeIn 0.18s ease-out;
      }

      @keyframes ipedFadeIn {
        from { opacity: 0; transform: translate(-50%, -90%); }
        to { opacity: 1; transform: translate(-50%, -100%); }
      }

      .tb-btn {
        background: rgba(255, 255, 255, 0.12);
        border: none;
        color: #ffffff;
        border-radius: 4px;
        padding: 3px 8px;
        font-size: 12px;
        font-weight: 700;
        cursor: pointer;
        display: flex;
        align-items: center;
        justify-content: center;
        transition: background 0.15s;
      }
      .tb-btn:hover {
        background: #0284c7;
      }

      .tb-val-badge {
        font-weight: 700;
        font-size: 12px;
        color: #38bdf8;
        padding: 0 4px;
      }

      .tb-color-picker {
        width: 22px;
        height: 22px;
        padding: 0;
        border: 1px solid rgba(255, 255, 255, 0.3);
        border-radius: 50%;
        cursor: pointer;
        background: none;
      }

      /* Direct Icon Modal / Popover */
      .inline-icon-modal-backdrop {
        position: fixed;
        inset: 0;
        background: rgba(15, 23, 42, 0.6);
        backdrop-filter: blur(4px);
        z-index: 9999999;
        display: none;
        align-items: center;
        justify-content: center;
      }

      .inline-icon-modal-backdrop.open {
        display: flex;
      }

      .inline-icon-modal {
        background: #ffffff;
        border-radius: 14px;
        width: 480px;
        max-width: 92vw;
        padding: 24px;
        box-shadow: 0 20px 45px rgba(0, 0, 0, 0.25);
        border: 1px solid #e2e8f0;
        font-family: -apple-system, BlinkMacSystemFont, sans-serif;
        color: #0f172a;
      }

      .inline-modal-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 18px;
        border-bottom: 1px solid #f1f5f9;
        padding-bottom: 12px;
      }

      .inline-modal-title {
        font-size: 16px;
        font-weight: 800;
        color: #0f172a;
      }

      .inline-modal-close {
        background: none;
        border: none;
        font-size: 20px;
        cursor: pointer;
        color: #94a3b8;
      }
      .inline-modal-close:hover {
        color: #ef4444;
      }

      .inline-icon-preview-hero {
        display: flex;
        align-items: center;
        justify-content: center;
        width: 76px;
        height: 76px;
        margin: 0 auto 18px;
        background: #f0f9ff;
        border: 2px dashed #38bdf8;
        border-radius: 14px;
      }
      .inline-icon-preview-hero img {
        width: 48px;
        height: 48px;
        object-fit: contain;
      }
      .inline-icon-preview-hero svg {
        width: 44px;
        height: 44px;
      }

      .btn-modal-upload-notebook {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        width: 100%;
        padding: 12px;
        background: linear-gradient(135deg, #0284c7 0%, #0369a1 100%);
        color: #ffffff;
        font-weight: 700;
        font-size: 14px;
        border-radius: 8px;
        border: none;
        cursor: pointer;
        margin-bottom: 16px;
        box-shadow: 0 3px 10px rgba(2, 132, 199, 0.3);
        transition: all 0.2s;
      }
      .btn-modal-upload-notebook:hover {
        background: linear-gradient(135deg, #0369a1 0%, #075985 100%);
        transform: translateY(-1px);
        box-shadow: 0 5px 14px rgba(2, 132, 199, 0.4);
      }

      .inline-size-row {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 18px;
        background: #f8fafc;
        padding: 10px 14px;
        border-radius: 8px;
      }

      .inline-size-slider {
        flex: 1;
        accent-color: #0284c7;
        cursor: pointer;
      }

      .inline-presets-title {
        font-size: 12.5px;
        font-weight: 700;
        color: #64748b;
        margin-bottom: 10px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
      }

      .inline-presets-grid {
        display: grid;
        grid-template-columns: repeat(6, 1fr);
        gap: 8px;
        margin-bottom: 18px;
      }

      .inline-preset-item {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 8px 4px;
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        cursor: pointer;
        transition: all 0.15s;
      }

      .inline-preset-item:hover {
        background: #f0f9ff;
        border-color: #0284c7;
        transform: scale(1.05);
      }

      .inline-preset-item svg {
        width: 24px;
        height: 24px;
      }

      .inline-preset-label {
        font-size: 10px;
        color: #64748b;
        margin-top: 4px;
      }
    `;
    document.head.appendChild(style);
  }

  // 2. Tahrirlanadigan elementlarni belgilash
  function markEditableElements() {
    document.body.classList.add('visual-edit-mode');

    // Matnli elementlar ro'yxati
    const textSelectors = [
      // Hero
      '.hero-title',
      '.hero-subtitle',
      '.hero-jamoa-pill',
      '.cand-name-text',
      '.cal-title',
      // Nav & Header
      '.logo-text',
      '.btn-nav-boshlash',
      // Ticker
      '.ticker-top-label',
      '.ticker-role',
      // Stats Banner
      '.stat-num',
      '.stat-label',
      // Choose section
      '.section-choose .section-serif-title',
      '.section-choose .section-serif-sub',
      '.choose-card h3',
      '.choose-card p',
      '.choose-card .btn',
      // Steps
      '.section-steps .section-tag-cyan',
      '.section-steps .section-serif-title',
      '.section-steps p',
      '.step-box h4',
      '.step-box p',
      // Analysis
      '.section-analysis h2',
      '.section-analysis p',
      // Features
      '.features-left-col .section-tag-cyan',
      '.features-left-col .section-serif-title',
      '.features-subtext',
      '.feature-cell h4',
      '.feature-cell p',
      // Footer
      '#footer-email',
      '#footer-phone'
    ];

    textSelectors.forEach(sel => {
      document.querySelectorAll(sel).forEach(el => {
        el.classList.add('iped-text');
        el.setAttribute('title', 'Tahrirlash uchun bosing');
        
        // Bosilganda tahrirga tayyorlash
        el.addEventListener('click', (e) => {
          if (!editModeActive) return;
          e.preventDefault();
          e.stopPropagation();
          startTextEditing(el);
        });

        // O'zgarish sodir bo'lganda
        el.addEventListener('input', () => {
          markUnsaved();
        });
      });
    });

    // Ikonkali elementlar ro'yxati
    const iconTargets = [
      { sel: '.logo-svg', id: 'logo' },
      { sel: '.choose-card:nth-child(1) .choose-icon-circle', id: 'card1' },
      { sel: '.choose-card:nth-child(2) .choose-icon-circle', id: 'card2' },
      { sel: '.step-box:nth-child(1) .step-watermark', id: 'step1' },
      { sel: '.step-box:nth-child(2) .step-watermark', id: 'step2' },
      { sel: '.step-box:nth-child(3) .step-watermark', id: 'step3' },
      { sel: '.feature-cell:nth-child(1) .feature-3d-icon, .feature-cell:nth-child(1) img', id: 'feat1' },
      { sel: '.feature-cell:nth-child(2) .feature-3d-icon, .feature-cell:nth-child(2) img', id: 'feat2' },
      { sel: '.feature-cell:nth-child(3) .feature-3d-icon, .feature-cell:nth-child(3) img', id: 'feat3' },
      { sel: '.feature-cell:nth-child(4) .feature-3d-icon, .feature-cell:nth-child(4) img', id: 'feat4' }
    ];

    iconTargets.forEach(t => {
      document.querySelectorAll(t.sel).forEach(el => {
        el.classList.add('iped-icon');
        el.dataset.iconId = t.id;
        el.setAttribute('title', 'Ikonkani almashtirish / Notebookdan yuklash');

        el.addEventListener('click', (e) => {
          if (!editModeActive) return;
          e.preventDefault();
          e.stopPropagation();
          openIconModal(el, t.id);
        });
      });
    });

    // Tahrir paytida havolalar ochilib ketmasligi uchun
    document.querySelectorAll('a, button').forEach(el => {
      el.addEventListener('click', (e) => {
        if (editModeActive && !el.closest('.inline-editor-topbar') && !el.closest('.inline-icon-modal') && !el.closest('.inline-text-toolbar')) {
          if (el.classList.contains('iped-text') || el.closest('.iped-text') || el.classList.contains('iped-icon')) {
            e.preventDefault();
          }
        }
      });
    });
  }

  // 3. Matnni tahrirlash (Inline Text Editing)
  function startTextEditing(el) {
    if (activeEditingEl && activeEditingEl !== el) {
      stopTextEditing(activeEditingEl);
    }

    activeEditingEl = el;
    el.setAttribute('contenteditable', 'true');
    el.focus();

    showTextToolbar(el);
  }

  function stopTextEditing(el) {
    if (!el) return;
    el.removeAttribute('contenteditable');
    hideTextToolbar();
  }

  // 4. Qalqib chiquvchi matn asboblar paneli (Floating Toolbar)
  let textToolbarEl = null;

  function createTextToolbar() {
    if (textToolbarEl) return;
    textToolbarEl = document.createElement('div');
    textToolbarEl.className = 'inline-text-toolbar';
    textToolbarEl.innerHTML = `
      <span style="font-size:11px; color:#94a3b8; margin-right:4px;">Shrift:</span>
      <button type="button" class="tb-btn" id="tbBtnDec" title="Kichraytirish">-A</button>
      <span class="tb-val-badge" id="tbSizeVal">16px</span>
      <button type="button" class="tb-btn" id="tbBtnInc" title="Kattalashtirish">+A</button>
      <span id="tbColorWrap" style="display:none; align-items:center; gap:4px; margin-left:6px;">
        <span style="font-size:11px; color:#94a3b8;">Rang:</span>
        <input type="color" id="tbColorInput" class="tb-color-picker" value="#0084d1" title="Fon rangi">
      </span>
      <button type="button" class="tb-btn" id="tbBtnDone" style="background:#10b981; margin-left:8px;" title="Tayyor">✓ Tayyor</button>
    `;
    document.body.appendChild(textToolbarEl);

    // Font size controls
    textToolbarEl.querySelector('#tbBtnDec').addEventListener('click', (e) => {
      e.stopPropagation();
      changeActiveFontSize(-2);
    });
    textToolbarEl.querySelector('#tbBtnInc').addEventListener('click', (e) => {
      e.stopPropagation();
      changeActiveFontSize(2);
    });

    // Color picker
    const colorInput = textToolbarEl.querySelector('#tbColorInput');
    colorInput.addEventListener('input', (e) => {
      if (activeEditingEl) {
        activeEditingEl.style.backgroundColor = e.target.value;
        markUnsaved();
      }
    });

    // Done button
    textToolbarEl.querySelector('#tbBtnDone').addEventListener('click', (e) => {
      e.stopPropagation();
      stopTextEditing(activeEditingEl);
    });
  }

  function showTextToolbar(el) {
    createTextToolbar();
    const rect = el.getBoundingClientRect();
    const computedSize = window.getComputedStyle(el).fontSize;
    document.getElementById('tbSizeVal').textContent = computedSize;

    // Highlight rangini tekshirish
    const colorWrap = document.getElementById('tbColorWrap');
    if (el.classList.contains('hero-jamoa-pill') || el.classList.contains('step-number-badge')) {
      colorWrap.style.display = 'inline-flex';
    } else {
      colorWrap.style.display = 'none';
    }

    textToolbarEl.style.left = `${rect.left + rect.width / 2 + window.scrollX}px`;
    textToolbarEl.style.top = `${rect.top + window.scrollY}px`;
    textToolbarEl.classList.add('visible');
  }

  function hideTextToolbar() {
    if (textToolbarEl) {
      textToolbarEl.classList.remove('visible');
    }
  }

  function changeActiveFontSize(delta) {
    if (!activeEditingEl) return;
    const curStr = window.getComputedStyle(activeEditingEl).fontSize;
    let cur = parseInt(curStr, 10) || 16;
    cur = Math.max(10, Math.min(100, cur + delta));
    activeEditingEl.style.fontSize = `${cur}px`;
    document.getElementById('tbSizeVal').textContent = `${cur}px`;
    markUnsaved();
  }

  // 5. Ikonka tahrirlash Popover / Modal (Notebookdan yuklash)
  let iconModalBackdrop = null;

  function createIconModal() {
    if (iconModalBackdrop) return;
    iconModalBackdrop = document.createElement('div');
    iconModalBackdrop.className = 'inline-icon-modal-backdrop';
    iconModalBackdrop.innerHTML = `
      <div class="inline-icon-modal">
        <div class="inline-modal-header">
          <div class="inline-modal-title">🎨 Ikonkani Tahrirlash</div>
          <button type="button" class="inline-modal-close" id="modalCloseBtn">✕</button>
        </div>

        <div class="inline-icon-preview-hero" id="modalIconHero">
          <!-- Icon preview -->
        </div>

        <button type="button" class="btn-modal-upload-notebook" id="modalUploadBtn">
          <span>💻 Notebookdan Yangi Ikonka Yuklash</span>
        </button>
        <input type="file" id="modalFileInput" accept="image/*,.svg,.png,.jpg,.jpeg,.webp,.ico" style="display:none;">

        <div class="inline-size-row">
          <span style="font-size:12.5px; font-weight:700;">Ikonka O'lchami:</span>
          <input type="range" class="inline-size-slider" id="modalSizeSlider" min="20" max="72" value="38">
          <span id="modalSizeVal" style="font-weight:700; color:#0284c7; min-width:38px;">38px</span>
        </div>

        <div class="inline-presets-title">Yoki tayyor ikonkalardan tanlang:</div>
        <div class="inline-presets-grid" id="modalPresetsGrid">
          <!-- Presets -->
        </div>

        <div style="display:flex; justify-content:space-between; align-items:center; border-top:1px solid #f1f5f9; padding-top:14px;">
          <button type="button" class="btn-editor-action btn-editor-toggle" id="modalResetBtn" style="color:#ef4444;">
            ↺ Birlamchiga qaytarish
          </button>
          <button type="button" class="btn-editor-action btn-editor-save" id="modalDoneBtn">
            ✓ Saqlash & Yopish
          </button>
        </div>
      </div>
    `;
    document.body.appendChild(iconModalBackdrop);

    // Presetlarni chiqarish
    const grid = iconModalBackdrop.querySelector('#modalPresetsGrid');
    grid.innerHTML = PRESET_ICONS.map(p => `
      <div class="inline-preset-item" data-preset-id="${p.id}" title="${p.label}">
        ${p.svg}
        <span class="inline-preset-label">${p.label}</span>
      </div>
    `).join('');

    grid.querySelectorAll('.inline-preset-item').forEach(item => {
      item.addEventListener('click', () => {
        const id = item.dataset.presetId;
        const presetObj = PRESET_ICONS.find(x => x.id === id);
        if (presetObj && activeIconTarget) {
          applyIconToTarget(presetObj.svg, true);
        }
      });
    });

    // Close handlers
    iconModalBackdrop.querySelector('#modalCloseBtn').addEventListener('click', closeIconModal);
    iconModalBackdrop.querySelector('#modalDoneBtn').addEventListener('click', closeIconModal);
    iconModalBackdrop.addEventListener('click', (e) => {
      if (e.target === iconModalBackdrop) closeIconModal();
    });

    // Notebook upload
    const uploadBtn = iconModalBackdrop.querySelector('#modalUploadBtn');
    const fileInput = iconModalBackdrop.querySelector('#modalFileInput');
    uploadBtn.addEventListener('click', () => fileInput.click());

    fileInput.addEventListener('change', async () => {
      const file = fileInput.files[0];
      if (!file) return;

      const formData = new FormData();
      formData.append('file', file);

      try {
        uploadBtn.textContent = '⏳ Yuklanmoqda...';
        const res = await fetch(`${API_BASE}/api/v1/admin/upload-avatar`, {
          method: 'POST',
          body: formData
        });
        if (!res.ok) throw new Error('Yuklashda server xatoligi');
        const data = await res.json();
        const imgHtml = `<img src="${data.url}" alt="Icon" style="width:100%; height:100%; object-fit:contain; display:block;">`;
        applyIconToTarget(imgHtml, false, data.url);
        showInlineToast('Ikonka notebookdan muvaffaqiyatli o\'rnatildi!');
      } catch (err) {
        alert('Yuklashda xatolik: ' + err.message);
      } finally {
        uploadBtn.innerHTML = '<span>💻 Notebookdan Yangi Ikonka Yuklash</span>';
        fileInput.value = '';
      }
    });

    // Size slider
    const sizeSlider = iconModalBackdrop.querySelector('#modalSizeSlider');
    const sizeVal = iconModalBackdrop.querySelector('#modalSizeVal');
    sizeSlider.addEventListener('input', (e) => {
      const px = e.target.value + 'px';
      sizeVal.textContent = px;
      if (activeIconTarget) {
        if (activeIconTarget.classList.contains('choose-icon-circle')) {
          activeIconTarget.style.width = '';
          activeIconTarget.style.height = '';
          const sub = activeIconTarget.querySelector('img, svg');
          if (sub) {
            sub.style.width = px;
            sub.style.height = px;
          }
        } else {
          activeIconTarget.style.width = px;
          activeIconTarget.style.height = px;
          const subImg = activeIconTarget.querySelector('img, svg');
          if (subImg) {
            subImg.style.width = px;
            subImg.style.height = px;
          }
        }
        markUnsaved();
      }
    });

    // Reset button
    iconModalBackdrop.querySelector('#modalResetBtn').addEventListener('click', () => {
      if (activeIconTarget) {
        activeIconTarget.style.width = '';
        activeIconTarget.style.height = '';
        activeIconTarget.dataset.customIcon = '';
        markUnsaved();
        closeIconModal();
        showInlineToast('Ikonka birlamchi holatga qaytarildi');
      }
    });
  }

  function openIconModal(el, targetId) {
    createIconModal();
    activeIconTarget = el;
    activeIconTarget.dataset.targetId = targetId;

    // Modal ichidagi previewni yangilash
    const modalHero = iconModalBackdrop.querySelector('#modalIconHero');
    modalHero.innerHTML = el.innerHTML;

    // Current size
    let curW = 36;
    if (el.classList.contains('choose-icon-circle')) {
      const sub = el.querySelector('img, svg');
      if (sub) {
        curW = parseInt(window.getComputedStyle(sub).width, 10) || 36;
      }
    } else {
      curW = parseInt(window.getComputedStyle(el).width, 10) || 38;
    }
    const slider = iconModalBackdrop.querySelector('#modalSizeSlider');
    slider.value = curW;
    iconModalBackdrop.querySelector('#modalSizeVal').textContent = `${curW}px`;

    iconModalBackdrop.classList.add('open');
  }

  function closeIconModal() {
    if (iconModalBackdrop) {
      iconModalBackdrop.classList.remove('open');
    }
  }

  function applyIconToTarget(iconHtml, isSvg = false, customUrl = '') {
    if (!activeIconTarget) return;
    activeIconTarget.innerHTML = iconHtml;
    if (activeIconTarget.classList.contains('choose-icon-circle')) {
      activeIconTarget.style.width = '';
      activeIconTarget.style.height = '';
      const sub = activeIconTarget.querySelector('img, svg');
      if (sub) {
        sub.style.width = '36px';
        sub.style.height = '36px';
      }
    }
    if (customUrl) {
      activeIconTarget.dataset.customIcon = customUrl;
    } else if (isSvg) {
      activeIconTarget.dataset.customIcon = iconHtml;
    }
    const modalHero = iconModalBackdrop.querySelector('#modalIconHero');
    if (modalHero) modalHero.innerHTML = iconHtml;
    markUnsaved();
  }

  // 6. Floating Topbar yaratish
  function createTopBar() {
    if (document.querySelector('.inline-editor-topbar')) return;
    const bar = document.createElement('div');
    bar.className = 'inline-editor-topbar';
    bar.innerHTML = `
      <div class="inline-topbar-left">
        <span class="inline-status-badge" id="topbarStatusBadge">
          <span style="font-size:10px;">●</span> Jonli Tahrirlash Rejimi
        </span>
        <span class="inline-hint">Istalgan matn yoki ikonkani to'g'ridan-to'g'ri bosib o'zgartiring</span>
      </div>

      <div class="inline-topbar-right">
        <button type="button" class="btn-editor-action btn-editor-layout" id="btnOpenLayoutModal" title="Sayt konteynerlari va bo'limlar o'lchamlarini sozlash">
          📐 Konteyner O'lchamlari
        </button>
        <button type="button" class="btn-editor-action btn-editor-toggle" id="btnTogglePreview">
          👁️ Ko'rish Rejimi
        </button>
        <button type="button" class="btn-editor-action btn-editor-save" id="btnSaveOnPage">
          💾 O'zgarishlarni Saqlash
        </button>
      </div>
    `;
    document.body.prepend(bar);

    // Toggle Preview / Edit mode
    const toggleBtn = bar.querySelector('#btnTogglePreview');
    toggleBtn.addEventListener('click', () => {
      editModeActive = !editModeActive;
      if (editModeActive) {
        document.body.classList.add('visual-edit-mode');
        toggleBtn.innerHTML = '👁️ Ko\'rish Rejimi';
        document.getElementById('topbarStatusBadge').innerHTML = '<span style="font-size:10px;">●</span> Jonli Tahrirlash Rejimi';
      } else {
        document.body.classList.remove('visual-edit-mode');
        stopTextEditing(activeEditingEl);
        toggleBtn.innerHTML = '✏️ Tahrirlash Rejimi';
        document.getElementById('topbarStatusBadge').innerHTML = '<span style="font-size:10px;">●</span> Ko\'rish Rejimi (Interaktiv)';
      }
    });

    // Layout Modal button
    const layoutBtn = bar.querySelector('#btnOpenLayoutModal');
    if (layoutBtn) {
      layoutBtn.addEventListener('click', openLayoutModal);
    }

    // Save button
    bar.querySelector('#btnSaveOnPage').addEventListener('click', saveAllInPlaceChanges);
  }

  function markUnsaved() {
    hasUnsavedChanges = true;
    const badge = document.getElementById('topbarStatusBadge');
    if (badge) {
      badge.classList.add('has-unsaved');
      badge.innerHTML = '<span style="font-size:10px;">●</span> Saqlanmagan O\'zgarishlar bor';
    }
    // Parent window ga ham bildirish
    if (window.parent && window.parent !== window) {
      window.parent.postMessage({ type: 'ON_PAGE_DIRTY' }, '*');
    }
  }

  // 7. Barcha tahrirlangan qiymatlarni yig'ish (Harvest Settings)
  function harvestSiteSettings() {
    const getText = (sel) => {
      const el = document.querySelector(sel);
      return el ? el.textContent.trim() : '';
    };

    const getHtml = (sel) => {
      const el = document.querySelector(sel);
      return el ? el.innerHTML.trim() : '';
    };

    // Hero qismi
    const heroTitleEl = document.querySelector('.hero-title');
    let titleLine1 = "G'oyangiz tayyor.";
    let titleHighlight = "jamoa";
    let titleLine2 = "kerak";
    if (heroTitleEl) {
      const pill = heroTitleEl.querySelector('.hero-jamoa-pill');
      if (pill) titleHighlight = pill.textContent.trim();
    }

    const payload = {
      general: {
        site_name: document.title.split('—')[0].trim() || 'DevStartBridge',
        logo_text: getText('.logo-text') || 'DevStartBridge',
        nav_btn_text: getText('.btn-nav-boshlash') || 'Boshlash'
      },
      hero: {
        title_line1: titleLine1,
        title_highlight: titleHighlight,
        title_line2: titleLine2,
        subtitle: getText('.hero-subtitle'),
        title_size: document.querySelector('.hero-title')?.style.fontSize || '54px',
        subtitle_size: document.querySelector('.hero-subtitle')?.style.fontSize || '16px',
        highlight_bg: document.querySelector('.hero-jamoa-pill')?.style.backgroundColor || '#0084d1',
        widget_rec_name: getText('.cand-name-text') || 'Kozimov Muhammadsodiq',
        widget_cal_title: getText('.cal-title') || 'MVP davri'
      },
      ticker: {
        top_label: getText('.ticker-top-label') || 'KIMLAR UCHUN',
        roles: Array.from(document.querySelectorAll('.ticker-role')).map(r => r.textContent.trim()).filter(Boolean)
      },
      stats: {
        stat1_number: getText('.stats-counter-card .stat-col:nth-child(1) .stat-num') || '173',
        stat1_label: getText('.stats-counter-card .stat-col:nth-child(1) .stat-label') || 'UMUMIY TASHRIFLAR',
        stat2_number: getText('#stat-partners-count') || '',
        stat2_label: getText('.stats-counter-card .stat-col:nth-child(3) .stat-label') || 'HAMKOR KOMPANIYALAR',
        stat3_number: getText('#stat-team-count') || '',
        stat3_label: getText('.stats-counter-card .stat-col:nth-child(5) .stat-label') || 'JAMOADOSHLAR SONI'
      },
      choose: {
        title: getText('.section-choose .section-serif-title'),
        subtitle: getText('.section-choose .section-serif-sub'),
        card1_title: getText('.choose-card:nth-child(1) h3'),
        card1_desc: getText('.choose-card:nth-child(1) p'),
        card1_btn_text: getText('.choose-card:nth-child(1) .btn'),
        card1_custom_icon: document.querySelector('.choose-card:nth-child(1) .choose-icon-circle')?.dataset.customIcon || '',
        card2_title: getText('.choose-card:nth-child(2) h3'),
        card2_desc: getText('.choose-card:nth-child(2) p'),
        card2_btn_text: getText('.choose-card:nth-child(2) .btn'),
        card2_custom_icon: document.querySelector('.choose-card:nth-child(2) .choose-icon-circle')?.dataset.customIcon || ''
      },
      steps: {
        tag: getText('.section-steps .section-tag-cyan'),
        title: getHtml('.section-steps .section-serif-title'),
        subtitle: getText('.section-steps p'),
        step1_title: getText('.step-box:nth-child(1) h4'),
        step1_desc: getText('.step-box:nth-child(1) p'),
        step1_icon: document.querySelector('.step-box:nth-child(1) .step-watermark')?.dataset.customIcon || getText('.step-box:nth-child(1) .step-watermark'),
        step2_title: getText('.step-box:nth-child(2) h4'),
        step2_desc: getText('.step-box:nth-child(2) p'),
        step2_icon: document.querySelector('.step-box:nth-child(2) .step-watermark')?.dataset.customIcon || getText('.step-box:nth-child(2) .step-watermark'),
        step3_title: getText('.step-box:nth-child(3) h4'),
        step3_desc: getText('.step-box:nth-child(3) p'),
        step3_icon: document.querySelector('.step-box:nth-child(3) .step-watermark')?.dataset.customIcon || getText('.step-box:nth-child(3) .step-watermark')
      },
      features: {
        tag: getText('.features-left-col .section-tag-cyan'),
        title: getText('.features-left-col .section-serif-title'),
        subtitle: getText('.features-subtext'),
        item1_title: getText('.feature-cell:nth-child(1) h4'),
        item1_desc: getText('.feature-cell:nth-child(1) p'),
        item1_custom_icon: document.querySelector('.feature-cell:nth-child(1)')?.querySelector('.feature-3d-icon, img')?.dataset?.customIcon || '',
        item2_title: getText('.feature-cell:nth-child(2) h4'),
        item2_desc: getText('.feature-cell:nth-child(2) p'),
        item2_custom_icon: document.querySelector('.feature-cell:nth-child(2)')?.querySelector('.feature-3d-icon, img')?.dataset?.customIcon || '',
        item3_title: getText('.feature-cell:nth-child(3) h4'),
        item3_desc: getText('.feature-cell:nth-child(3) p'),
        item3_custom_icon: document.querySelector('.feature-cell:nth-child(3)')?.querySelector('.feature-3d-icon, img')?.dataset?.customIcon || '',
        item4_title: getText('.feature-cell:nth-child(4) h4'),
        item4_desc: getText('.feature-cell:nth-child(4) p'),
        item4_custom_icon: document.querySelector('.feature-cell:nth-child(4)')?.querySelector('.feature-3d-icon, img')?.dataset?.customIcon || ''
      },
      footer: {
        email: getText('#footer-email'),
        phone: getText('#footer-phone')
      },
      layout: {
        container_max_width: document.documentElement.style.getPropertyValue('--container-max-width') || '1180px',
        container_padding: document.documentElement.style.getPropertyValue('--container-padding') || '24px',
        section_spacing: document.documentElement.style.getPropertyValue('--section-spacing-y') || '85px',
        nav_max_width: document.documentElement.style.getPropertyValue('--nav-max-width') || '1040px',
        hero_content_max_width: document.documentElement.style.getPropertyValue('--hero-content-max-width') || '820px',
        stats_card_max_width: document.documentElement.style.getPropertyValue('--stats-card-max-width') || '980px',
        cta_card_max_width: document.documentElement.style.getPropertyValue('--cta-card-max-width') || '1000px',
        card_border_radius: document.documentElement.style.getPropertyValue('--card-border-radius') || '24px',
        card_gap: document.documentElement.style.getPropertyValue('--card-gap') || '28px'
      }
    };

    return payload;
  }

  // 8. O'zgarishlarni bazaga saqlash
  async function saveAllInPlaceChanges() {
    stopTextEditing(activeEditingEl);
    const saveBtn = document.getElementById('btnSaveOnPage');
    if (saveBtn) saveBtn.textContent = '⏳ Saqlanmoqda...';

    const payload = harvestSiteSettings();

    try {
      const res = await fetch(`${API_BASE}/api/v1/admin/settings`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      if (!res.ok) throw new Error("Saqlashda xatolik yuz berdi");

      hasUnsavedChanges = false;
      const badge = document.getElementById('topbarStatusBadge');
      if (badge) {
        badge.classList.remove('has-unsaved');
        badge.innerHTML = '<span style="font-size:10px;">●</span> Muvaffaqiyatli saqlandi!';
      }
      showInlineToast("Barcha o'zgarishlar saytda va bazada saqlandi!");

      // Parentga ham bildirish
      if (window.parent && window.parent !== window) {
        window.parent.postMessage({ type: 'ON_PAGE_SAVED', payload }, '*');
      }
    } catch (err) {
      alert("Xatolik: " + err.message);
    } finally {
      if (saveBtn) saveBtn.innerHTML = '💾 O\'zgarishlarni Saqlash';
    }
  }

  // Toast bildirishnoma
  function showInlineToast(msg) {
    const t = document.createElement('div');
    t.style.cssText = `
      position: fixed;
      bottom: 24px;
      right: 24px;
      background: #0f172a;
      color: #ffffff;
      padding: 12px 20px;
      border-radius: 8px;
      box-shadow: 0 10px 25px rgba(0,0,0,0.3);
      border-left: 4px solid #10b981;
      font-size: 13.5px;
      font-weight: 600;
      z-index: 99999999;
      font-family: -apple-system, BlinkMacSystemFont, sans-serif;
      animation: ipedFadeIn 0.2s ease-out;
    `;
    t.textContent = msg;
    document.body.appendChild(t);
    setTimeout(() => t.remove(), 3500);
  }

  // Tashqi chaqiruvlarni kutish (Parent Admin bilan sinxronlash)
  window.addEventListener('message', (event) => {
    if (!event.data) return;
    if (event.data.type === 'TRIGGER_SAVE') {
      saveAllInPlaceChanges();
    } else if (event.data.type === 'APPLY_SETTINGS_LIVE' || event.data.type === 'APPLY_CMS_SETTINGS') {
      if (typeof window.applySiteSettings === 'function') {
        window.applySiteSettings(event.data.settings);
      }
    }
  });


  // ==========================================
  // KONTEYNER VA LAYOUT O'LCHAMLARI MODALI
  // ==========================================
  let layoutModalBackdrop = null;

  function createLayoutModal() {
    if (layoutModalBackdrop) return;
    layoutModalBackdrop = document.createElement('div');
    layoutModalBackdrop.className = 'inline-icon-modal-backdrop';
    layoutModalBackdrop.id = 'inlineLayoutModalBackdrop';
    layoutModalBackdrop.innerHTML = `
      <div class="inline-icon-modal" style="width: 580px; max-width: 95vw; max-height: 90vh; overflow-y: auto; padding: 22px;">
        <div class="inline-modal-header" style="margin-bottom: 12px;">
          <div class="inline-modal-title" style="display:flex; align-items:center; gap:8px;">
            <span>📐</span> Sayt Konteyner va Layout O'lchamlari
          </div>
          <button type="button" class="inline-modal-close" id="layoutModalCloseBtn">&times;</button>
        </div>

        <div style="font-size:12.5px; color:#64748b; margin-bottom:14px; line-height:1.5;">
          Slayderlarni harakatlantiring — butun sayt kengligi, yon bo'shliqlari va bo'limlari darhol real vaqtda moslashadi.
        </div>

        <!-- Preset Tugmalari -->
        <div style="margin-bottom: 14px;">
          <div class="inline-presets-title">Tezkor Konteyner Kengligi Presetlari:</div>
          <div style="display:flex; gap:6px; flex-wrap:wrap;">
            <button type="button" class="btn-layout-preset" data-w="1040px">📱 1040px (Kompakt)</button>
            <button type="button" class="btn-layout-preset" data-w="1180px">💻 1180px (Standart)</button>
            <button type="button" class="btn-layout-preset" data-w="1280px">🖥️ 1280px (Keng)</button>
            <button type="button" class="btn-layout-preset" data-w="1440px">🖥️ 1440px (Ultra Keng)</button>
            <button type="button" class="btn-layout-preset" data-w="100%">🌐 100% (To'liq Ekran)</button>
          </div>
        </div>

        <!-- 1. Asosiy Konteyner Maksimal Kengligi -->
        <div class="inline-layout-group">
          <div class="inline-layout-header">
            <span class="inline-layout-label">📏 Asosiy Konteyner Kengligi (.container max-width)</span>
            <span class="inline-layout-badge" id="valContainerMaxWidth">1180px</span>
          </div>
          <input type="range" class="inline-size-slider" id="sliderContainerMaxWidth" min="960" max="1600" value="1180">
        </div>

        <!-- 2. Konteyner Yon Bo'shliqlari -->
        <div class="inline-layout-group">
          <div class="inline-layout-header">
            <span class="inline-layout-label">↔️ Konteyner Yon Bo'shliqlari (Padding)</span>
            <span class="inline-layout-badge" id="valContainerPadding">24px</span>
          </div>
          <input type="range" class="inline-size-slider" id="sliderContainerPadding" min="12" max="64" value="24">
        </div>

        <!-- 3. Bo'limlar Vertikal Oralig'i -->
        <div class="inline-layout-group">
          <div class="inline-layout-header">
            <span class="inline-layout-label">↕️ Bo'limlar Orasidagi Vertikal Masofa (Spacing)</span>
            <span class="inline-layout-badge" id="valSectionSpacing">85px</span>
          </div>
          <input type="range" class="inline-size-slider" id="sliderSectionSpacing" min="30" max="150" value="85">
        </div>

        <div style="display:grid; grid-template-columns: 1fr 1fr; gap:10px;">
          <!-- 4. Navigatsiya Kengligi -->
          <div class="inline-layout-group">
            <div class="inline-layout-header">
              <span class="inline-layout-label">🧭 Navigatsiya Kengligi</span>
              <span class="inline-layout-badge" id="valNavMaxWidth">1040px</span>
            </div>
            <input type="range" class="inline-size-slider" id="sliderNavMaxWidth" min="880" max="1400" value="1040">
          </div>

          <!-- 5. Hero Matn Kengligi -->
          <div class="inline-layout-group">
            <div class="inline-layout-header">
              <span class="inline-layout-label">🌟 Hero Matn Kengligi</span>
              <span class="inline-layout-badge" id="valHeroMaxWidth">820px</span>
            </div>
            <input type="range" class="inline-size-slider" id="sliderHeroMaxWidth" min="600" max="1100" value="820">
          </div>
        </div>

        <div style="display:grid; grid-template-columns: 1fr 1fr; gap:10px;">
          <!-- 6. Statistika Kartasi Kengligi -->
          <div class="inline-layout-group">
            <div class="inline-layout-header">
              <span class="inline-layout-label">📊 Statistika Kartasi Kengligi</span>
              <span class="inline-layout-badge" id="valStatsMaxWidth">980px</span>
            </div>
            <input type="range" class="inline-size-slider" id="sliderStatsMaxWidth" min="760" max="1300" value="980">
          </div>

          <!-- 7. CTA Karta Kengligi -->
          <div class="inline-layout-group">
            <div class="inline-layout-header">
              <span class="inline-layout-label">📱 CTA Karta Kengligi</span>
              <span class="inline-layout-badge" id="valCtaMaxWidth">1000px</span>
            </div>
            <input type="range" class="inline-size-slider" id="sliderCtaMaxWidth" min="760" max="1300" value="1000">
          </div>
        </div>

        <div style="display:grid; grid-template-columns: 1fr 1fr; gap:10px;">
          <!-- 8. Kartalar Burchak Radiusi -->
          <div class="inline-layout-group">
            <div class="inline-layout-header">
              <span class="inline-layout-label">🔲 Burchak Radiusi</span>
              <span class="inline-layout-badge" id="valCardRadius">24px</span>
            </div>
            <input type="range" class="inline-size-slider" id="sliderCardRadius" min="8" max="40" value="24">
          </div>

          <!-- 9. Kartalar Oralig'i -->
          <div class="inline-layout-group">
            <div class="inline-layout-header">
              <span class="inline-layout-label">🧩 Kartalar Oralig'i</span>
              <span class="inline-layout-badge" id="valCardGap">28px</span>
            </div>
            <input type="range" class="inline-size-slider" id="sliderCardGap" min="14" max="48" value="28">
          </div>
        </div>

        <!-- Bottom Actions -->
        <div style="display:flex; justify-content:space-between; align-items:center; margin-top:16px; padding-top:14px; border-top:1px solid #f1f5f9;">
          <button type="button" id="layoutResetBtn" style="padding:7px 12px; font-size:12px; border-radius:6px; background:#f1f5f9; border:1px solid #cbd5e1; cursor:pointer;">
            🔄 Birlamchi O'lchamlar
          </button>
          <div style="display:flex; gap:8px;">
            <button type="button" id="layoutCloseDoneBtn" style="padding:7px 14px; font-size:12px; border-radius:6px; background:#e2e8f0; border:none; cursor:pointer;">
              Yopish
            </button>
            <button type="button" class="btn-editor-action btn-editor-save" id="layoutSaveNowBtn" style="padding:7px 16px; font-size:12px; border-radius:6px;">
              💾 Saqlash
            </button>
          </div>
        </div>

      </div>
    `;
    document.body.appendChild(layoutModalBackdrop);

    // Event listeners
    layoutModalBackdrop.querySelector('#layoutModalCloseBtn').addEventListener('click', closeLayoutModal);
    layoutModalBackdrop.querySelector('#layoutCloseDoneBtn').addEventListener('click', closeLayoutModal);
    layoutModalBackdrop.addEventListener('click', (e) => {
      if (e.target === layoutModalBackdrop) closeLayoutModal();
    });

    layoutModalBackdrop.querySelector('#layoutSaveNowBtn').addEventListener('click', () => {
      closeLayoutModal();
      saveAllInPlaceChanges();
    });

    // Preset buttons
    layoutModalBackdrop.querySelectorAll('.btn-layout-preset').forEach(btn => {
      btn.addEventListener('click', () => {
        const val = btn.dataset.w;
        applyLayoutProperty('--container-max-width', val);
        document.getElementById('valContainerMaxWidth').textContent = val;
        if (val !== '100%') {
          document.getElementById('sliderContainerMaxWidth').value = parseInt(val, 10);
        }
        markUnsaved();
      });
    });

    // Helper to connect slider
    function bindSlider(sliderId, badgeId, cssVar, unit) {
      const slider = layoutModalBackdrop.querySelector('#' + sliderId);
      const badge = layoutModalBackdrop.querySelector('#' + badgeId);
      if (!slider || !badge) return;
      slider.addEventListener('input', (e) => {
        const val = e.target.value + unit;
        badge.textContent = val;
        applyLayoutProperty(cssVar, val);
        markUnsaved();
      });
    }

    bindSlider('sliderContainerMaxWidth', 'valContainerMaxWidth', '--container-max-width', 'px');
    bindSlider('sliderContainerPadding', 'valContainerPadding', '--container-padding', 'px');
    bindSlider('sliderSectionSpacing', 'valSectionSpacing', '--section-spacing-y', 'px');
    bindSlider('sliderNavMaxWidth', 'valNavMaxWidth', '--nav-max-width', 'px');
    bindSlider('sliderHeroMaxWidth', 'valHeroMaxWidth', '--hero-content-max-width', 'px');
    bindSlider('sliderStatsMaxWidth', 'valStatsMaxWidth', '--stats-card-max-width', 'px');
    bindSlider('sliderCtaMaxWidth', 'valCtaMaxWidth', '--cta-card-max-width', 'px');
    bindSlider('sliderCardRadius', 'valCardRadius', '--card-border-radius', 'px');
    bindSlider('sliderCardGap', 'valCardGap', '--card-gap', 'px');

    // Reset button
    layoutModalBackdrop.querySelector('#layoutResetBtn').addEventListener('click', () => {
      applyLayoutProperty('--container-max-width', '1180px');
      applyLayoutProperty('--container-padding', '24px');
      applyLayoutProperty('--section-spacing-y', '85px');
      applyLayoutProperty('--nav-max-width', '1040px');
      applyLayoutProperty('--hero-content-max-width', '820px');
      applyLayoutProperty('--stats-card-max-width', '980px');
      applyLayoutProperty('--cta-card-max-width', '1000px');
      applyLayoutProperty('--card-border-radius', '24px');
      applyLayoutProperty('--card-gap', '28px');
      syncLayoutModalInputsFromCss();
      markUnsaved();
      showInlineToast("Konteyner o'lchamlari birlamchi holatga qaytarildi");
    });
  }

  function applyLayoutProperty(prop, val) {
    document.documentElement.style.setProperty(prop, val);
  }

  function syncLayoutModalInputsFromCss() {
    if (!layoutModalBackdrop) return;
    const style = getComputedStyle(document.documentElement);

    function updateItem(sliderId, badgeId, cssVar, defaultVal) {
      let val = document.documentElement.style.getPropertyValue(cssVar) || style.getPropertyValue(cssVar).trim() || defaultVal;
      const badge = layoutModalBackdrop.querySelector('#' + badgeId);
      const slider = layoutModalBackdrop.querySelector('#' + sliderId);
      if (badge) badge.textContent = val;
      if (slider && val.endsWith('px')) {
        slider.value = parseInt(val, 10);
      }
    }

    updateItem('sliderContainerMaxWidth', 'valContainerMaxWidth', '--container-max-width', '1180px');
    updateItem('sliderContainerPadding', 'valContainerPadding', '--container-padding', '24px');
    updateItem('sliderSectionSpacing', 'valSectionSpacing', '--section-spacing-y', '85px');
    updateItem('sliderNavMaxWidth', 'valNavMaxWidth', '--nav-max-width', '1040px');
    updateItem('sliderHeroMaxWidth', 'valHeroMaxWidth', '--hero-content-max-width', '820px');
    updateItem('sliderStatsMaxWidth', 'valStatsMaxWidth', '--stats-card-max-width', '980px');
    updateItem('sliderCtaMaxWidth', 'valCtaMaxWidth', '--cta-card-max-width', '1000px');
    updateItem('sliderCardRadius', 'valCardRadius', '--card-border-radius', '24px');
    updateItem('sliderCardGap', 'valCardGap', '--card-gap', '28px');
  }

  function openLayoutModal() {
    createLayoutModal();
    syncLayoutModalInputsFromCss();
    layoutModalBackdrop.classList.add('open');
  }

  function closeLayoutModal() {
    if (layoutModalBackdrop) {
      layoutModalBackdrop.classList.remove('open');
    }
  }

  // Boshlang'ich initsializatsiya
  function init() {
    injectEditorStyles();
    createTopBar();
    createLayoutModal();
    markEditableElements();
    if (window.location.hash === '#open-layout') {
      setTimeout(openLayoutModal, 300);
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

})();
