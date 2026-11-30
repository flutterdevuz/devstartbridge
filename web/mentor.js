/**
 * DevStartBridge - Mentor Portal JavaScript
 */

function getMentorApiBase() {
  const loc = window.location;
  if (loc.hostname.endsWith('devstartbridge.uz')) {
    return `${loc.protocol}//api.devstartbridge.uz/api/v1/mentor`;
  }
  if (loc.hostname.endsWith('localhost')) {
    return `${loc.protocol}//api.localhost:${loc.port || '8000'}/api/v1/mentor`;
  }
  if (loc.protocol.startsWith('http')) {
    return '/api/v1/mentor';
  }
  return 'https://api.devstartbridge.uz/api/v1/mentor';
}
function getApiHostBase() {
  const loc = window.location;
  if (loc.hostname.endsWith('devstartbridge.uz')) {
    return `${loc.protocol}//api.devstartbridge.uz`;
  }
  if (loc.hostname.endsWith('localhost')) {
    return `${loc.protocol}//api.localhost:${loc.port || '8000'}`;
  }
  return '';
}
const API_BASE = getMentorApiBase();
const API_HOST = getApiHostBase();
let cachedProjects = [];

// -------------------------------------------------------------
// AUTH & HEADERS (QAT'IY PAROL TALAB QILUVCHI MUSTAQIL SESSIYA)
// -------------------------------------------------------------
function getAuthToken() {
  return sessionStorage.getItem('devstart_mentor_token') || '';
}

function getAuthHeaders() {
  const headers = { 'Content-Type': 'application/json' };
  const token = getAuthToken();
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  return headers;
}

function redirectToMainSite(e) {
  if (e && e.preventDefault) e.preventDefault();
  const host = window.location.hostname;
  if (host.includes('localhost') || host.includes('127.0.0.1')) {
    window.location.href = window.location.protocol + '//localhost:' + (window.location.port || '8000') + '/';
  } else {
    const parts = host.split('.');
    if (parts.length > 2) {
      parts.shift();
      window.location.href = window.location.protocol + '//' + parts.join('.') + '/';
    } else {
      window.location.href = '/';
    }
  }
}
window.redirectToMainSite = redirectToMainSite;

function showManagerLoginOverlay() {
  document.body.classList.remove('authenticated');
  const overlay = document.getElementById('managerLoginOverlay');
  if (overlay) overlay.style.display = 'flex';
}

function hideManagerLoginOverlay() {
  const overlay = document.getElementById('managerLoginOverlay');
  if (overlay) overlay.style.display = 'none';
}

async function handleManagerLoginSubmit(e) {
  e.preventDefault();
  const phone = document.getElementById('loginManagerPhone').value.trim();
  const pwdInput = document.getElementById('loginManagerPassword');
  const password = pwdInput ? pwdInput.value : '';

  if (!phone || !password) {
    showToast("Telefon raqami yoki Gmail va parolni kiriting", "error");
    return;
  }

  try {
    const res = await fetch(`${API_HOST}/api/v1/admin/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: phone, login: phone, phone: phone, password: password })
    });

    if (!res.ok) {
      // Login yoki parol noto'g'ri bo'lsa yoki ruxsat etilmagan bo'lsa: darhol 404 ga o'tsin avto
      window.location.replace(window.location.hostname.endsWith('devstartbridge.uz') ? "https://devstartbridge.uz/404" : "/404");
      return;
    }

    const data = await res.json();
    sessionStorage.setItem('devstart_mentor_token', data.access_token);
    document.body.classList.add('authenticated');
    hideManagerLoginOverlay();
    showToast(`Xush kelibsiz, ${data.user?.full_name || 'Mentor / Menejer'}!`, "success");
    loadAllMentorData();
  } catch (err) {
    window.location.replace(window.location.hostname.endsWith('devstartbridge.uz') ? "https://devstartbridge.uz/404" : "/404");
  }
}

// -------------------------------------------------------------
// TOAST NOTIFICATIONS
// -------------------------------------------------------------
function showToast(message, type = 'info') {
  const container = document.getElementById('toastContainer');
  if (!container) return;

  const toast = document.createElement('div');
  toast.className = `toast-item toast-${type}`;
  toast.innerHTML = `
    <div style="font-size:16px;">${type === 'success' ? '✅' : type === 'error' ? '✕' : 'ℹ️'}</div>
    <div style="flex:1;">${escapeHtml(message)}</div>
  `;
  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateY(10px)';
    setTimeout(() => toast.remove(), 250);
  }, 4000);
}

function escapeHtml(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}

function formatDate(isoStr) {
  if (!isoStr) return '-';
  try {
    const d = new Date(isoStr);
    return d.toLocaleString('uz-UZ', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  } catch (e) {
    return isoStr;
  }
}

// -------------------------------------------------------------
// NAVIGATION TABS
// -------------------------------------------------------------
document.addEventListener('DOMContentLoaded', () => {
  setupNavigation();
  initManagerAuth();
});

async function initManagerAuth() {
  // Eski qoldiq tokenlarni tozalash (har bir mustaqil kirishda parol so'ralishi uchun)
  localStorage.removeItem('devstart_mentor_token');
  const token = getAuthToken();
  if (!token) {
    document.body.classList.remove('authenticated');
    showManagerLoginOverlay();
    return;
  }

  try {
    const res = await fetch(`${API_BASE}/me`, { headers: getAuthHeaders() });
    if (res.ok) {
      document.body.classList.add('authenticated');
      hideManagerLoginOverlay();
      loadAllMentorData();
    } else {
      document.body.classList.remove('authenticated');
      sessionStorage.removeItem('devstart_mentor_token');
      if (res.status === 403) {
        alert("Ruxsat berilmagan hisob! Siz asosiy saytga yo'naltirilmoqdasiz.");
        window.location.href = window.location.hostname.endsWith('devstartbridge.uz') ? "https://devstartbridge.uz/" : "/";
        return;
      }
      showManagerLoginOverlay();
    }
  } catch (e) {
    document.body.classList.remove('authenticated');
    sessionStorage.removeItem('devstart_mentor_token');
    showManagerLoginOverlay();
  }
}

function setupNavigation() {
  const navItems = document.querySelectorAll('.sidebar-nav-item');
  navItems.forEach(item => {
    item.addEventListener('click', (e) => {
      e.preventDefault();
      const tabId = item.getAttribute('data-tab');
      if (!tabId) return;

      navItems.forEach(n => n.classList.remove('active'));
      item.classList.add('active');

      document.querySelectorAll('.admin-tab').forEach(t => t.classList.remove('active'));
      const activeTab = document.getElementById(`tab-${tabId}`);
      if (activeTab) activeTab.classList.add('active');

      // Update Page Title
      const titles = {
        'dashboard': 'Mentor Boshqaruv Paneli',
        'startups': 'Mening Startaplarim (Nazoratdagi Loyihalar)',
        'sessions': 'Konsultatsiyalar va Uchrashuvlar Taqvim',
        'evaluations': 'Startap Diagnostikasi va Pitch Deck Baholari',
        'tasks': 'Roadmap Topshiriqlari & Harakat Rejasi',
        'notifications': 'Startaplarga Xabarnomalar & AI Maslahat',
        'profile': 'Mentor Profili & Sozlamalar'
      };
      const titleEl = document.getElementById('topbarPageTitle');
      if (titleEl) titleEl.textContent = titles[tabId] || 'Mentor Paneli';

      // Tab specific refresh
      if (tabId === 'startups') loadMentorStartups();
      if (tabId === 'sessions') loadMentorSessions();
      if (tabId === 'evaluations') loadMentorEvaluations();
      if (tabId === 'tasks') loadMentorTasks();
      if (tabId === 'notifications') loadMentorNotificationRecipients();
      if (tabId === 'profile') loadMentorProfile();
    });
  });
}

async function loadAllMentorData() {
  await Promise.all([
    loadMentorProfile(),
    loadMentorDashboard(),
    loadMentorStartups(),
    loadMentorSessions(),
    loadMentorTasks()
  ]);
}

// -------------------------------------------------------------
// 1. PROFILE & ME
// -------------------------------------------------------------
async function loadMentorProfile() {
  try {
    const res = await fetch(`${API_BASE}/me`, { headers: getAuthHeaders() });
    if (!res.ok) return;
    const data = await res.json();
    
    // Update Topbar
    const mentorName = data.user?.full_name || 'Dr. Alisher Narzullayev';
    const nameEl = document.getElementById('topbarMentorName');
    if (nameEl) nameEl.textContent = mentorName;
    const avatarEl = document.getElementById('topbarMentorAvatar');
    if (avatarEl) avatarEl.textContent = mentorName.charAt(0).toUpperCase();
    const roleEl = document.getElementById('topbarMentorRole');
    if (roleEl && data.user?.role) roleEl.textContent = data.user.role;

    // Fill Profile Form
    const p = data.profile || {};
    if (document.getElementById('profTitle')) document.getElementById('profTitle').value = p.title || '';
    if (document.getElementById('profCompany')) document.getElementById('profCompany').value = p.company || '';
    if (document.getElementById('profExpYears')) document.getElementById('profExpYears').value = p.experience_years || 5;
    if (document.getElementById('profRate')) document.getElementById('profRate').value = p.hourly_rate || 0;
    if (document.getElementById('profExpertise')) {
      document.getElementById('profExpertise').value = Array.isArray(p.expertise) ? p.expertise.join(', ') : (p.expertise || '');
    }
    if (document.getElementById('profBio')) document.getElementById('profBio').value = p.bio || '';
    if (document.getElementById('profLinkedin')) document.getElementById('profLinkedin').value = p.linkedin_url || '';
    if (document.getElementById('profTelegram')) document.getElementById('profTelegram').value = p.telegram_url || '';

    // Update KPI rating
    const ratingEl = document.getElementById('kpiMentorRating');
    if (ratingEl) ratingEl.textContent = (p.rating || 5.0).toFixed(1);
    const revEl = document.getElementById('kpiReviewsCount');
    if (revEl) revEl.textContent = `${p.reviews_count || 12} ta startap bahosi`;
  } catch (err) {
    console.error('Error loading mentor profile:', err);
  }
}

async function handleMentorProfileSubmit(e) {
  e.preventDefault();
  const expertiseRaw = document.getElementById('profExpertise').value;
  const expertiseArr = expertiseRaw.split(',').map(s => s.trim()).filter(Boolean);

  const payload = {
    title: document.getElementById('profTitle').value.trim(),
    company: document.getElementById('profCompany').value.trim(),
    experience_years: parseFloat(document.getElementById('profExpYears').value) || 0,
    hourly_rate: parseFloat(document.getElementById('profRate').value) || 0,
    expertise: expertiseArr,
    bio: document.getElementById('profBio').value.trim(),
    linkedin_url: document.getElementById('profLinkedin').value.trim(),
    telegram_url: document.getElementById('profTelegram').value.trim()
  };

  try {
    const res = await fetch(`${API_BASE}/profile`, {
      method: 'PUT',
      headers: getAuthHeaders(),
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error("Profilni saqlashda xatolik");
    showToast("Mentor profili muvaffaqiyatli saqlandi!", "success");
    await loadMentorProfile();
  } catch (err) {
    showToast(err.message, "error");
  }
}

// -------------------------------------------------------------
// 2. DASHBOARD
// -------------------------------------------------------------
async function loadMentorDashboard() {
  try {
    const res = await fetch(`${API_BASE}/dashboard`, { headers: getAuthHeaders() });
    if (!res.ok) return;
    const data = await res.json();

    // KPIs
    const k = data.kpis || {};
    if (document.getElementById('kpiStartupsCount')) document.getElementById('kpiStartupsCount').textContent = k.assigned_startups || 0;
    if (document.getElementById('kpiUpcomingCount')) document.getElementById('kpiUpcomingCount').textContent = k.upcoming_sessions || 0;
    if (document.getElementById('kpiCompletedCount')) document.getElementById('kpiCompletedCount').textContent = k.completed_sessions || 0;
    if (document.getElementById('navCountStartups')) document.getElementById('navCountStartups').textContent = k.assigned_startups || 0;
    if (document.getElementById('navCountSessions')) document.getElementById('navCountSessions').textContent = k.upcoming_sessions || 0;
    if (document.getElementById('navCountTasks')) document.getElementById('navCountTasks').textContent = k.pending_action_items || 0;

    // Render Upcoming Sessions
    const sessionsBox = document.getElementById('dashboardUpcomingSessionsContainer');
    if (sessionsBox) {
      const sessions = data.upcoming_sessions || [];
      if (sessions.length === 0) {
        sessionsBox.innerHTML = `
          <div style="text-align:center; padding:30px 10px; color:var(--text-muted);">
            <div style="font-size:32px; margin-bottom:8px;">📅</div>
            <div>Yaqin kunlarda rejalashtirilgan konsultatsiyalar yo'q</div>
            <button class="btn-xs-preset" style="margin-top:12px;" onclick="openSessionModal()">+ Yangi Sessiya Belgilash</button>
          </div>
        `;
      } else {
        sessionsBox.innerHTML = sessions.map(s => `
          <div class="session-card status-${s.status}" style="margin-bottom:12px;">
            <div style="display:flex; justify-content:space-between; align-items:flex-start;">
              <div>
                <span class="status-badge busy" style="font-size:10px; padding:2px 6px;">${escapeHtml(s.project_title)}</span>
                <h4 style="font-size:14px; font-weight:700; color:var(--text-main); margin-top:4px;">${escapeHtml(s.topic)}</h4>
                <div style="font-size:12px; color:var(--text-muted); margin-top:2px;">
                  Asoschi: <b>${escapeHtml(s.founder_name)}</b> (${s.duration_minutes} daqiqa)
                </div>
              </div>
              <span class="status-badge ${s.status === 'CONFIRMED' ? 'available' : 'busy'}" style="font-size:11px;">
                ${s.status === 'CONFIRMED' ? '● Tasdiqlangan' : '● Kutilmoqda'}
              </span>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center; margin-top:8px; border-top:1px dashed var(--admin-border); padding-top:8px;">
              <div style="font-size:12px; color:var(--text-muted);">
                🕒 ${formatDate(s.meeting_date)}
              </div>
              <div style="display:flex; gap:6px;">
                ${s.meeting_link ? `
                  <a href="${s.meeting_link}" target="_blank" class="btn-meet">
                    📹 Google Meet
                  </a>
                ` : ''}
                <button class="btn-xs-preset" onclick="openSessionNotesModal(${s.id})" title="Xulosalar">
                  📝 Eslatma
                </button>
              </div>
            </div>
          </div>
        `).join('');
      }
    }

    // Render Recent Evaluations
    const evalsBox = document.getElementById('dashboardRecentEvalsContainer');
    if (evalsBox) {
      const evals = data.recent_evaluations || [];
      if (evals.length === 0) {
        evalsBox.innerHTML = `
          <div style="text-align:center; padding:30px 10px; color:var(--text-muted);">
            <div style="font-size:32px; margin-bottom:8px;">📝</div>
            <div>Hozircha baholangan startaplar mavjud emas</div>
            <button class="btn-xs-preset" style="margin-top:12px;" onclick="openEvaluationModal()">+ Startapni Baholash</button>
          </div>
        `;
      } else {
        evalsBox.innerHTML = evals.map(ev => `
          <div style="padding:12px; border:1px solid var(--admin-border); border-radius:var(--radius-sm); margin-bottom:10px; background:#ffffff;">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
              <b style="font-size:13px; color:var(--text-main);">${escapeHtml(ev.project_title)}</b>
              <span style="font-size:13px; font-weight:800; color:#059669; background:#ecfdf5; padding:2px 8px; border-radius:6px;">
                ⭐ ${ev.total_score}/10
              </span>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <span class="verdict-badge verdict-${ev.verdict}">
                ${formatVerdict(ev.verdict)}
              </span>
              <span style="font-size:11px; color:var(--text-muted);">${formatDate(ev.created_at)}</span>
            </div>
          </div>
        `).join('');
      }
    }

  } catch (err) {
    console.error('Error loading mentor dashboard:', err);
  }
}

function formatVerdict(v) {
  if (v === 'READY_FOR_INVESTMENT') return '✅ Investitsiyaga tayyor';
  if (v === 'NEEDS_MVP_REFINEMENT') return '⚠️ MVP takomillashtirish';
  if (v === 'PIVOT_RECOMMENDED') return '🔄 Pivot tavsiya etiladi';
  return v;
}

// -------------------------------------------------------------
// 3. STARTUPLAR (PROJECTS)
// -------------------------------------------------------------
async function loadMentorStartups() {
  try {
    const search = document.getElementById('filterStartupSearch')?.value || '';
    const stage = document.getElementById('filterStartupStage')?.value || 'ALL';
    
    let url = `${API_BASE}/projects?stage=${stage}`;
    if (search) url += `&search=${encodeURIComponent(search)}`;

    const res = await fetch(url, { headers: getAuthHeaders() });
    if (!res.ok) return;
    const projects = await res.json();
    cachedProjects = projects;

    // Update modal select dropdowns
    updateProjectsDropdowns(projects);

    const tbody = document.getElementById('startupsTableBody');
    if (!tbody) return;

    if (projects.length === 0) {
      tbody.innerHTML = `<tr><td colspan="7" style="text-align:center; padding:30px; color:var(--text-muted);">Mos keluvchi startaplar topilmadi</td></tr>`;
      return;
    }

    tbody.innerHTML = projects.map(p => `
      <tr>
        <td>
          <div style="font-weight:700; color:var(--text-main); font-size:14px;">${escapeHtml(p.title)}</div>
          <div style="font-size:11px; color:var(--text-muted); max-width:240px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">
            ${escapeHtml(p.description || '-')}
          </div>
        </td>
        <td>
          <span class="status-badge" style="background:#f1f5f9; color:#334155;">${escapeHtml(p.category || 'General')}</span>
        </td>
        <td>
          <span class="status-badge busy" style="font-size:11px;">${escapeHtml(p.stage)}</span>
        </td>
        <td>
          <div style="font-weight:600; font-size:13px;">${escapeHtml(p.founder?.full_name || 'Noma\'lum')}</div>
          <div style="font-size:11px; color:var(--text-muted);">${escapeHtml(p.founder?.phone || p.founder?.email || '')}</div>
        </td>
        <td style="min-width:140px;">
          <div style="display:flex; justify-content:space-between; font-size:11px; font-weight:600;">
            <span>${p.action_items_progress?.done || 0} / ${p.action_items_progress?.total || 0} vazifa</span>
            <span style="color:#059669;">${p.action_items_progress?.percent || 0}%</span>
          </div>
          <div class="progress-bar-container">
            <div class="progress-bar-fill" style="width: ${p.action_items_progress?.percent || 0}%;"></div>
          </div>
        </td>
        <td>
          ${p.evaluation ? `
            <span style="font-weight:800; color:#059669; font-size:12px; background:#ecfdf5; padding:3px 8px; border-radius:6px; border:1px solid #a7f3d0;">
              ⭐ ${p.evaluation.total_score}/10
            </span>
          ` : `
            <span style="font-size:11px; color:var(--text-muted); font-style:italic;">Baholanmagan</span>
          `}
        </td>
        <td style="text-align:right;">
          <div style="display:inline-flex; gap:6px;">
            <button class="btn-xs-preset" onclick="openProjectDetailModal(${p.id})" title="Batafsil Diagnostika">
              🔍 Diagnostika
            </button>
            <button class="btn-xs-preset" onclick="openSessionModal(${p.id})" title="Konsultatsiya belgilash" style="color:var(--mentor-primary); border-color:#ddd6fe;">
              📅 Sessiya
            </button>
            <button class="btn-xs-preset" onclick="openEvaluationModal(${p.id})" title="Startapni Baholash" style="color:#059669; border-color:#a7f3d0;">
              📝 Baholash
            </button>
          </div>
        </td>
      </tr>
    `).join('');

  } catch (err) {
    console.error('Error loading mentor startups:', err);
  }
}

function handleStartupFilter() {
  loadMentorStartups();
}

function updateProjectsDropdowns(projects) {
  const options = projects.map(p => `<option value="${p.id}">${escapeHtml(p.title)} (${p.stage})</option>`).join('');
  
  const sessSel = document.getElementById('sessionProjectId');
  if (sessSel) sessSel.innerHTML = options;

  const actSel = document.getElementById('actionProjectId');
  if (actSel) actSel.innerHTML = options;

  const evalSel = document.getElementById('evalProjectId');
  if (evalSel) evalSel.innerHTML = options;
}

// -------------------------------------------------------------
// 4. SESSIYALAR (SESSIONS)
// -------------------------------------------------------------
async function loadMentorSessions() {
  try {
    const status = document.getElementById('filterSessionStatus')?.value || 'ALL';
    const res = await fetch(`${API_BASE}/sessions?status_filter=${status}`, { headers: getAuthHeaders() });
    if (!res.ok) return;
    const sessions = await res.json();

    const tbody = document.getElementById('sessionsTableBody');
    if (!tbody) return;

    if (sessions.length === 0) {
      tbody.innerHTML = `<tr><td colspan="6" style="text-align:center; padding:30px; color:var(--text-muted);">Sessiyalar topilmadi</td></tr>`;
      return;
    }

    tbody.innerHTML = sessions.map(s => `
      <tr>
        <td style="font-size:12px; font-weight:600; color:var(--text-main);">
          🕒 ${formatDate(s.meeting_date)}
          <div style="font-size:11px; color:var(--text-muted); font-weight:normal;">${s.duration_minutes} daqiqa</div>
        </td>
        <td>
          <div style="font-weight:700; color:var(--text-main); font-size:13px;">${escapeHtml(s.project_title)}</div>
          <div style="font-size:11px; color:var(--text-muted);">${escapeHtml(s.founder_name)} (${escapeHtml(s.founder_email || '')})</div>
        </td>
        <td>
          <div style="font-size:13px; font-weight:600;">${escapeHtml(s.topic)}</div>
          ${s.founder_goals ? `<div style="font-size:11px; color:var(--text-muted); font-style:italic;">"${escapeHtml(s.founder_goals)}"</div>` : ''}
        </td>
        <td>
          ${s.meeting_link ? `
            <a href="${s.meeting_link}" target="_blank" class="btn-meet" style="font-size:11px; padding:4px 8px;">
              📹 Google Meet
            </a>
          ` : '-'}
        </td>
        <td>
          <span class="status-badge ${s.status === 'CONFIRMED' ? 'available' : s.status === 'COMPLETED' ? 'offline' : 'busy'}" style="font-size:11px;">
            ${s.status === 'CONFIRMED' ? '● Tasdiqlangan' : s.status === 'COMPLETED' ? '✓ Yakunlangan' : s.status === 'CANCELLED' ? '✕ Bekor qilingan' : '● Kutilmoqda'}
          </span>
        </td>
        <td style="text-align:right;">
          <div style="display:inline-flex; gap:6px;">
            ${s.status !== 'COMPLETED' ? `
              <button class="btn-xs-preset" onclick="updateSessionStatus(${s.id}, 'COMPLETED')" title="Sessiyani yakunlash" style="color:#059669; border-color:#a7f3d0;">
                ✓ Yakunlash
              </button>
            ` : ''}
            <button class="btn-xs-preset" onclick="openSessionNotesModal(${s.id})" title="Mentor xulosalarini yozish">
              📝 Eslatma
            </button>
            ${s.status !== 'CANCELLED' && s.status !== 'COMPLETED' ? `
              <button class="btn-xs-preset" onclick="updateSessionStatus(${s.id}, 'CANCELLED')" title="Bekor qilish" style="color:#ef4444; border-color:#fecaca;">
                ✕
              </button>
            ` : ''}
          </div>
        </td>
      </tr>
    `).join('');

  } catch (err) {
    console.error('Error loading mentor sessions:', err);
  }
}

async function updateSessionStatus(sessionId, status) {
  try {
    const res = await fetch(`${API_BASE}/sessions/${sessionId}/status?status_val=${status}`, {
      method: 'PATCH',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error("Sessiya holatini o'zgartirishda xatolik");
    showToast(`Sessiya '${status}' holatiga o'tkazildi`, "success");
    await loadMentorSessions();
    await loadMentorDashboard();
  } catch (err) {
    showToast(err.message, "error");
  }
}

// -------------------------------------------------------------
// 5. EVALUATIONS (BAHOLASH)
// -------------------------------------------------------------
async function loadMentorEvaluations() {
  try {
    const res = await fetch(`${API_BASE}/projects`, { headers: getAuthHeaders() });
    if (!res.ok) return;
    const projects = await res.json();

    const container = document.getElementById('evaluationsCardsContainer');
    if (!container) return;

    let hasEvals = false;
    let html = '<div style="display:grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap:20px;">';

    for (const p of projects) {
      if (p.evaluation) {
        hasEvals = true;
        html += `
          <div class="table-card" style="padding:20px; display:flex; flex-direction:column; justify-content:space-between;">
            <div>
              <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:12px;">
                <div>
                  <h3 style="font-size:16px; font-weight:700; color:var(--text-main);">${escapeHtml(p.title)}</h3>
                  <span class="status-badge busy" style="font-size:10px; padding:2px 6px;">${escapeHtml(p.category)} • ${p.stage}</span>
                </div>
                <div style="font-size:16px; font-weight:800; color:#059669; background:#ecfdf5; padding:4px 10px; border-radius:8px; border:1px solid #a7f3d0;">
                  ⭐ ${p.evaluation.total_score}/10
                </div>
              </div>

              <div style="margin-bottom:14px;">
                <span class="verdict-badge verdict-${p.evaluation.verdict}">
                  ${formatVerdict(p.evaluation.verdict)}
                </span>
              </div>

              <p style="font-size:12px; color:var(--text-muted); line-height:1.5; margin-bottom:16px;">
                ${escapeHtml(p.description || p.problem_statement || '')}
              </p>
            </div>

            <div style="border-top:1px solid var(--admin-border); padding-top:12px; display:flex; justify-content:space-between; align-items:center;">
              <span style="font-size:12px; color:var(--text-muted);">Asoschi: <b>${escapeHtml(p.founder?.full_name)}</b></span>
              <button class="btn-xs-preset" onclick="openProjectDetailModal(${p.id})">🔍 To'liq Tahlil</button>
            </div>
          </div>
        `;
      }
    }
    html += '</div>';

    if (!hasEvals) {
      container.innerHTML = `
        <div style="text-align:center; padding:40px; color:var(--text-muted);">
          <div style="font-size:40px; margin-bottom:10px;">📊</div>
          <h3>Hozircha startap diagnostikasi baholari berilmagan</h3>
          <p style="font-size:13px; margin-top:6px;">Startaplarning jamoa, bozor, texnologiya va biznes modellarini 10 ballik tizimda baholang.</p>
          <button class="btn-primary" style="margin-top:16px; background:var(--mentor-primary); border-color:var(--mentor-primary);" onclick="openEvaluationModal()">
            + Birinchi Startapni Baholash
          </button>
        </div>
      `;
    } else {
      container.innerHTML = html;
    }

  } catch (err) {
    console.error('Error loading evaluations:', err);
  }
}

// -------------------------------------------------------------
// 6. ROADMAP & TOP SHIRIQLAR (TASKS)
// -------------------------------------------------------------
async function loadMentorTasks() {
  try {
    const res = await fetch(`${API_BASE}/projects`, { headers: getAuthHeaders() });
    if (!res.ok) return;
    const projects = await res.json();

    const container = document.getElementById('actionItemsContainer');
    if (!container) return;

    let allTasksHtml = '';
    let totalTasksFound = 0;

    for (const p of projects) {
      // Get project details to fetch tasks
      const pRes = await fetch(`${API_BASE}/projects/${p.id}`, { headers: getAuthHeaders() });
      if (!pRes.ok) continue;
      const detail = await pRes.json();
      const tasks = detail.action_items || [];

      if (tasks.length > 0) {
        totalTasksFound += tasks.length;
        allTasksHtml += `
          <div style="margin-bottom:24px; background:#f8fafc; border:1px solid var(--admin-border); border-radius:var(--radius-md); padding:16px;">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
              <div style="display:flex; align-items:center; gap:10px;">
                <h4 style="font-size:15px; font-weight:700; color:var(--text-main);">${escapeHtml(p.title)}</h4>
                <span class="status-badge busy" style="font-size:11px;">${p.stage}</span>
              </div>
              <button class="btn-xs-preset" onclick="openActionItemModal(${p.id})">+ Topshiriq</button>
            </div>

            <div>
              ${tasks.map(t => `
                <div class="action-item-row ${t.status === 'DONE' ? 'done' : ''}">
                  <div style="display:flex; align-items:center; gap:12px; flex:1;">
                    <input type="checkbox" ${t.status === 'DONE' ? 'checked' : ''} onchange="toggleActionTaskStatus(${t.id}, this.checked)" style="width:18px; height:18px; cursor:pointer;">
                    <div>
                      <div class="task-title" style="font-size:13px; font-weight:600; color:var(--text-main);">${escapeHtml(t.title)}</div>
                      ${t.description ? `<div style="font-size:11px; color:var(--text-muted);">${escapeHtml(t.description)}</div>` : ''}
                    </div>
                  </div>
                  <div style="display:flex; align-items:center; gap:12px;">
                    ${t.due_date ? `<span style="font-size:11px; color:var(--text-muted);">Muddati: ${formatDate(t.due_date)}</span>` : ''}
                    <span class="status-badge ${t.status === 'DONE' ? 'available' : 'busy'}" style="font-size:10px;">
                      ${t.status === 'DONE' ? '✓ Bajarildi' : 'Jarayonda'}
                    </span>
                    <button class="btn-xs-preset" onclick="deleteActionItemDirect(${t.id})" style="color:var(--danger); border-color:#fecaca;" title="O'chirish">
                      🗑️
                    </button>
                  </div>
                </div>
              `).join('')}
            </div>
          </div>
        `;
      }
    }

    if (totalTasksFound === 0) {
      container.innerHTML = `
        <div style="text-align:center; padding:40px; color:var(--text-muted);">
          <div style="font-size:40px; margin-bottom:10px;">📋</div>
          <h3>Topshiriqlar va Harakat Rejasi bo'sh</h3>
          <p style="font-size:13px; margin-top:6px;">Startap jamoalari uchun CustDev, MVP testlari va marketing vazifalarini belgilang.</p>
          <button class="btn-primary" style="margin-top:16px; background:var(--mentor-primary); border-color:var(--mentor-primary);" onclick="openActionItemModal()">
            + Yangi Topshiriq Belgilash
          </button>
        </div>
      `;
    } else {
      container.innerHTML = allTasksHtml;
    }

  } catch (err) {
    console.error('Error loading tasks:', err);
  }
}

async function toggleActionTaskStatus(taskId, isChecked) {
  const newStatus = isChecked ? 'DONE' : 'TODO';
  try {
    const res = await fetch(`${API_BASE}/action-items/${taskId}/status?status_val=${newStatus}`, {
      method: 'PATCH',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error("Vazifa holatini o'zgartirib bo'lmadi");
    showToast(isChecked ? "Vazifa bajarildi deb belgilandi! 🎉" : "Vazifa qayta ochildi", "success");
    await loadMentorTasks();
    await loadMentorStartups();
  } catch (err) {
    showToast(err.message, "error");
  }
}

async function deleteActionItemDirect(taskId) {
  if (!confirm("Haqiqatan ham bu topshiriqni o'chirmoqchimisiz?")) return;
  try {
    const res = await fetch(`${API_BASE}/action-items/${taskId}`, {
      method: 'DELETE',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error("O'chirishda xatolik");
    showToast("Topshiriq o'chirildi", "info");
    await loadMentorTasks();
    await loadMentorStartups();
  } catch (err) {
    showToast(err.message, "error");
  }
}

// -------------------------------------------------------------
// 7. MODALS LOGIC
// -------------------------------------------------------------
function closeMentorModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) modal.classList.remove('active');
}

function openSessionModal(projectId = null) {
  const modal = document.getElementById('sessionModal');
  if (!modal) return;
  
  if (projectId && document.getElementById('sessionProjectId')) {
    document.getElementById('sessionProjectId').value = projectId;
  }
  
  // Default meeting date to tomorrow at 11:00
  const d = new Date();
  d.setDate(d.getDate() + 1);
  d.setHours(11, 0, 0, 0);
  const isoLocal = new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
  if (document.getElementById('sessionDate')) document.getElementById('sessionDate').value = isoLocal;

  modal.classList.add('active');
}

async function handleSessionSubmit(e) {
  e.preventDefault();
  const payload = {
    project_id: parseInt(document.getElementById('sessionProjectId').value),
    topic: document.getElementById('sessionTopic').value.trim(),
    meeting_date: document.getElementById('sessionDate').value,
    duration_minutes: parseInt(document.getElementById('sessionDuration').value),
    meeting_link: document.getElementById('sessionLink').value.trim(),
    founder_goals: document.getElementById('sessionGoals').value.trim()
  };

  try {
    const res = await fetch(`${API_BASE}/sessions`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error("Sessiyani belgilashda xatolik");
    showToast("Konsultatsiya sessiyasi muvaffaqiyatli belgilandi! 📅", "success");
    closeMentorModal('sessionModal');
    await loadMentorSessions();
    await loadMentorDashboard();
  } catch (err) {
    showToast(err.message, "error");
  }
}

async function openSessionNotesModal(sessionId) {
  const modal = document.getElementById('sessionNotesModal');
  if (!modal) return;
  document.getElementById('notesSessionId').value = sessionId;
  
  // Find current session notes
  try {
    const res = await fetch(`${API_BASE}/sessions`, { headers: getAuthHeaders() });
    if (res.ok) {
      const list = await res.json();
      const s = list.find(x => x.id === sessionId);
      document.getElementById('sessionNotesText').value = s?.mentor_notes || '';
    }
  } catch (e) {}

  modal.classList.add('active');
}

async function handleSessionNotesSubmit(e) {
  e.preventDefault();
  const sessionId = document.getElementById('notesSessionId').value;
  const notes = document.getElementById('sessionNotesText').value;

  try {
    const res = await fetch(`${API_BASE}/sessions/${sessionId}/notes`, {
      method: 'PUT',
      headers: getAuthHeaders(),
      body: JSON.stringify({ mentor_notes: notes })
    });
    if (!res.ok) throw new Error("Xulosalarni saqlashda xatolik");
    showToast("Mentor xulosasi saqlandi! 📝", "success");
    closeMentorModal('sessionNotesModal');
    await loadMentorSessions();
  } catch (err) {
    showToast(err.message, "error");
  }
}

function openActionItemModal(projectId = null) {
  const modal = document.getElementById('actionItemModal');
  if (!modal) return;
  if (projectId && document.getElementById('actionProjectId')) {
    document.getElementById('actionProjectId').value = projectId;
  }
  
  // Default deadline 7 days later
  const d = new Date();
  d.setDate(d.getDate() + 7);
  const dateStr = d.toISOString().split('T')[0];
  if (document.getElementById('actionDueDate')) document.getElementById('actionDueDate').value = dateStr;

  modal.classList.add('active');
}

async function handleActionItemSubmit(e) {
  e.preventDefault();
  const projectId = parseInt(document.getElementById('actionProjectId').value);
  const payload = {
    title: document.getElementById('actionTitle').value.trim(),
    description: document.getElementById('actionDescription').value.trim(),
    due_date: document.getElementById('actionDueDate').value ? new Date(document.getElementById('actionDueDate').value).toISOString() : null
  };

  try {
    const res = await fetch(`${API_BASE}/projects/${projectId}/action-items`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error("Vazifani belgilashda xatolik");
    showToast("Startap uchun yangi vazifa yuklandi! 📋", "success");
    closeMentorModal('actionItemModal');
    await loadMentorTasks();
    await loadMentorStartups();
    await loadMentorDashboard();
  } catch (err) {
    showToast(err.message, "error");
  }
}

function openEvaluationModal(projectId = null) {
  const modal = document.getElementById('evaluationModal');
  if (!modal) return;
  if (projectId && document.getElementById('evalProjectId')) {
    document.getElementById('evalProjectId').value = projectId;
  }
  modal.classList.add('active');
}

async function handleEvaluationSubmit(e) {
  e.preventDefault();
  const projectId = parseInt(document.getElementById('evalProjectId').value);
  const payload = {
    team_score: parseFloat(document.getElementById('evalTeamScore').value),
    market_score: parseFloat(document.getElementById('evalMarketScore').value),
    product_score: parseFloat(document.getElementById('evalProductScore').value),
    business_score: parseFloat(document.getElementById('evalBusinessScore').value),
    verdict: document.getElementById('evalVerdict').value,
    strengths: document.getElementById('evalStrengths').value.trim(),
    weaknesses: document.getElementById('evalWeaknesses').value.trim(),
    recommendations: document.getElementById('evalRecommendations').value.trim()
  };

  try {
    const res = await fetch(`${API_BASE}/projects/${projectId}/evaluate`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error("Baholashni saqlashda xatolik");
    const data = await res.json();
    showToast(data.message, "success");
    closeMentorModal('evaluationModal');
    await loadMentorEvaluations();
    await loadMentorStartups();
    await loadMentorDashboard();
  } catch (err) {
    showToast(err.message, "error");
  }
}

async function openProjectDetailModal(projectId) {
  const modal = document.getElementById('projectDetailModal');
  const body = document.getElementById('projDetailBody');
  if (!modal || !body) return;

  body.innerHTML = '<div style="text-align:center; padding:30px; color:var(--text-muted);">Yuklanmoqda...</div>';
  modal.classList.add('active');

  try {
    const res = await fetch(`${API_BASE}/projects/${projectId}`, { headers: getAuthHeaders() });
    if (!res.ok) throw new Error("Loyiha ma'lumotlarini yuklab bo'lmadi");
    const data = await res.json();
    const p = data.project || {};
    const f = data.founder || {};

    document.getElementById('projDetailTitle').textContent = `${p.title} — Diagnostika`;

    body.innerHTML = `
      <div style="margin-bottom:20px; padding:16px; background:#f8fafc; border-radius:var(--radius-md); border:1px solid var(--admin-border);">
        <div style="display:flex; justify-content:space-between; align-items:flex-start;">
          <div>
            <h2 style="font-size:18px; font-weight:800; color:var(--text-main);">${escapeHtml(p.title)}</h2>
            <div style="font-size:12px; color:var(--text-muted); margin-top:2px;">
              Yo'nalishi: <b>${escapeHtml(p.category)}</b> • Bosqich: <b>${escapeHtml(p.stage)}</b>
            </div>
          </div>
          <span class="status-badge available">● ${escapeHtml(p.status)}</span>
        </div>
        <div style="margin-top:12px; font-size:13px; color:var(--text-main); line-height:1.6;">
          ${escapeHtml(p.description || '-')}
        </div>
      </div>

      <div style="display:grid; grid-template-columns:1fr 1fr; gap:16px; margin-bottom:20px;">
        <div style="padding:14px; border:1px solid var(--admin-border); border-radius:var(--radius-sm);">
          <b style="font-size:12px; color:var(--danger);">⚠️ Hal Qilayotgan Muammosi:</b>
          <div style="font-size:12px; color:var(--text-main); margin-top:4px;">${escapeHtml(p.problem_statement || 'Kiritilmagan')}</div>
        </div>
        <div style="padding:14px; border:1px solid var(--admin-border); border-radius:var(--radius-sm);">
          <b style="font-size:12px; color:#059669;">💡 Platforma Yechimi:</b>
          <div style="font-size:12px; color:var(--text-main); margin-top:4px;">${escapeHtml(p.solution_statement || 'Kiritilmagan')}</div>
        </div>
      </div>

      <div style="padding:14px; background:#ffffff; border:1px solid var(--admin-border); border-radius:var(--radius-sm); margin-bottom:20px;">
        <b style="font-size:13px; color:var(--text-main);">👤 Asoschi (Founder):</b>
        <div style="display:flex; justify-content:space-between; align-items:center; margin-top:6px;">
          <div>
            <div style="font-size:13px; font-weight:700;">${escapeHtml(f.full_name)}</div>
            <div style="font-size:12px; color:var(--text-muted);">${escapeHtml(f.email || '')} • ${escapeHtml(f.phone || '')}</div>
          </div>
          <button class="btn-xs-preset" onclick="openSessionModal(${p.id})">📅 Konsultatsiya belgilash</button>
        </div>
      </div>

      <div style="margin-bottom:20px;">
        <h4 style="font-size:14px; font-weight:700; margin-bottom:8px;">📊 Oldingi Baholashlar:</h4>
        ${data.evaluations?.length ? data.evaluations.map(ev => `
          <div style="padding:12px; background:#ffffff; border:1px solid var(--admin-border); border-radius:var(--radius-sm); margin-bottom:8px;">
            <div style="display:flex; justify-content:space-between; margin-bottom:6px;">
              <span class="verdict-badge verdict-${ev.verdict}">${formatVerdict(ev.verdict)}</span>
              <b style="color:#059669;">⭐ ${ev.total_score}/10</b>
            </div>
            <div style="display:grid; grid-template-columns: repeat(4, 1fr); gap:8px; font-size:11px; margin-bottom:8px; background:#f8fafc; padding:6px; border-radius:4px;">
              <div>Jamoa: <b>${ev.team_score}/10</b></div>
              <div>Bozor: <b>${ev.market_score}/10</b></div>
              <div>Mahsulot: <b>${ev.product_score}/10</b></div>
              <div>Biznes: <b>${ev.business_score}/10</b></div>
            </div>
            ${ev.recommendations ? `<div style="font-size:12px; color:var(--text-muted);"><b>Tavsiya:</b> ${escapeHtml(ev.recommendations)}</div>` : ''}
          </div>
        `).join('') : '<div style="font-size:12px; color:var(--text-muted); font-style:italic;">Hozircha baholar berilmagan</div>'}
      </div>
    `;

  } catch (err) {
    body.innerHTML = `<div style="color:var(--danger); padding:20px;">${err.message}</div>`;
  }
}

// -------------------------------------------------------------
// NOTIFICATIONS & AI ADVICE
// -------------------------------------------------------------
let mentorRecipientsCache = [];

async function loadMentorNotificationRecipients() {
  const select = document.getElementById('mentorNotifRecipientSelect');
  if (!select) return;

  try {
    const res = await fetch(`${API_BASE}/notifications/recipients`, { headers: getAuthHeaders() });
    if (!res.ok) return;
    mentorRecipientsCache = await res.json();

    select.innerHTML = `
      <option value="ALL">🚀 Barcha Startap Asoschilari (${mentorRecipientsCache.length} ta loyiha)</option>
      ${mentorRecipientsCache.map(r => `
        <option value="${r.project_id}">
          ${escapeHtml(r.project_title)} — ${escapeHtml(r.founder_name)} (${r.stage})
        </option>
      `).join('')}
    `;
  } catch (err) {
    console.error("loadMentorNotificationRecipients error:", err);
  }
}

async function generateMentorAINotification() {
  const prompt = document.getElementById('mentorAiPrompt')?.value.trim() || '';
  const selVal = document.getElementById('mentorNotifRecipientSelect')?.value;
  const projectId = selVal && selVal !== 'ALL' ? parseInt(selVal) : null;
  const btn = document.getElementById('btnMentorAiGenerate');
  const originalText = btn ? btn.innerHTML : '';

  if (btn) {
    btn.disabled = true;
    btn.innerHTML = '⏳ AI Maslahat tuzmoqda...';
  }

  try {
    const res = await fetch(`${API_BASE}/notifications/ai-generate`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify({
        project_id: projectId,
        prompt: prompt || null
      })
    });

    if (!res.ok) throw new Error("AI mentor maslahatini shakllantirishda xatolik");
    const data = await res.json();

    if (document.getElementById('mentorNotifTitle')) {
      document.getElementById('mentorNotifTitle').value = data.title || '';
    }
    if (document.getElementById('mentorNotifSubtitle')) {
      document.getElementById('mentorNotifSubtitle').value = data.subtitle || 'Mentor Tahliliy Eslatmasi';
    }
    if (document.getElementById('mentorNotifMessage')) {
      document.getElementById('mentorNotifMessage').value = data.message || '';
    }
    if (document.getElementById('mentorNotifActionUrl')) {
      document.getElementById('mentorNotifActionUrl').value = data.action_url || '';
    }

    const rBox = document.getElementById('mentorAiReasoningBox');
    const rText = document.getElementById('mentorAiReasoningText');
    if (rBox && rText && data.reasoning) {
      rText.textContent = data.reasoning;
      rBox.style.display = 'block';
    }

    showToast("AI mentor maslahati tuzildi! Xabarni tekshirib yuborishingiz mumkin.", "success");
  } catch (err) {
    showToast(err.message, "error");
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = originalText;
    }
  }
}

function insertMentorTemplate() {
  const msgInput = document.getElementById('mentorNotifMessage');
  const titleInput = document.getElementById('mentorNotifTitle');
  if (titleInput && !titleInput.value) {
    titleInput.value = "DevstartBridge platformasiga xush kelibsiz!";
  }
  if (msgInput) {
    msgInput.value = "Sizning loyihangiz bo'yicha mentorlik yordamini ko'rsatishga tayyormiz. Savollaringiz yoki qiyinchiliklar bo'lsa, bemalol murojaat qiling!";
    msgInput.focus();
  }
}

async function handleSendMentorNotification(e) {
  e.preventDefault();
  const selVal = document.getElementById('mentorNotifRecipientSelect')?.value;
  const title = document.getElementById('mentorNotifTitle')?.value.trim();
  const subtitle = document.getElementById('mentorNotifSubtitle')?.value.trim();
  const message = document.getElementById('mentorNotifMessage')?.value.trim();
  const actionUrl = document.getElementById('mentorNotifActionUrl')?.value.trim();
  const btn = document.getElementById('btnSendMentorNotif');

  if (!title || !message) {
    showToast("Sarlavha va matnni kiritish shart", "error");
    return;
  }

  const isAll = selVal === 'ALL';
  const projectId = !isAll ? parseInt(selVal) : null;

  if (!confirm(isAll 
    ? "Barcha startap asoschilariga xabarnoma va Firebase Push yuborilsinmi?" 
    : "Tanlangan startap asoschisiga xabarnoma va Firebase Push yuborilsinmi?")) {
    return;
  }

  if (btn) {
    btn.disabled = true;
    btn.innerHTML = '⏳ Yuborilmoqda...';
  }

  try {
    const res = await fetch(`${API_BASE}/notifications/send`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify({
        title,
        subtitle: subtitle || 'Mentor Xabari',
        message,
        action_url: actionUrl || null,
        project_id: projectId,
        target_all_mentees: isAll
      })
    });

    if (!res.ok) {
      const errData = await res.json().catch(() => ({}));
      throw new Error(errData.detail || "Xabarnoma yuborilmadi");
    }

    const data = await res.json();
    showToast(data.message || "Xabarnoma va Push muvaffaqiyatli yetkazildi! 🚀", "success");

    document.getElementById('mentorNotifTitle').value = '';
    document.getElementById('mentorNotifSubtitle').value = '';
    document.getElementById('mentorNotifMessage').value = '';
    document.getElementById('mentorNotifActionUrl').value = '';
    const rBox = document.getElementById('mentorAiReasoningBox');
    if (rBox) rBox.style.display = 'none';

  } catch (err) {
    showToast(err.message, "error");
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = '🚀 Xabarnoma & Push Yuborish';
    }
  }
}

// -------------------------------------------------------------
// LOGOUT
// -------------------------------------------------------------
function mentorLogout() {
  if (!confirm("Menejer boshqaruv portalidan chiqmoqchimisiz?")) return;
  sessionStorage.removeItem('devstart_mentor_token');
  localStorage.removeItem('devstart_mentor_token');
  document.body.classList.remove('authenticated');
  showManagerLoginOverlay();
  showToast("Tizimdan muvaffaqiyatli chiqildi", "info");
}
