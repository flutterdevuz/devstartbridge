// ==============================================================================
// DEVSTARTBRIDGE - ADMIN DASHBOARD JAVASCRIPT
// ==============================================================================
function getAdminApiBase() {
  const loc = window.location;
  if (loc.hostname.endsWith('devstartbridge.uz')) {
    return `${loc.protocol}//api.devstartbridge.uz/api/v1/admin`;
  }
  if (loc.hostname.endsWith('localhost')) {
    return `${loc.protocol}//api.localhost:${loc.port || '8000'}/api/v1/admin`;
  }
  if (loc.protocol.startsWith('http')) {
    return '/api/v1/admin';
  }
  return 'https://api.devstartbridge.uz/api/v1/admin';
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
const API_BASE = getAdminApiBase();
const API_HOST = getApiHostBase();

// Global State
let currentTab = 'dashboard';
let specialistsData = [];
let faqsData = [];
let editingSpecialistId = null;
let editingFaqId = null;
let currentViewMode = 'grid'; // 'grid' | 'table'

// Preset Avatars for Instant Selection
const PRESET_AVATARS = [
  'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=150&auto=format&fit=crop&q=80',
  'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150&auto=format&fit=crop&q=80',
  'https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=150&auto=format&fit=crop&q=80',
  'https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=150&auto=format&fit=crop&q=80',
  'https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?w=150&auto=format&fit=crop&q=80',
  'https://images.unsplash.com/photo-1519085360753-af0119f7cbe7?w=150&auto=format&fit=crop&q=80'
];

document.addEventListener('DOMContentLoaded', () => {
  initThemeAndLanguage();
  initNavigation();
  initSearchAndFilters();
  initAvatarPresets();
  initAdminAuth();
  loadAllData();
});

// ==============================================================================
// 1. DATA LOADING
// ==============================================================================
async function loadAllData() {
  try {
    await Promise.allSettled([
      loadStats(),
      loadSpecialists(),
      loadFaqs(),
      loadProjects(),
      loadContracts(),
      loadPartners(),
      loadSiteSettings(),
      loadSupportStats(),
      loadPaymentStats()
    ]);
  } catch (err) {
    console.error("loadAllData error:", err);
  }
}

async function loadStats() {
  try {
    const res = await fetch(`${API_BASE}/stats`);
    if (!res.ok) throw new Error('Statistika yuklanmadi');
    const data = await res.json();

    document.getElementById('statSpecialists').textContent = data.total_specialists || 0;
    document.getElementById('statProjects').textContent = data.total_projects || 0;
    document.getElementById('statFaqs').textContent = data.total_faqs || 0;
    const sCont = document.getElementById('statContracts'); if (sCont) sCont.textContent = data.total_contracts || 0;
    document.getElementById('statScore').textContent = `${data.average_match_score || 92.5}%`;

    // Sidebar badges
    document.getElementById('navCountSpecialists').textContent = data.total_specialists || 0;
    document.getElementById('navCountFaqs').textContent = data.total_faqs || 0;
    document.getElementById('navCountProjects').textContent = data.total_projects || 0;
    document.getElementById('navCountContracts').textContent = data.total_contracts || 0;
    const navPart = document.getElementById('navCountPartners');
    if (navPart) navPart.textContent = data.total_partners || 0;
    const navUsers = document.getElementById('navCountUsers');
    if (navUsers) navUsers.textContent = data.total_users || 0;

    // Load Charts
    loadChartsData();

    // Render Role distribution in dashboard
    renderRoleDistribution(data.role_distribution || {});
  } catch (err) {
    console.error('Stats load error:', err);
  }
}

function renderRoleDistribution(roleDist) {
  const container = document.getElementById('roleDistList');
  if (!container) return;

  const entries = Object.entries(roleDist);
  if (entries.length === 0) {
    container.innerHTML = '<div style="color:var(--text-muted); font-size:13px;">Hozircha ma\'lumot yo\'q</div>';
    return;
  }

  const total = entries.reduce((acc, curr) => acc + curr[1], 0) || 1;
  let html = '';

  for (const [role, count] of entries) {
    const pct = Math.round((count / total) * 100);
    html += `
      <div style="margin-bottom: 12px;">
        <div style="display:flex; justify-content:space-between; font-size:13px; font-weight:600; margin-bottom:4px;">
          <span>${escapeHtml(role)}</span>
          <span style="color:var(--primary); font-weight:700;">${count} ta (${pct}%)</span>
        </div>
        <div style="width:100%; height:8px; background:#f1f5f9; border-radius:999px; overflow:hidden;">
          <div style="width:${pct}%; height:100%; background:linear-gradient(90deg, #38bdf8, #0284c7); border-radius:999px;"></div>
        </div>
      </div>
    `;
  }
  container.innerHTML = html;
}

// ==============================================================================
// 2. SPECIALISTS (MUTAXASSISLAR)
// ==============================================================================
let specAbortCtrl = null;
async function loadSpecialists() {
  if (specAbortCtrl) { try { specAbortCtrl.abort(); } catch(e){} }
  specAbortCtrl = new AbortController();
  try {
    const search = document.getElementById('searchInput')?.value || '';
    const role = document.getElementById('roleFilter')?.value || '';
    const exp = document.getElementById('expFilter')?.value || '';

    const params = new URLSearchParams();
    if (search) params.append('search', search);
    if (role) params.append('role', role);
    if (exp) params.append('experience', exp);

    const res = await fetch(`${API_BASE}/specialists?${params.toString()}`, { signal: specAbortCtrl.signal });
    if (!res.ok) throw new Error('Mutaxassislar yuklanmadi');
    specialistsData = await res.json();
    const sBadge = document.getElementById('navCountSpecialists'); if (sBadge) sBadge.textContent = specialistsData.length;

    renderSpecialists();
    renderRecentSpecialistsDashboard();
  } catch (err) {
    if (err && err.name === 'AbortError') return;
    console.error('Specialists load error:', err);
    showToast('Mutaxassislar ro\'yxatini yuklashda xatolik', 'error');
  }
}

function renderSpecialists() {
  const container = document.getElementById('specialistsContainer');
  const countSpan = document.getElementById('specialistsFilterCount');
  if (countSpan) countSpan.textContent = `(${specialistsData.length} ta)`;

  if (!container) return;

  if (specialistsData.length === 0) {
    container.innerHTML = `
      <div class="empty-state" style="grid-column: 1 / -1;">
        <div class="empty-icon">👥</div>
        <div class="empty-text">Hech qanday mutaxassis topilmadi</div>
        <div class="empty-sub">Yangi nomzod qo'shish uchun "+ Yangi mutaxassis" tugmasini bosing</div>
      </div>
    `;
    return;
  }

  if (currentViewMode === 'grid') {
    renderSpecialistsGrid(container);
  } else {
    renderSpecialistsTable(container);
  }
}

function renderSpecialistsGrid(container) {
  container.className = 'specialists-grid';
  container.innerHTML = specialistsData.map(s => {
    const avatarHtml = s.avatar_url 
      ? `<img src="${escapeHtml(s.avatar_url)}" alt="${escapeHtml(s.full_name)}" class="spec-avatar" onerror="this.src=''; this.innerText='${getInitials(s.full_name)}';">`
      : `<div class="spec-avatar">${getInitials(s.full_name)}</div>`;

    const skillsHtml = (s.skills || []).slice(0, 5).map(sk => 
      `<span class="skill-tag">${escapeHtml(sk)}</span>`
    ).join('');

    const statusClass = (s.availability_status || 'AVAILABLE').toLowerCase();
    const statusText = s.availability_status === 'BUSY' ? 'Band' : (s.availability_status === 'OPEN_TO_OFFERS' ? 'Takliflarga ochiq' : 'Faol qidirmoqda');
    const rateBadge = s.hourly_rate ? `<span class="meta-pill">💵 $${s.hourly_rate}/soat</span>` : '';
    const condBadge = s.work_condition ? `<span class="meta-pill">💼 ${escapeHtml(s.work_condition)}</span>` : '';
    const contactHtml = (s.phone || s.email) ? `
      <div class="card-contact-row">
        ${s.phone ? `<div class="contact-item" title="Telefon">📞 <span>${escapeHtml(s.phone)}</span></div>` : ''}
        ${s.email ? `<div class="contact-item" title="Email">✉️ <span>${escapeHtml(s.email)}</span></div>` : ''}
      </div>
    ` : '';
    const linksHtml = (s.portfolio_url || s.github_url) ? `
      <div style="display:flex; gap:10px; font-size:12px; margin-bottom:12px; flex-wrap:wrap;">
        ${s.portfolio_url ? `<a href="${escapeHtml(s.portfolio_url)}" target="_blank" rel="noopener" style="color:var(--primary); text-decoration:none; font-weight:700;">🌐 Portfolio</a>` : ''}
        ${s.github_url ? `<a href="${escapeHtml(s.github_url)}" target="_blank" rel="noopener" style="color:var(--dark-navy); text-decoration:none; font-weight:700;">🐙 GitHub</a>` : ''}
      </div>
    ` : '';

    return `
      <div class="specialist-card">
        <div class="card-top">
          ${avatarHtml}
          <div class="card-header-info">
            <h4 class="spec-name" title="${escapeHtml(s.full_name)}">${escapeHtml(s.full_name)}</h4>
            <span class="spec-role-badge">${escapeHtml(s.title_role)}</span>
          </div>
        </div>

        <div class="card-meta-row">
          <span class="meta-pill">⏱️ ${escapeHtml(s.experience_level || '1-3 yil')}</span>
          ${condBadge}
          ${rateBadge}
          <span class="status-badge ${statusClass}">● ${statusText}</span>
        </div>

        <div class="skills-tags">
          ${skillsHtml || '<span style="font-size:12px; color:var(--text-light)">Ko\'nikmalar ko\'rsatilmagan</span>'}
        </div>

        ${s.bio ? `<p style="font-size:12px; color:var(--text-muted); line-height:1.45; margin-bottom:12px; display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; overflow:hidden;">${escapeHtml(s.bio)}</p>` : ''}
        ${linksHtml}
        ${contactHtml}
        <div class="skills-tags" style="display:none;">
        </div>





        <div class="card-actions">
          <button class="btn-card-action" onclick="openEditSpecialistModal(${s.id})">
            ✏️ Tahrirlash
          </button>
          <button class="btn-card-action delete" onclick="deleteSpecialist(${s.id}, '${escapeHtml(s.full_name)}')">
            🗑️ O'chirish
          </button>
        </div>
      </div>
    `;
  }).join('');
}

function renderSpecialistsTable(container) {
  container.className = 'table-card';
  container.innerHTML = `
    <table class="admin-table">
      <thead>
        <tr>
          <th>Mutaxassis</th>
          <th>Yo'nalishi</th>
          <th>Tajribasi</th>
          <th>Ko'nikmalari</th>
          <th>Aloqa</th>
          <th>Holat</th>
          <th style="text-align:right">Amallar</th>
        </tr>
      </thead>
      <tbody>
        ${specialistsData.map(s => `
          <tr>
            <td>
              <div style="display:flex; align-items:center; gap:10px;">
                ${s.avatar_url 
                  ? `<img src="${escapeHtml(s.avatar_url)}" style="width:36px; height:36px; border-radius:50%; object-fit:cover;">`
                  : `<div style="width:36px; height:36px; border-radius:50%; background:#e0f2fe; color:#0284c7; display:flex; align-items:center; justify-content:center; font-weight:700; font-size:13px;">${getInitials(s.full_name)}</div>`}
                <div>
                  <div style="font-weight:700; color:var(--dark-navy);">${escapeHtml(s.full_name)}</div>
                  <div style="font-size:11.5px; color:var(--text-muted);">${escapeHtml(s.work_condition || 'Masofaviy')}${s.hourly_rate ? ` • $${s.hourly_rate}/soat` : ''}</div>
                </div>
              </div>
            </td>
            <td><span class="spec-role-badge">${escapeHtml(s.title_role)}</span></td>
            <td><span style="font-weight:600;">${escapeHtml(s.experience_level || '1-3 yil')}</span></td>
            <td>
              <div style="display:flex; gap:4px; flex-wrap:wrap; max-width:200px;">
                ${(s.skills || []).slice(0, 3).map(sk => `<span class="skill-tag" style="font-size:10.5px;">${escapeHtml(sk)}</span>`).join('')}
              </div>
            </td>
            <td>
              <div style="font-size:12px; display:flex; flex-direction:column; gap:2px;">
                ${s.phone ? `<div>📞 ${escapeHtml(s.phone)}</div>` : ''}
                ${s.email ? `<div style="color:var(--text-muted); font-size:11px;">✉️ ${escapeHtml(s.email)}</div>` : (!s.phone ? '—' : '')}
              </div>
            </td>
            <td>
              <span class="status-badge ${(s.availability_status || 'AVAILABLE').toLowerCase()}">
                ● ${s.availability_status === 'BUSY' ? 'Band' : 'Faol'}
              </span>
            </td>
            <td style="text-align:right">
              <div style="display:inline-flex; gap:6px;">
                <button class="icon-btn" title="Tahrirlash" onclick="openEditSpecialistModal(${s.id})">✏️</button>
                <button class="icon-btn danger" title="O'chirish" onclick="deleteSpecialist(${s.id}, '${escapeHtml(s.full_name)}')">🗑️</button>
              </div>
            </td>
          </tr>
        `).join('')}
      </tbody>
    </table>
  `;
}

function renderRecentSpecialistsDashboard() {
  const container = document.getElementById('recentSpecialistsTable');
  if (!container) return;

  const recent = specialistsData.slice(0, 5);
  if (recent.length === 0) {
    container.innerHTML = '<tr><td colspan="5" style="text-align:center; color:var(--text-muted);">Hozircha mutaxassislar yo\'q</td></tr>';
    return;
  }

  container.innerHTML = recent.map(s => `
    <tr>
      <td>
        <div style="display:flex; align-items:center; gap:10px;">
          ${s.avatar_url 
            ? `<img src="${escapeHtml(s.avatar_url)}" style="width:34px; height:34px; border-radius:50%; object-fit:cover;">`
            : `<div style="width:34px; height:34px; border-radius:50%; background:#e0f2fe; color:#0284c7; display:flex; align-items:center; justify-content:center; font-weight:700; font-size:12px;">${getInitials(s.full_name)}</div>`}
          <div>
            <div style="font-weight:700; color:var(--dark-navy);">${escapeHtml(s.full_name)}</div>
            <div style="font-size:11.5px; color:var(--text-muted);">${escapeHtml(s.email || '—')}</div>
          </div>
        </div>
      </td>
      <td><span class="spec-role-badge">${escapeHtml(s.title_role)}</span></td>
      <td><b>${escapeHtml(s.experience_level)}</b></td>
      <td>
        <span class="status-badge ${(s.availability_status || 'AVAILABLE').toLowerCase()}">
          ● ${s.availability_status === 'BUSY' ? 'Band' : 'Faol'}
        </span>
      </td>
      <td style="text-align:right;">
        <button class="btn-card-action" style="display:inline-flex; padding:4px 10px;" onclick="openEditSpecialistModal(${s.id})">
          Tahrirlash
        </button>
      </td>
    </tr>
  `).join('');
}

// ==============================================================================
// 3. MUTAXASSIS QO'SHISH VA TAHRIRLASH MODALI
// ==============================================================================
function openAddSpecialistModal() {
  editingSpecialistId = null;
  document.getElementById('specialistModalTitle').textContent = "Yangi Mutaxassis / Dasturchi Qo'shish";
  document.getElementById('specialistForm').reset();
  document.getElementById('specId').value = '';
  document.getElementById('avatarPreview').src = '';
  document.getElementById('avatarPreview').style.display = 'none';

  // Highlight first preset avatar
  if (document.getElementById('specFullName')) document.getElementById('specFullName').value = '';
  if (document.getElementById('specRole')) document.getElementById('specRole').value = '';
  if (document.getElementById('specExp')) document.getElementById('specExp').value = '1-3 yil';
  if (document.getElementById('specPhone')) document.getElementById('specPhone').value = '';
  if (document.getElementById('specEmail')) document.getElementById('specEmail').value = '';
  if (document.getElementById('specWorkCondition')) document.getElementById('specWorkCondition').value = 'Masofaviy';
  if (document.getElementById('specHourlyRate')) document.getElementById('specHourlyRate').value = '';
  if (document.getElementById('specPortfolioUrl')) document.getElementById('specPortfolioUrl').value = '';
  if (document.getElementById('specGithubUrl')) document.getElementById('specGithubUrl').value = '';
  if (document.getElementById('specSkills')) document.getElementById('specSkills').value = '';
  if (document.getElementById('specBio')) document.getElementById('specBio').value = '';
  if (document.getElementById('specStatus')) document.getElementById('specStatus').value = 'AVAILABLE';
  if (document.getElementById('specAvatarUrl')) document.getElementById('specAvatarUrl').value = '';
  document.querySelectorAll('.avatar-preset-btn').forEach(b => b.classList.remove('selected'));

  const specPwd = document.getElementById('specPassword');
  if (specPwd) {
    specPwd.value = '';
    specPwd.placeholder = 'Masalan: 1234';
    specPwd.required = true;
  }
  const specPwdReq = document.getElementById('specPasswordReq');
  if (specPwdReq) specPwdReq.style.display = 'inline';

  openModal('specialistModal');
}

function openEditSpecialistModal(id) {
  const spec = specialistsData.find(s => s.id === id);
  if (!spec) return;

  editingSpecialistId = id;
  document.getElementById('specialistModalTitle').textContent = "Mutaxassis Ma'lumotlarini Tahrirlash";

  document.getElementById('specId').value = spec.id;
  document.getElementById('specFullName').value = spec.full_name || '';
  document.getElementById('specRole').value = spec.title_role || '';
  document.getElementById('specExp').value = spec.experience_level || '1-3 yil';
  document.getElementById('specAvatarUrl').value = spec.avatar_url || '';
  document.getElementById('specSkills').value = (spec.skills || []).join(', ');
  document.getElementById('specStatus').value = spec.availability_status || 'AVAILABLE';
  if (document.getElementById('specPhone')) document.getElementById('specPhone').value = spec.phone || '';
  if (document.getElementById('specEmail')) document.getElementById('specEmail').value = spec.email || '';
  if (document.getElementById('specWorkCondition')) document.getElementById('specWorkCondition').value = spec.work_condition || 'Masofaviy';
  if (document.getElementById('specHourlyRate')) document.getElementById('specHourlyRate').value = (spec.hourly_rate != null) ? spec.hourly_rate : '';
  if (document.getElementById('specPortfolioUrl')) document.getElementById('specPortfolioUrl').value = spec.portfolio_url || '';
  if (document.getElementById('specGithubUrl')) document.getElementById('specGithubUrl').value = spec.github_url || '';
  if (document.getElementById('specBio')) document.getElementById('specBio').value = spec.bio || '';

  document.querySelectorAll('.avatar-preset-btn').forEach(b => {
    const img = b.querySelector('img');
    if (img && img.src === spec.avatar_url) {
      b.classList.add('selected');
    } else {
      b.classList.remove('selected');
    }
  });

  if (spec.avatar_url) {
    document.getElementById('avatarPreview').src = spec.avatar_url;
    document.getElementById('avatarPreview').style.display = 'block';
  } else {
    document.getElementById('avatarPreview').style.display = 'none';
  }

  const specPwd = document.getElementById('specPassword');
  if (specPwd) {
    specPwd.value = '';
    specPwd.placeholder = "O'zgartirmaslik uchun bo'sh qoldiring";
    specPwd.required = false;
  }
  const specPwdReq = document.getElementById('specPasswordReq');
  if (specPwdReq) specPwdReq.style.display = 'none';

  openModal('specialistModal');
}

async function handleSpecialistFormSubmit(e) {
  e.preventDefault();

  const fullName = document.getElementById('specFullName').value.trim();
  const role = document.getElementById('specRole').value.trim();
  const exp = (document.getElementById('specExp')?.value || '1-3 yil').trim();
  const phone = document.getElementById('specPhone')?.value.trim() || '';
  const email = document.getElementById('specEmail')?.value.trim() || '';
  const workCondition = document.getElementById('specWorkCondition')?.value.trim() || 'Masofaviy';
  const hourlyRateRaw = document.getElementById('specHourlyRate')?.value.trim() || '';
  const hourlyRate = hourlyRateRaw ? parseFloat(hourlyRateRaw) : null;
  const portfolioUrl = document.getElementById('specPortfolioUrl')?.value.trim() || '';
  const githubUrl = document.getElementById('specGithubUrl')?.value.trim() || '';
  const bio = document.getElementById('specBio')?.value.trim() || '';
  const avatarUrl = document.getElementById('specAvatarUrl').value.trim();
  const skillsInput = document.getElementById('specSkills').value.trim();
  const status = document.getElementById('specStatus').value;

  if (!fullName || !role) {
    showToast('Ism va Dasturchi yo\'nalishi kiritilishi shart!', 'error');
    return;
  }

  const password = document.getElementById('specPassword')?.value.trim() || '';
  if (!editingSpecialistId) {
    if (!password || password.length !== 4 || !/^\d{4}$/.test(password)) {
      showToast('Mentor panelga kirish uchun 4 xonali raqamli PIN kiritilishi shart (Masalan: 1234)!', 'error');
      document.getElementById('specPassword')?.focus();
      return;
    }
  } else if (password) {
    if (password.length !== 4 || !/^\d{4}$/.test(password)) {
      showToast('Yangi PIN kod aniq 4 ta raqamdan iborat bo\'lishi kerak!', 'error');
      document.getElementById('specPassword')?.focus();
      return;
    }
  }

  const skills = skillsInput ? skillsInput.split(',').map(s => s.trim()).filter(Boolean) : [];

  const payload = {
    full_name: fullName,
    title_role: role,
    experience_level: exp,
    avatar_url: avatarUrl || null,
    skills: skills,
    availability_status: status,
    phone: phone || null,
    email: email || null,
    bio: bio || null,
    work_condition: workCondition,
    hourly_rate: hourlyRate,
    portfolio_url: portfolioUrl || null,
    github_url: githubUrl || null
  };

  if (password) {
    payload.password = password;
  }

  try {
    let res;
    if (editingSpecialistId) {
      res = await fetch(`${API_BASE}/specialists/${editingSpecialistId}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
    } else {
      res = await fetch(`${API_BASE}/specialists`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
    }

    if (!res.ok) {
      const errData = await res.json().catch(() => ({}));
      throw new Error(errData.detail || 'Saqlashda xatolik yuz berdi');
    }

    closeModal('specialistModal');
    showToast(editingSpecialistId ? 'Mutaxassis ma\'lumotlari yangilandi!' : 'Yangi mutaxassis muvaffaqiyatli qo\'shildi!', 'success');
    await loadSpecialists();
    await loadStats();
  } catch (err) {
    console.error('Submit error:', err);
    showToast(err.message || 'Xatolik yuz berdi', 'error');
  }
}

async function deleteSpecialist(id, name) {
  if (!confirm(`Haqiqatan ham "${name}" mutaxassisini o'chirmoqchimisiz?`)) {
    return;
  }

  try {
    const res = await fetch(`${API_BASE}/specialists/${id}`, {
      method: 'DELETE'
    });
    if (!res.ok) throw new Error('O\'chirishda xatolik');

    showToast(`"${name}" muvaffaqiyatli o'chirildi!`, 'success');
    await loadSpecialists();
    await loadStats();
  } catch (err) {
    console.error('Delete error:', err);
    showToast('O\'chirishda xatolik yuz berdi', 'error');
  }
}

// Preset Avatar selection
function initAvatarPresets() {
  const container = document.getElementById('avatarPresetsBox');
  if (!container) return;

  container.innerHTML = PRESET_AVATARS.map((url, i) => `
    <button type="button" class="avatar-preset-btn" onclick="selectPresetAvatar('${url}', this)">
      <img src="${url}" alt="Preset ${i+1}">
    </button>
  `).join('');
}

function selectPresetAvatar(url, btnElement) {
  document.getElementById('specAvatarUrl').value = url;
  const preview = document.getElementById('avatarPreview');
  preview.src = url;
  preview.style.display = 'block';

  document.querySelectorAll('.avatar-preset-btn').forEach(b => b.classList.remove('selected'));
  if (btnElement) btnElement.classList.add('selected');
}

function updateAvatarPreview(url) {
  const preview = document.getElementById('avatarPreview');
  if (!preview) return;
  if (url && url.trim()) {
    preview.src = url.trim();
    preview.style.display = 'block';
  } else {
    preview.src = '';
    preview.style.display = 'none';
  }
}

function clearAvatarSelection() {
  const input = document.getElementById('specAvatarUrl');
  if (input) input.value = '';
  const preview = document.getElementById('avatarPreview');
  if (preview) {
    preview.src = '';
    preview.style.display = 'none';
  }
  document.querySelectorAll('.avatar-preset-btn').forEach(b => b.classList.remove('selected'));
}

async function handleAvatarUpload(fileInput) {
  const file = fileInput.files[0];
  if (!file) return;

  const formData = new FormData();
  formData.append('file', file);

  try {
    showToast('Rasm yuklanmoqda...', 'success');
    const res = await fetch(`${API_BASE}/upload-avatar`, {
      method: 'POST',
      body: formData
    });
    if (!res.ok) throw new Error('Rasm yuklanmadi');
    const data = await res.json();

    document.getElementById('specAvatarUrl').value = data.url;
    const preview = document.getElementById('avatarPreview');
    preview.src = data.url;
    preview.style.display = 'block';

    showToast('Rasm muvaffaqiyatli yuklandi!', 'success');
  } catch (err) {
    console.error('Avatar upload error:', err);
    showToast('Rasm yuklashda xatolik yuz berdi', 'error');
  }
}

// ==============================================================================
// 4. FAQ SAVOLLAR BOSHQARUVI
// ==============================================================================
async function loadFaqs() {
  try {
    const cat = document.getElementById('faqCategoryFilter')?.value || '';
    const url = cat ? `${API_BASE}/faqs?category=${encodeURIComponent(cat)}` : `${API_BASE}/faqs`;

    const res = await fetch(url);
    if (!res.ok) throw new Error('FAQ yuklanmadi');
    faqsData = await res.json();
    const fBadge = document.getElementById('navCountFaqs'); if (fBadge) fBadge.textContent = faqsData.length;

    renderFaqs();
  } catch (err) {
    console.error('FAQ load error:', err);
  }
}

function renderFaqs() {
  const container = document.getElementById('faqsListContainer');
  if (!container) return;

  if (faqsData.length === 0) {
    container.innerHTML = `
      <div class="empty-state">
        <div class="empty-icon">❓</div>
        <div class="empty-text">Hech qanday FAQ savoli topilmadi</div>
        <div class="empty-sub">Yangi savol qo'shish uchun "+ Yangi FAQ" tugmasini bosing</div>
      </div>
    `;
    return;
  }

  container.innerHTML = faqsData.map(f => `
    <div class="faq-admin-item">
      <div class="faq-content-left">
        <div class="faq-question-title">
          <span>${escapeHtml(f.question)}</span>
          <span class="faq-category-pill">${escapeHtml(f.category || 'Umumiy')}</span>
          ${f.is_active ? '' : '<span style="font-size:11px; color:var(--text-light); background:#f1f5f9; padding:2px 6px; border-radius:4px;">Nofaol</span>'}
        </div>
        <div class="faq-answer-text">${escapeHtml(f.answer)}</div>
      </div>
      <div class="faq-actions">
        <button class="icon-btn" title="Tahrirlash" onclick="openEditFaqModal(${f.id})">✏️</button>
        <button class="icon-btn danger" title="O'chirish" onclick="deleteFaq(${f.id}, '${escapeHtml(f.question)}')">🗑️</button>
      </div>
    </div>
  `).join('');
}

function openAddFaqModal() {
  editingFaqId = null;
  document.getElementById('faqModalTitle').textContent = "Yangi FAQ Savoli Qo'shish";
  document.getElementById('faqForm').reset();
  document.getElementById('faqId').value = '';
  document.getElementById('faqActive').checked = true;
  initFaqModalTranslations(null, '', '');
  openModal('faqModal');
}

function openEditFaqModal(id) {
  const faq = faqsData.find(f => f.id === id);
  if (!faq) return;

  editingFaqId = id;
  document.getElementById('faqModalTitle').textContent = "FAQ Savolini Tahrirlash";
  document.getElementById('faqId').value = faq.id;
  document.getElementById('faqCategory').value = faq.category || 'Umumiy';
  document.getElementById('faqOrder').value = faq.order || 0;
  document.getElementById('faqActive').checked = faq.is_active;

  initFaqModalTranslations(faq.id, faq.question, faq.answer);
  openModal('faqModal');
}

async function handleFaqFormSubmit(e) {
  e.preventDefault();

  if (faqTranslationsCache.question) {
    faqTranslationsCache.question[currentFaqLang] = document.getElementById('faqQuestion').value;
    faqTranslationsCache.answer[currentFaqLang] = document.getElementById('faqAnswer').value;
  }

  const question = (faqTranslationsCache.question?.uz || document.getElementById('faqQuestion').value).trim();
  const answer = (faqTranslationsCache.answer?.uz || document.getElementById('faqAnswer').value).trim();
  const category = document.getElementById('faqCategory').value.trim();
  const order = parseInt(document.getElementById('faqOrder').value) || 0;
  const isActive = document.getElementById('faqActive').checked;

  if (!question || !answer) {
    showToast('Savol va Javob matnini kiritish shart!', 'error');
    return;
  }

  const payload = {
    question,
    answer,
    category: category || 'Umumiy',
    order,
    is_active: isActive
  };

  try {
    let res;
    let savedFaq = {};
    if (editingFaqId) {
      res = await fetch(`${API_BASE}/faqs/${editingFaqId}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      if (res.ok) savedFaq = await res.json();
    } else {
      res = await fetch(`${API_BASE}/faqs`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      if (res.ok) savedFaq = await res.json();
    }

    if (!res.ok) throw new Error('FAQ saqlanmadi');

    const fid = editingFaqId || savedFaq.id;
    if (fid && faqTranslationsCache.question) {
      try {
        await Promise.all([
          fetch(`${API_HOST}/api/v1/i18n/admin/translations`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              entity_type: 'faq_item',
              entity_id: String(fid),
              field: 'question',
              translations: faqTranslationsCache.question,
              mark_verified: true
            })
          }),
          fetch(`${API_HOST}/api/v1/i18n/admin/translations`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              entity_type: 'faq_item',
              entity_id: String(fid),
              field: 'answer',
              translations: faqTranslationsCache.answer,
              mark_verified: true
            })
          })
        ]);
      } catch (errTr) {
        console.warn("FAQ translations sync warning:", errTr);
      }
    }

    closeModal('faqModal');
    showToast(editingFaqId ? 'FAQ savoli yangilandi!' : 'Yangi FAQ savoli qo\'shildi!', 'success');
    await loadFaqs();
    await loadStats();
  } catch (err) {
    console.error('FAQ submit error:', err);
    showToast('Xatolik yuz berdi', 'error');
  }
}

async function deleteFaq(id, question) {
  if (!confirm(`Haqiqatan ham ushbu FAQ savolini o'chirmoqchimisiz?\n\n"${question.substring(0, 50)}..."`)) {
    return;
  }

  try {
    const res = await fetch(`${API_BASE}/faqs/${id}`, { method: 'DELETE' });
    if (!res.ok) throw new Error('O\'chirishda xatolik');

    showToast('FAQ savoli muvaffaqiyatli o\'chirildi!', 'success');
    await loadFaqs();
    await loadStats();
  } catch (err) {
    console.error('FAQ delete error:', err);
    showToast('FAQ savolini o\'chirishda xatolik', 'error');
  }
}

// ==============================================================================
// 5. PROJECTS & CONTRACTS (TO'LIQ SUPER ADMIN NAZORATI)
// ==============================================================================
let projectsData = [];
let contractsData = [];

async function loadProjects() {
  try {
    const res = await fetch(`${API_BASE}/projects`);
    if (!res.ok) return;
    projectsData = await res.json();
    renderProjects(projectsData);
    populateContractProjectSelect();
  } catch (err) {
    console.error('Projects load error:', err);
  }
}

function renderProjects(projects) {
  const tbody = document.getElementById('projectsTableBody');
  if (!tbody) return;

  if (projects.length === 0) {
    tbody.innerHTML = '<tr><td colspan="7" style="text-align:center; color:var(--text-muted); padding:24px;">Loyihalar topilmadi</td></tr>';
    return;
  }

  tbody.innerHTML = projects.map(p => {
    const isAct = p.status === 'ACTIVE';
    return `
      <tr>
        <td>
          <div style="font-weight:700; color:var(--dark-navy);">${escapeHtml(p.title)}</div>
          <div style="font-size:11.5px; color:var(--text-muted);">${escapeHtml(p.description ? p.description.slice(0, 45) + '...' : '')}</div>
        </td>
        <td><span class="skill-tag">${escapeHtml(p.category || 'Boshqa')}</span></td>
        <td><span class="spec-role-badge">${escapeHtml(p.stage || 'IDEA')}</span></td>
        <td>${escapeHtml(p.founder_name)}</td>
        <td>👥 ${p.team_size || 1} kishi</td>
        <td>
          <span class="status-badge ${isAct ? 'available' : (p.status === 'COMPLETED' ? 'open' : 'busy')}">
            ● ${escapeHtml(p.status)}
          </span>
        </td>
        <td style="text-align:right;">
          <div style="display:inline-flex; gap:6px;">
            <button class="icon-btn" title="Loyiha tafsilotlarini tahrirlash" onclick="openEditProjectModal(${p.id})">✏️</button>
            <button class="icon-btn ${isAct ? 'danger' : ''}" title="${isAct ? 'Tugatish / Arxivlash' : 'Faollashtirish'}" onclick="toggleProjectStatusQuick(${p.id}, '${p.status}')">
              ${isAct ? '⏹️' : '▶️'}
            </button>
            <button class="icon-btn danger" title="Loyihani o'chirish" onclick="deleteProjectDirect(${p.id}, '${escapeHtml(p.title)}')">🗑️</button>
          </div>
        </td>
      </tr>
    `;
  }).join('');
}

function filterProjectsTable() {
  const query = document.getElementById('projectsSearchInput')?.value.toLowerCase().trim() || '';
  const stage = document.getElementById('projectsStageFilter')?.value || '';
  const stat = document.getElementById('projectsStatusFilter')?.value || '';

  const filtered = projectsData.filter(p => {
    const matchQ = !query || p.title.toLowerCase().includes(query) || (p.founder_name && p.founder_name.toLowerCase().includes(query));
    const matchStage = !stage || p.stage === stage;
    const matchStat = !stat || p.status === stat;
    return matchQ && matchStage && matchStat;
  });
  renderProjects(filtered);
}

function openAddProjectModal() {
  document.getElementById('projectModalTitle').textContent = "Yangi Startap Loyiha Qo'shish";
  document.getElementById('adminProjectId').value = '';
  document.getElementById('adminProjectTitle').value = '';
  document.getElementById('adminProjectCategory').value = 'EdTech';
  document.getElementById('adminProjectStage').value = 'MVP';
  document.getElementById('adminProjectStatus').value = 'ACTIVE';
  document.getElementById('adminProjectFounderId').value = '';
  document.getElementById('adminProjectDesc').value = '';
  document.getElementById('adminProjectProblem').value = '';
  document.getElementById('adminProjectSolution').value = '';
  document.getElementById('adminProjectPublic').checked = true;
  openModal('projectModal');
}

function openEditProjectModal(id) {
  const p = projectsData.find(item => item.id === id);
  if (!p) return;
  document.getElementById('projectModalTitle').textContent = "Loyihani Tahrirlash";
  document.getElementById('adminProjectId').value = p.id;
  document.getElementById('adminProjectTitle').value = p.title || '';
  document.getElementById('adminProjectCategory').value = p.category || 'EdTech';
  document.getElementById('adminProjectStage').value = p.stage || 'MVP';
  document.getElementById('adminProjectStatus').value = p.status || 'ACTIVE';
  document.getElementById('adminProjectFounderId').value = p.founder_id || '';
  document.getElementById('adminProjectDesc').value = p.description || '';
  document.getElementById('adminProjectProblem').value = p.problem_statement || '';
  document.getElementById('adminProjectSolution').value = p.solution_statement || '';
  document.getElementById('adminProjectPublic').checked = p.is_public !== false;
  openModal('projectModal');
}

async function handleProjectFormSubmit(e) {
  e.preventDefault();
  const id = document.getElementById('adminProjectId').value;
  const title = document.getElementById('adminProjectTitle').value.trim();
  const category = document.getElementById('adminProjectCategory').value;
  const stage = document.getElementById('adminProjectStage').value;
  const status = document.getElementById('adminProjectStatus').value;
  const founderId = document.getElementById('adminProjectFounderId').value;
  const description = document.getElementById('adminProjectDesc').value.trim();
  const problem = document.getElementById('adminProjectProblem').value.trim();
  const solution = document.getElementById('adminProjectSolution').value.trim();
  const isPublic = document.getElementById('adminProjectPublic').checked;

  try {
    let res;
    if (id) {
      res = await fetch(`${API_BASE}/projects/${id}`, {
        method: 'PUT',
        headers: getAuthHeaders(),
        body: JSON.stringify({
          title, category, stage, status,
          description, problem_statement: problem,
          solution_statement: solution, is_public: isPublic
        })
      });
    } else {
      res = await fetch(`${API_BASE}/projects`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({
          title, category, stage, status,
          founder_id: founderId ? parseInt(founderId) : null,
          description, problem_statement: problem,
          solution_statement: solution, is_public: isPublic
        })
      });
    }

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || "Saqlashda xatolik");
    }

    closeModal('projectModal');
    showToast(id ? "Loyiha muvaffaqiyatli yangilandi!" : "Yangi loyiha yaratildi!", "success");
    loadProjects();
    loadStats();
  } catch (err) {
    showToast(err.message, "error");
  }
}

async function toggleProjectStatusQuick(id, currentStatus) {
  const nextStatus = currentStatus === 'ACTIVE' ? 'COMPLETED' : 'ACTIVE';
  try {
    const res = await fetch(`${API_BASE}/projects/${id}/status?status_val=${nextStatus}`, {
      method: 'PATCH',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error("Statusni o'zgartirib bo'lmadi");
    showToast(`Loyiha holati ${nextStatus} ga o'zgartirildi`, "info");
    loadProjects();
    loadStats();
  } catch (err) {
    showToast(err.message, "error");
  }
}

async function deleteProjectDirect(id, title) {
  if (!confirm(`Haqiqatan ham "${title}" loyihasini butunlay o'chirmoqchimisiz?`)) return;
  try {
    const res = await fetch(`${API_BASE}/projects/${id}`, {
      method: 'DELETE',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error("O'chirishda xatolik");
    showToast(`"${title}" loyihasi o'chirildi!`, "success");
    loadProjects();
    loadStats();
  } catch (err) {
    showToast(err.message, "error");
  }
}

// CONTRACTS MANAGEMENT
async function loadContracts() {
  try {
    const res = await fetch(`${API_BASE}/contracts`);
    if (!res.ok) return;
    contractsData = await res.json();
    renderContracts(contractsData);
  } catch (err) {
    console.error('Contracts load error:', err);
  }
}

function renderContracts(contracts) {
  const tbody = document.getElementById('contractsTableBody');
  if (!tbody) return;

  if (contracts.length === 0) {
    tbody.innerHTML = '<tr><td colspan="7" style="text-align:center; color:var(--text-muted); padding:24px;">Hozircha shartnomalar yo\'q</td></tr>';
    return;
  }

  tbody.innerHTML = contracts.map(c => `
    <tr>
      <td><b>${escapeHtml(c.contract_number)}</b></td>
      <td><b>${escapeHtml(c.project_title)}</b></td>
      <td>${escapeHtml(c.founder_name)}</td>
      <td>
        ${escapeHtml(c.specialist_name)}
        ${c.role_title ? `<div style="font-size:11px; color:var(--text-muted);">${escapeHtml(c.role_title)}</div>` : ''}
      </td>
      <td>
        <b>${c.equity_percentage ? c.equity_percentage + '%' : '0%'}</b>
        ${c.monthly_amount ? `<div style="font-size:11.5px; color:var(--primary); font-weight:700;">${c.monthly_amount.toLocaleString()} so'm</div>` : ''}
      </td>
      <td>
        <span class="status-badge ${c.status === 'ACCEPTED' ? 'available' : (c.status === 'REJECTED' ? 'busy' : 'open')}">
          ● ${escapeHtml(c.status)}
        </span>
      </td>
      <td style="text-align:right;">
        <div style="display:inline-flex; gap:6px;">
          ${c.status !== 'ACCEPTED' ? `<button class="icon-btn" title="Tasdiqlash" onclick="setContractStatusDirect(${c.id}, 'ACCEPTED')">✅</button>` : ''}
          ${c.status !== 'REJECTED' ? `<button class="icon-btn" title="Rad etish" onclick="setContractStatusDirect(${c.id}, 'REJECTED')">❌</button>` : ''}
          ${c.status !== 'CANCELLED' ? `<button class="icon-btn danger" title="Bekor qilish" onclick="setContractStatusDirect(${c.id}, 'CANCELLED')">🚫</button>` : ''}
          <button class="icon-btn danger" title="O'chirish" onclick="deleteContractDirect(${c.id}, '${escapeHtml(c.contract_number)}')">🗑️</button>
        </div>
      </td>
    </tr>
  `).join('');
}

function filterContractsTable() {
  const stat = document.getElementById('contractsStatusFilter')?.value || '';
  const filtered = stat ? contractsData.filter(c => c.status === stat) : contractsData;
  renderContracts(filtered);
}

function populateContractProjectSelect() {
  const sel = document.getElementById('adminContractProjectId');
  if (!sel) return;
  sel.innerHTML = projectsData.map(p => `
    <option value="${p.id}">${escapeHtml(p.title)} (ID: ${p.id})</option>
  `).join('');
}

function openAddContractModal() {
  populateContractProjectSelect();
  document.getElementById('contractModalTitle').textContent = "Yangi Raqamli Shartnoma Tuzish";
  document.getElementById('adminContractId').value = '';
  document.getElementById('adminContractRoleTitle').value = 'Frontend dasturchi';
  document.getElementById('adminContractFounderId').value = projectsData[0]?.founder_id || 1;
  document.getElementById('adminContractSpecialistId').value = '2';
  document.getElementById('adminContractAmount').value = '3000000';
  document.getElementById('adminContractEquity').value = '10.0';
  document.getElementById('adminContractStatus').value = 'ACCEPTED';
  document.getElementById('adminContractResponsibilities').value = "Frontend va mobil ilovani yangi versiyasini ishlab chiqish";
  openModal('contractModal');
}

async function handleContractFormSubmit(e) {
  e.preventDefault();
  const id = document.getElementById('adminContractId').value;
  const projectId = parseInt(document.getElementById('adminContractProjectId').value);
  const roleTitle = document.getElementById('adminContractRoleTitle').value.trim();
  const founderId = parseInt(document.getElementById('adminContractFounderId').value);
  const specialistId = parseInt(document.getElementById('adminContractSpecialistId').value);
  const amount = parseFloat(document.getElementById('adminContractAmount').value) || 0.0;
  const equity = parseFloat(document.getElementById('adminContractEquity').value) || 0.0;
  const workShape = document.getElementById('adminContractWorkShape').value;
  const status = document.getElementById('adminContractStatus').value;
  const responsibilities = document.getElementById('adminContractResponsibilities').value.trim();

  try {
    let res;
    if (id) {
      res = await fetch(`${API_BASE}/contracts/${id}`, {
        method: 'PUT',
        headers: getAuthHeaders(),
        body: JSON.stringify({
          role_title: roleTitle, responsibilities,
          monthly_amount: amount, equity_percentage: equity,
          work_shape: workShape, status
        })
      });
    } else {
      res = await fetch(`${API_BASE}/contracts`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({
          project_id: projectId, founder_id: founderId, specialist_id: specialistId,
          role_title: roleTitle, responsibilities, monthly_amount: amount,
          equity_percentage: equity, work_shape: workShape, status
        })
      });
    }

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || "Shartnoma saqlashda xatolik");
    }

    closeModal('contractModal');
    showToast(id ? "Shartnoma yangilandi!" : "Yangi shartnoma rasmiylashtirildi!", "success");
    loadContracts();
    loadStats();
  } catch (err) {
    showToast(err.message, "error");
  }
}

async function setContractStatusDirect(id, statusVal) {
  try {
    const res = await fetch(`${API_BASE}/contracts/${id}/status?status_val=${statusVal}`, {
      method: 'PATCH',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error("Statusni yangilab bo'lmadi");
    showToast(`Shartnoma statusi '${statusVal}' ga o'tkazildi`, "info");
    loadContracts();
    loadStats();
  } catch (err) {
    showToast(err.message, "error");
  }
}

async function deleteContractDirect(id, number) {
  if (!confirm(`Haqiqatan ham ${number} raqamli shartnomani o'chirmoqchimisiz?`)) return;
  try {
    const res = await fetch(`${API_BASE}/contracts/${id}`, {
      method: 'DELETE',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error("O'chirishda xatolik");
    showToast(`Shartnoma ${number} o'chirildi!`, "success");
    loadContracts();
    loadStats();
  } catch (err) {
    showToast(err.message, "error");
  }
}


// ==============================================================================
// 6. UI & HELPERS
// ==============================================================================
function initNavigation() {
  document.querySelectorAll('.sidebar-nav-item').forEach(item => {
    item.addEventListener('click', (e) => {
      e.preventDefault();
      const tabId = item.getAttribute('data-tab');
      location.hash = tabId;
      switchTab(tabId);
    });
  });

  window.addEventListener('hashchange', () => {
    const h = location.hash.replace('#', '');
    if (h && document.getElementById('tab-' + h)) {
      switchTab(h);
    }
  });

  const urlParams = new URLSearchParams(window.location.search);
  const tabParam = urlParams.get('tab');
  const hash = location.hash.replace('#', '');
  const targetTab = tabParam || hash;
  if (targetTab && document.getElementById('tab-' + targetTab)) {
    switchTab(targetTab);
  }
  const modeParam = urlParams.get('mode');
  if (modeParam && ['preview', 'split', 'form'].includes(modeParam)) {
    setCmsMode(modeParam);
  }
}

function switchTab(tabId) {
  currentTab = tabId;

  document.querySelectorAll('.sidebar-nav-item').forEach(el => {
    el.classList.toggle('active', el.getAttribute('data-tab') === tabId);
  });

  document.querySelectorAll('.admin-tab').forEach(el => {
    el.classList.remove('active');
  });

  const activeTabEl = document.getElementById(`tab-${tabId}`);
  if (activeTabEl) activeTabEl.classList.add('active');

  // Update topbar title
  const titles = {
    'dashboard': 'Boshqaruv Paneli (Dashboard)',
    'users': 'Foydalanuvchilar va Rollar (RBAC)',
    'specialists': 'Mutaxassislar va Nomzodlar',
    'faqs': 'Ko\'p Beriladigan Savollar (FAQ)',
    'projects': 'Startap Loyihalari',
    'contracts': 'Raqamli Shartnomalar',
    'partners': 'Hamkor Kompaniyalar',
    'broadcast': 'Ommaviy Bildirishnomalar',
    'audit-logs': 'Xavfsizlik va Audit (Audit Logs)',
    'moderation-reports': 'Foydalanuvchilar Shikoyatlari (UGC Moderatsiya)',
    'system-health': 'Tizim Holati va Zaxiralash (Backup)',
    'translations': 'Ko\'p Tillilik (i18n) va Avtomatik Tarjima',
    'support': 'Telegram Qo\'llab-quvvatlash (@devstartbridgesupportbot)',
    'payments': 'To\'lovlar va Pro (@devstartbridgepaymentbot)',
    'site-settings': 'Saytni Tahrirlash (Live CMS)'
  };
  document.getElementById('topbarPageTitle').textContent = titles[tabId] || 'Boshqaruv Paneli';

  if (tabId === 'support') {
    loadSupportConversations(true);
    startSupportPolling();
  } else {
    stopSupportPolling();
  }

  if (tabId === 'site-settings') {
    const frame = document.getElementById('liveSiteFrame');
    if (frame && (!frame.src || frame.src.endsWith('about:blank'))) {
      frame.src = frame.getAttribute('data-src') || '/site-preview?edit_mode=1';
    }
    if (!cachedSiteSettings) {
      loadSiteSettings();
    }
    return;
  } else if (tabId === 'translations') {
    loadI18nEntityTable();
  } else if (tabId === 'broadcast') {
    loadNotificationHistory();
  } else if (tabId === 'users') {
    loadUsers();
  } else if (tabId === 'specialists') {
    if (specialistsData.length === 0) loadSpecialists();
  } else if (tabId === 'faqs') {
    if (faqsData.length === 0) loadFaqs();
  } else if (tabId === 'projects') {
    loadProjects();
  } else if (tabId === 'contracts') {
    loadContracts();
  } else if (tabId === 'partners') {
    if (partnersData.length === 0) loadPartners();
  } else if (tabId === 'audit-logs') {
    loadAuditLogs();
  } else if (tabId === 'moderation-reports') {
    loadModerationReports();
  } else if (tabId === 'system-health') {
    loadSystemHealth();
  } else if (tabId === 'payments') {
    loadPaymentsTab();
  }
  if (false && tabId === 'site-settings') {
    loadSiteSettings();
  }
}

function initSearchAndFilters() {
  const searchInput = document.getElementById('searchInput');
  if (searchInput) {
    let debounceTimer;
    searchInput.addEventListener('input', () => {
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(() => {
        loadSpecialists();
      }, 300);
    });
  }

  const roleFilter = document.getElementById('roleFilter');
  if (roleFilter) roleFilter.addEventListener('change', loadSpecialists);

  const expFilter = document.getElementById('expFilter');
  if (expFilter) expFilter.addEventListener('change', loadSpecialists);

  const faqCatFilter = document.getElementById('faqCategoryFilter');
  if (faqCatFilter) faqCatFilter.addEventListener('change', loadFaqs);
}

function setViewMode(mode) {
  currentViewMode = mode;
  document.querySelectorAll('.view-btn').forEach(b => {
    b.classList.toggle('active', b.getAttribute('data-mode') === mode);
  });
  renderSpecialists();
}

function openModal(id) {
  const modal = document.getElementById(id);
  if (modal) modal.classList.add('active');
}

function closeModal(id) {
  const modal = document.getElementById(id);
  if (modal) modal.classList.remove('active');
}

function showToast(msg, type = 'success') {
  const container = document.getElementById('toastContainer');
  if (!container) return;

  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.innerHTML = `
    <span>${type === 'success' ? '✅' : '❌'}</span>
    <span>${escapeHtml(msg)}</span>
  `;
  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(20px)';
    setTimeout(() => toast.remove(), 300);
  }, 3500);
}

function getInitials(name) {
  if (!name) return '??';
  const parts = name.trim().split(/\s+/);
  if (parts.length >= 2) {
    return (parts[0][0] + parts[1][0]).toUpperCase();
  }
  return parts[0].substring(0, 2).toUpperCase();
}

function escapeHtml(str) {
  if (str === null || str === undefined) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}


// ==============================================================================
// 5.1 PARTNERS (HAMKOR KOMPANIYALAR)
// ==============================================================================
let partnersData = [];
let editingPartnerId = null;

async function loadPartners() {
  try {
    const res = await fetch(`${API_BASE}/partners`);
    if (!res.ok) return;
    partnersData = await res.json();

    const countBadge = document.getElementById('navCountPartners');
    if (countBadge) countBadge.textContent = partnersData.length;

    renderPartners();
  } catch (err) {
    console.error('Partners load error:', err);
  }
}

function renderPartners() {
  const container = document.getElementById('partnersAdminContainer');
  if (!container) return;

  if (partnersData.length === 0) {
    container.innerHTML = `
      <div class="empty-state" style="grid-column: 1 / -1;">
        <div class="empty-icon">🤝</div>
        <div class="empty-text">Hech qanday hamkor kompaniya topilmadi</div>
        <div class="empty-sub">Yangi hamkor qo'shish uchun "+ Yangi Hamkor" tugmasini bosing</div>
      </div>
    `;
    return;
  }

  container.innerHTML = partnersData.map(p => {
    const logoHtml = p.logo_url
      ? `<img src="${escapeHtml(p.logo_url)}" alt="${escapeHtml(p.name)}" class="spec-avatar" style="border-radius:12px; object-fit:cover;">`
      : `<div class="spec-avatar" style="border-radius:12px; font-size:16px;">${escapeHtml((p.name || 'DS').substring(0, 2).toUpperCase())}</div>`;

    return `
      <div class="specialist-card">
        <div class="card-top">
          ${logoHtml}
          <div class="card-header-info">
            <h4 class="spec-name" title="${escapeHtml(p.name)}">${escapeHtml(p.name)}</h4>
            <span class="spec-role-badge">${escapeHtml(p.category || 'Hamkor')}</span>
          </div>
        </div>

        <div style="font-size:13px; color:var(--text-muted); line-height:1.5; margin-bottom:14px; min-height:40px;">
          ${escapeHtml(p.description || "Tavsif ko'rsatilmagan")}
        </div>

        ${p.website_url ? `<div style="font-size:12px; margin-bottom:12px;"><a href="${escapeHtml(p.website_url)}" target="_blank" style="color:var(--primary); font-weight:600; text-decoration:none;">🌐 ${escapeHtml(p.website_url)} ↗</a></div>` : ''}





        <div class="card-actions">
          <button class="btn-card-action" onclick="openEditPartnerModal(${p.id})">
            ✏️ Tahrirlash
          </button>
          <button class="btn-card-action delete" onclick="deletePartner(${p.id}, '${escapeHtml(p.name)}')">
            🗑️ O'chirish
          </button>
        </div>
      </div>
    `;
  }).join('');
}

function openAddPartnerModal() {
  editingPartnerId = null;
  document.getElementById('partnerModalTitle').textContent = "Yangi Hamkor Kompaniya Qo'shish";
  document.getElementById('partnerForm').reset();
  document.getElementById('partnerId').value = '';
  document.getElementById('partnerActive').checked = true;
  initPartnerModalTranslations(null, '', '');
  openModal('partnerModal');
}

function openEditPartnerModal(id) {
  const p = partnersData.find(item => item.id === id);
  if (!p) return;

  editingPartnerId = id;
  document.getElementById('partnerModalTitle').textContent = "Hamkor Kompaniyani Tahrirlash";
  document.getElementById('partnerId').value = p.id;
  document.getElementById('partnerCategory').value = p.category || 'Hamkor';
  document.getElementById('partnerOrder').value = p.order || 0;
  document.getElementById('partnerLogoUrl').value = p.logo_url || '';
  document.getElementById('partnerWebsiteUrl').value = p.website_url || '';
  document.getElementById('partnerActive').checked = p.is_active;

  initPartnerModalTranslations(p.id, p.name, p.description);
  openModal('partnerModal');
}

async function handlePartnerFormSubmit(e) {
  e.preventDefault();

  if (partnerTranslationsCache.name) {
    partnerTranslationsCache.name[currentPartnerLang] = document.getElementById('partnerName').value;
    partnerTranslationsCache.description[currentPartnerLang] = document.getElementById('partnerDesc').value;
  }

  const name = (partnerTranslationsCache.name?.uz || document.getElementById('partnerName').value).trim();
  const desc = (partnerTranslationsCache.description?.uz || document.getElementById('partnerDesc').value).trim();
  const category = document.getElementById('partnerCategory').value;
  const order = parseInt(document.getElementById('partnerOrder').value) || 0;
  const logoUrl = document.getElementById('partnerLogoUrl').value.trim();
  const websiteUrl = document.getElementById('partnerWebsiteUrl').value.trim();
  const isActive = document.getElementById('partnerActive').checked;

  if (!name) {
    showToast('Kompaniya nomini kiritish shart!', 'error');
    return;
  }

  const payload = {
    name,
    category,
    order,
    logo_url: logoUrl || null,
    website_url: websiteUrl || null,
    description: desc || null,
    is_active: isActive
  };

  try {
    let res;
    let savedPartner = {};
    if (editingPartnerId) {
      res = await fetch(`${API_BASE}/partners/${editingPartnerId}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      if (res.ok) savedPartner = await res.json();
    } else {
      res = await fetch(`${API_BASE}/partners`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      if (res.ok) savedPartner = await res.json();
    }

    if (!res.ok) throw new Error('Hamkor kompaniya saqlanmadi');

    const pid = editingPartnerId || savedPartner.id;
    if (pid && partnerTranslationsCache.name) {
      try {
        await Promise.all([
          fetch(`${API_HOST}/api/v1/i18n/admin/translations`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              entity_type: 'partner_company',
              entity_id: String(pid),
              field: 'name',
              translations: partnerTranslationsCache.name,
              mark_verified: true
            })
          }),
          fetch(`${API_HOST}/api/v1/i18n/admin/translations`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              entity_type: 'partner_company',
              entity_id: String(pid),
              field: 'description',
              translations: partnerTranslationsCache.description,
              mark_verified: true
            })
          })
        ]);
      } catch (errTr) {
        console.warn("Partner translations sync warning:", errTr);
      }
    }

    closeModal('partnerModal');
    showToast(editingPartnerId ? "Hamkor ma'lumotlari yangilandi!" : "Yangi hamkor muvaffaqiyatli qo'shildi!", "success");
    await loadPartners();
    await loadStats();
  } catch (err) {
    console.error('Partner submit error:', err);
    showToast('Xatolik yuz berdi', 'error');
  }
}

async function deletePartner(id, name) {
  if (!confirm(`Haqiqatan ham "${name}" hamkor kompaniyasini o'chirmoqchimisiz?`)) {
    return;
  }

  try {
    const res = await fetch(`${API_BASE}/partners/${id}`, { method: 'DELETE' });
    if (!res.ok) throw new Error("O'chirishda xatolik");

    showToast(`"${name}" muvaffaqiyatli o'chirildi!`, 'success');
    await loadPartners();
    await loadStats();
  } catch (err) {
    console.error('Delete partner error:', err);
    showToast("O'chirishda xatolik yuz berdi", "error");
  }
}

async function handlePartnerLogoUpload(input) {
  const file = input.files[0];
  if (!file) return;

  const formData = new FormData();
  formData.append('file', file);

  try {
    showToast('Logo yuklanmoqda...', 'success');
    const res = await fetch(`${API_BASE}/upload-avatar`, {
      method: 'POST',
      body: formData
    });
    if (!res.ok) throw new Error('Yuklashda xatolik');
    const data = await res.json();
    document.getElementById('partnerLogoUrl').value = data.url;
    showToast('Logo muvaffaqiyatli yuklandi!', 'success');
  } catch (err) {
    console.error('Logo upload error:', err);
    showToast('Logo yuklashda xatolik', 'error');
  }
}


// ==============================================================================
// 7. SAYTNI TAHRIRLASH (LIVE CMS)
// ==============================================================================
let cachedSiteSettings = null;

async function loadSiteSettings() {
  try {
    const res = await fetch(`${API_BASE}/settings`);
    if (!res.ok) throw new Error('Sozlamalar yuklanmadi');
    const data = await res.json();
    cachedSiteSettings = data;

    // Layout & Konteyner O'lchamlari
    const layout = data.layout || {};
    setSliderVal('cmsLayoutContainerMaxWidth', 'cmsLayoutContainerMaxWidthVal', layout.container_max_width || '1180px');
    setSliderVal('cmsLayoutContainerPadding', 'cmsLayoutContainerPaddingVal', layout.container_padding || '24px');
    setSliderVal('cmsLayoutSectionSpacing', 'cmsLayoutSectionSpacingVal', layout.section_spacing || '85px');
    setSliderVal('cmsLayoutNavMaxWidth', 'cmsLayoutNavMaxWidthVal', layout.nav_max_width || '1040px');
    setSliderVal('cmsLayoutHeroMaxWidth', 'cmsLayoutHeroMaxWidthVal', layout.hero_content_max_width || '820px');
    setSliderVal('cmsLayoutStatsMaxWidth', 'cmsLayoutStatsMaxWidthVal', layout.stats_card_max_width || '980px');
    setSliderVal('cmsLayoutCtaMaxWidth', 'cmsLayoutCtaMaxWidthVal', layout.cta_card_max_width || '1000px');
    setSliderVal('cmsLayoutCardRadius', 'cmsLayoutCardRadiusVal', layout.card_border_radius || '24px');
    setSliderVal('cmsLayoutCardGap', 'cmsLayoutCardGapVal', layout.card_gap || '28px');

    // 1. Umumiy & Logo
    const gen = data.general || {};
    setVal('cmsSiteName', gen.site_name || 'DevStartBridge');
    setVal('cmsLogoText', gen.logo_text || 'DevStartBridge');
    setVal('cmsNavBtnText', gen.nav_btn_text || 'Boshlash');
    setVal('cmsLogoIconType', gen.logo_icon_type || 'svg');
    setVal('cmsLogoSvg', gen.logo_svg || '');
    setVal('cmsLogoImageUrl', gen.logo_image_url || '');
    toggleLogoInput();

    // 2. Hero
    const hero = data.hero || {};
    setVal('cmsHeroTitleLine1', hero.title_line1 || "G'oyangiz tayyor.");
    setVal('cmsHeroTitleHighlight', hero.title_highlight || "jamoa");
    setVal('cmsHeroTitleLine2', hero.title_line2 || "kerak");
    setVal('cmsHeroSubtitle', hero.subtitle || '');
    setVal('cmsWidgetRecName', hero.widget_rec_name || 'Aziz Eshmatov');
    setVal('cmsWidgetCalTitle', hero.widget_cal_title || 'MVP davri');
    setSliderVal('cmsHeroTitleSize', 'cmsHeroTitleSizeVal', hero.title_size || '54px');
    setSliderVal('cmsHeroSubtitleSize', 'cmsHeroSubtitleSizeVal', hero.subtitle_size || '16px');
    if (hero.highlight_bg) setVal('cmsHeroHighlightBg', hero.highlight_bg);

    // 3. Ticker
    const ticker = data.ticker || {};
    setVal('cmsTickerTopLabel', ticker.top_label || 'KIMLAR UCHUN');
    setVal('cmsTickerRoles', (ticker.roles || []).join(', '));

    // 4. Stats
    const stats = data.stats || {};
    setVal('cmsStat1Num', stats.stat1_number || '173');
    setVal('cmsStat1Label', stats.stat1_label || 'UMUMIY TASHRIFLAR');
    setVal('cmsStat2Num', stats.stat2_number || '8');
    setVal('cmsStat2Label', stats.stat2_label || 'HAMKOR KOMPANIYALAR');
    setVal('cmsStat3Num', stats.stat3_number || '12');
    setVal('cmsStat3Label', stats.stat3_label || 'JAMOADOSHLAR SONI');
    setSliderVal('cmsStatNumSize', 'cmsStatNumSizeVal', stats.num_size || '44px');
    setSliderVal('cmsStatLabelSize', 'cmsStatLabelSizeVal', stats.label_size || '12px');

    // 5. Choose
    const choose = data.choose || {};
    setVal('cmsChooseTitle', choose.title || 'Siz qaysi tomondasiz?');
    setVal('cmsChooseSubtitle', choose.subtitle || '');
    setVal('cmsCard1IconType', choose.card1_icon_type || 'users');
    setVal('cmsCard1CustomIcon', choose.card1_custom_icon || '');
    setVal('cmsCard1Btn', choose.card1_btn_text || 'Jamoa topish ›');
    setVal('cmsCard1Title', choose.card1_title || "G'oyam bor, menga jamoa kerak");
    setVal('cmsCard1Desc', choose.card1_desc || '');
    setVal('cmsCard2IconType', choose.card2_icon_type || 'chart');
    setVal('cmsCard2CustomIcon', choose.card2_custom_icon || '');
    setVal('cmsCard2Btn', choose.card2_btn_text || "Jamoaga qo'shilish");
    setVal('cmsCard2Title', choose.card2_title || "Qiziqarli startapga qo'shilaman");
    setVal('cmsCard2Desc', choose.card2_desc || '');
    setSliderVal('cmsChooseTitleSize', 'cmsChooseTitleSizeVal', choose.title_size || '36px');
    setSliderVal('cmsCardTitleSize', 'cmsCardTitleSizeVal', choose.card_title_size || '18px');
    setSliderVal('cmsCardDescSize', 'cmsCardDescSizeVal', choose.card_desc_size || '14px');
    setSliderVal('cmsCardIconSize', 'cmsCardIconSizeVal', choose.icon_size || '34px');

    // 6. Steps
    const steps = data.steps || {};
    setVal('cmsStepsTag', steps.tag || 'QANDAY ISHLAYDI?');
    setVal('cmsStepsTitle', steps.title || 'Uch qadam — va jamoangiz tayyor.');
    setVal('cmsStepsSubtitle', steps.subtitle || '');
    setVal('cmsStep1Title', steps.step1_title || 'Rolingizni tanlang');
    setVal('cmsStep1Icon', steps.step1_icon || '👤');
    setVal('cmsStep1Desc', steps.step1_desc || '');
    setVal('cmsStep2Title', steps.step2_title || 'Loyihani tasvirlang');
    setVal('cmsStep2Icon', steps.step2_icon || '📝');
    setVal('cmsStep2Desc', steps.step2_desc || '');
    setVal('cmsStep3Title', steps.step3_title || 'AI jamoani tuzadi');
    setVal('cmsStep3Icon', steps.step3_icon || '✨');
    setVal('cmsStep3Desc', steps.step3_desc || '');
    setVal('cmsStep1Scale', steps.step1_scale || '1.0');
    setVal('cmsStep2Scale', steps.step2_scale || '1.0');
    setVal('cmsStep3Scale', steps.step3_scale || '1.0');
    setStepScale(1, steps.step1_scale || 1.0);
    setStepScale(2, steps.step2_scale || 1.0);
    setStepScale(3, steps.step3_scale || 1.0);
    
    // Update step watermarks & stars preview
    setTimeout(() => {
      updateStepWatermarkPreview(1, getVal('cmsStep1Icon'));
      updateStepWatermarkPreview(2, getVal('cmsStep2Icon'));
      updateStepWatermarkPreview(3, getVal('cmsStep3Icon'));
    }, 50);

    // 7. Analysis
    const analysis = data.analysis || {};
    setVal('cmsAnalysisTitle', analysis.title || 'Taxmin emas — aniq tahlil, ikkala tomon uchun.');
    setVal('cmsAnalysisSubtitle', analysis.subtitle || '');

    // 8. Features
    const feat = data.features || {};
    setVal('cmsFeaturesTag', feat.tag || 'AFZALLIKLAR');
    setVal('cmsFeaturesTitle', feat.title || 'Nega aynan DevStartBridge?');
    setVal('cmsFeaturesSubtitle', feat.subtitle || '');
    setVal('cmsFeat1IconType', feat.item1_icon_type || 'star');
    setVal('cmsFeat1CustomIcon', feat.item1_custom_icon || '');
    setVal('cmsFeat1Title', feat.item1_title || '10 BALLIK BAHO');
    setVal('cmsFeat1Desc', feat.item1_desc || '');
    setVal('cmsFeat2IconType', feat.item2_icon_type || 'map');
    setVal('cmsFeat2CustomIcon', feat.item2_custom_icon || '');
    setVal('cmsFeat2Title', feat.item2_title || 'ROL-XARITA');
    setVal('cmsFeat2Desc', feat.item2_desc || '');
    setVal('cmsFeat3IconType', feat.item3_icon_type || 'plane');
    setVal('cmsFeat3CustomIcon', feat.item3_custom_icon || '');
    setVal('cmsFeat3Title', feat.item3_title || 'TEZ TAKLIF');
    setVal('cmsFeat3Desc', feat.item3_desc || '');
    setVal('cmsFeat4IconType', feat.item4_icon_type || 'lock');
    setVal('cmsFeat4CustomIcon', feat.item4_custom_icon || '');
    setVal('cmsFeat4Title', feat.item4_title || 'MAXFIYLIK');
    setVal('cmsFeat4Desc', feat.item4_desc || '');

    // 9. CTA
    const cta = data.cta || {};
    setVal('cmsCtaTitle', cta.title || 'Ilovani yuklab olish');
    setVal('cmsCtaSubtitle', cta.subtitle || '');
    setVal('cmsCtaBtn1', cta.btn_primary_text || 'Jamoa topish ›');
    setVal('cmsCtaBtn2', cta.btn_secondary_text || "Jamoaga qo'shilish");

    // 10. Footer
    const foot = data.footer || {};
    setVal('cmsFooterCopyright', foot.copyright || '© 2026 DevStartBridge. Barcha huquqlar himoyalangan.');
    setVal('cmsFooterEmail', foot.email || 'startupbridge@gmail.com');
    setVal('cmsFooterPhone', foot.phone || '+998 91 234 56 78');
    setVal('cmsFooterPrivacyAlert', foot.privacy_alert_text || "Maxfiylik siyosati: Barcha shaxsiy ma'lumotlar qat'iy shifrlangan holatda saqlanadi.");

    // Trigger initial live sync with preview iframe
    initAllIconPreviews();
    setTimeout(triggerLiveSync, 300);

  } catch (err) {
    console.error('Error loading site settings:', err);
    showToast("Sozlamalarni yuklashda xatolik yuz berdi", "error");
  }
}

function setVal(id, val) {
  const el = document.getElementById(id);
  if (el) el.value = val !== undefined && val !== null ? val : '';
}

function getVal(id) {
  const el = document.getElementById(id);
  return el ? el.value.trim() : '';
}

function toggleLogoInput() {
  const type = getVal('cmsLogoIconType');
  const svgGroup = document.getElementById('cmsLogoSvgGroup');
  const imgGroup = document.getElementById('cmsLogoImgGroup');
  if (svgGroup && imgGroup) {
    if (type === 'image') {
      svgGroup.style.display = 'none';
      imgGroup.style.display = 'block';
    } else {
      svgGroup.style.display = 'block';
      imgGroup.style.display = 'none';
    }
  }
}

async function uploadCmsImage(fileInput, targetInputId) {
  return uploadCmsIcon(fileInput, targetInputId);
}


// 🪜 Steps Watermark & Stars Presets and Handlers
const WATERMARK_PRESETS = {
  step1: {
    figma: '<svg viewBox="0 0 362 215" width="100%" height="100%" fill="none" style="display:block;"><circle cx="308" cy="25" r="37" fill="#bde4fc"/><path d="M 362 60 C 320 60 286 75 286 100 C 286 120 310 135 362 135 Z" fill="#bde4fc"/></svg>',
    team: '<svg viewBox="0 0 362 215" width="100%" height="100%" fill="none" style="display:block;"><circle cx="280" cy="30" r="24" fill="#bde4fc"/><path d="M 320 65 C 290 65 260 78 260 98 C 260 115 280 128 320 128 Z" fill="#bde4fc"/><circle cx="335" cy="20" r="20" fill="#a0d4fa"/><path d="M 362 55 C 340 55 318 66 318 84 C 318 98 335 108 362 108 Z" fill="#a0d4fa"/></svg>',
    crystal: '<svg viewBox="0 0 362 215" width="100%" height="100%" fill="none" style="display:block;"><path d="M 300 0 L 340 30 L 320 80 L 280 50 Z" fill="#bde4fc"/><path d="M 320 80 L 362 110 L 300 130 Z" fill="#a0d4fa"/></svg>'
  },
  step2: {
    figma: '<svg viewBox="0 0 362 215" width="100%" height="100%" fill="none" style="display:block;"><path d="M 304 0 L 288 68 L 298 98 L 303 98 L 338 68 L 358 0 Z" fill="#bde4fc"/><path d="M 314 116 L 362 76 L 362 90 L 322 120 Z" fill="#bde4fc"/></svg>',
    idea: '<svg viewBox="0 0 362 215" width="100%" height="100%" fill="none" style="display:block;"><path d="M 300 10 C 280 10 265 25 265 45 C 265 60 275 72 285 82 L 285 95 C 285 98 288 100 292 100 L 308 100 C 312 100 315 98 315 95 L 315 82 C 325 72 335 60 335 45 C 335 25 320 10 300 10 Z" fill="#bde4fc"/><rect x="290" y="103" width="20" height="5" rx="2" fill="#bde4fc"/></svg>',
    puzzle: '<svg viewBox="0 0 362 215" width="100%" height="100%" fill="none" style="display:block;"><path d="M 280 10 H 310 C 310 20 320 20 320 10 H 350 V 40 C 340 40 340 50 350 50 V 80 H 280 Z" fill="#bde4fc"/></svg>'
  },
  step3: {
    figma: '<svg viewBox="0 0 362 215" width="100%" height="100%" fill="none" style="display:block;"><path d="M 263.5 6.2 Q 263.5 32.2 293.9 32.2 Q 263.5 32.2 263.5 58.2 Q 263.5 32.2 233.1 32.2 Q 263.5 32.2 263.5 6.2 Z" fill="#bde4fc"/><path d="M 326.7 6.3 Q 326.7 41.3 358.9 41.3 Q 326.7 41.3 326.7 76.3 Q 326.7 41.3 294.5 41.3 Q 326.7 41.3 326.7 6.3 Z" fill="#bde4fc"/></svg>',
    big_star: '<svg viewBox="0 0 362 215" width="100%" height="100%" fill="none" style="display:block;"><path d="M 295 0 Q 295 45 340 45 Q 295 45 295 90 Q 295 45 250 45 Q 295 45 295 0 Z" fill="#bde4fc"/></svg>',
    sparkles: '<svg viewBox="0 0 362 215" width="100%" height="100%" fill="none" style="display:block;"><path d="M 260 20 Q 260 35 275 35 Q 260 35 260 50 Q 260 35 245 35 Q 260 35 260 20 Z" fill="#bde4fc"/><path d="M 330 10 Q 330 30 350 30 Q 330 30 330 50 Q 330 30 310 30 Q 330 30 330 10 Z" fill="#bde4fc"/><path d="M 300 70 Q 300 80 310 80 Q 300 80 300 90 Q 300 80 290 80 Q 300 80 300 70 Z" fill="#bde4fc"/></svg>'
  }
};

function updateStepWatermarkPreview(stepNum, val) {
  const previewBox = document.getElementById('preview_cmsStep' + stepNum + 'Icon');
  if (!previewBox) return;
  const defaultEmoji = stepNum === 1 ? '👤' : (stepNum === 2 ? '✏️' : '⭐');

  if (val && typeof val === 'string' && val.trim()) {
    const clean = val.trim();
    if (clean.startsWith('<svg')) {
      previewBox.innerHTML = clean;
      const curScale = document.getElementById('cmsStep' + stepNum + 'Scale')?.value || 1.0;
      setStepScale(stepNum, curScale);
      return;
    }
    if (clean.startsWith('/') || clean.startsWith('http://') || clean.startsWith('https://') || clean.startsWith('data:')) {
      const resolved = (clean.startsWith('/') && typeof API_BASE === 'string' && API_BASE.startsWith('http')) 
        ? `${API_BASE.replace('/api/v1/admin', '')}${clean}` 
        : clean;
      previewBox.innerHTML = `<img src="${resolved}" alt="Watermark" style="max-width:100%; max-height:100%; object-fit:contain;" onerror="this.outerHTML='<span style=\'font-size:20px;\'>${defaultEmoji}</span>'">`;
      return;
    }
    previewBox.innerHTML = `<span style="font-size:20px;">${clean}</span>`;
    return;
  }
  previewBox.innerHTML = `<span style="font-size:20px; opacity:0.6;">${defaultEmoji}</span>`;
}

function setStepScale(stepNum, scaleVal) {
  scaleVal = parseFloat(scaleVal) || 1.0;
  const scaleInput = document.getElementById(`cmsStep${stepNum}Scale`);
  if (scaleInput) scaleInput.value = scaleVal;
  
  const slider = document.getElementById(`slider_cmsStep${stepNum}Scale`);
  if (slider) slider.value = scaleVal;

  const valDisplay = document.getElementById(`cmsStep${stepNum}ScaleVal`);
  if (valDisplay) valDisplay.textContent = Math.round(scaleVal * 100) + '%';
  
  const previewBox = document.getElementById(`preview_cmsStep${stepNum}Icon`);
  if (previewBox) {
    const svgEl = previewBox.querySelector('svg');
    if (svgEl) {
      svgEl.style.transform = `scale(${scaleVal})`;
      svgEl.style.transformOrigin = 'top right';
      svgEl.style.transition = 'transform 0.2s ease';
    }
  }
}

function setStepColor(stepNum, colorHex) {
  const inputEl = document.getElementById('cmsStep' + stepNum + 'Icon');
  if (!inputEl) return;
  let val = inputEl.value;
  if (!val || !val.includes('<svg')) {
    val = WATERMARK_PRESETS['step' + stepNum]?.figma || '';
  }
  val = val.replace(/fill="#[a-fA-F0-9]{3,6}"/g, `fill="${colorHex}"`);
  val = val.replace(/stroke="#[a-fA-F0-9]{3,6}"/g, `stroke="${colorHex}"`);
  inputEl.value = val;
  updateStepWatermarkPreview(stepNum, val);
}

window.setStepScale = setStepScale;
window.setStepColor = setStepColor;


function updateIconPreview(previewId, val, defaultSymbol = '🖼️') {
  const box = document.getElementById(previewId);
  if (!box) return;

  if (val && typeof val === 'string' && val.trim()) {
    const clean = val.trim();
    box.classList.add('has-icon');
    if (clean.startsWith('<svg')) {
      box.innerHTML = clean;
      return;
    }
    if (clean.startsWith('/') || clean.startsWith('http://') || clean.startsWith('https://') || clean.startsWith('data:')) {
      const resolved = (clean.startsWith('/') && API_BASE.startsWith('http')) 
        ? `${API_BASE.replace('/api/v1/admin', '')}${clean}` 
        : clean;
      box.innerHTML = `<img src="${resolved}" alt="Icon" onerror="this.outerHTML='<span class=\'icon-placeholder\'>${defaultSymbol}</span>'">`;
      return;
    }
    box.innerHTML = `<span class="icon-placeholder">${clean}</span>`;
    return;
  }

  box.classList.remove('has-icon');
  box.innerHTML = `<span class="icon-placeholder">${defaultSymbol}</span>`;
}

function clearCmsIcon(targetInputId, previewId, defaultSymbol = '🖼️') {
  const targetEl = document.getElementById(targetInputId);
  if (targetEl) {
    targetEl.value = '';
    targetEl.dispatchEvent(new Event('input', { bubbles: true }));
  }
  updateIconPreview(previewId, '', defaultSymbol);
  showToast("Ikonka tozalab birlamchi holat tiklandi", "info");
  triggerLiveSync();
}

async function uploadCmsIcon(fileInput, targetInputId, previewId) {
  const file = fileInput.files[0];
  if (!file) return;

  // Agar SVG fayl bo'lsa va matnli SVG kiritish maydoni bo'lsa (masalan Logo SVG):
  if (file.name.toLowerCase().endsWith('.svg') && targetInputId === 'cmsLogoSvg') {
    const reader = new FileReader();
    reader.onload = function(e) {
      const svgContent = e.target.result;
      const targetEl = document.getElementById(targetInputId);
      if (targetEl) {
        targetEl.value = svgContent;
        targetEl.dispatchEvent(new Event('input', { bubbles: true }));
      }
      if (previewId) updateIconPreview(previewId, svgContent);
      showToast("Notebookdan .SVG kodi muvaffaqiyatli yuklandi!", "success");
      triggerLiveSync();
    };
    reader.readAsText(file);
    fileInput.value = '';
    return;
  }

  // Rasm yoki SVG faylni serverga yuklash (PNG, JPG, WebP, SVG, ICO)
  const formData = new FormData();
  formData.append('file', file);

  try {
    showToast("Ikonka notebookdan yuklanmoqda...", "info");
    const res = await fetch(`${API_BASE}/upload-avatar`, {
      method: 'POST',
      body: formData
    });
    if (!res.ok) throw new Error('Yuklashda server xatoligi');
    const data = await res.json();
    const targetEl = document.getElementById(targetInputId);
    if (targetEl) {
      targetEl.value = data.url;
      targetEl.dispatchEvent(new Event('input', { bubbles: true }));
    }
    if (previewId) {
      updateIconPreview(previewId, data.url);
    }
    showToast('Ikonka notebookdan muvaffaqiyatli yuklandi!', 'success');
    triggerLiveSync();
  } catch (e) {
    console.error('Upload error:', e);
    showToast('Faylni yuklashda xatolik: ' + e.message, 'error');
  } finally {
    fileInput.value = '';
  }
}

function initAllIconPreviews() {
  updateIconPreview('preview_cmsLogoSvg', getVal('cmsLogoSvg'), '🌐');
  updateIconPreview('preview_cmsLogoImageUrl', getVal('cmsLogoImageUrl'), '🖼️');

  const card1Val = getVal('cmsCard1CustomIcon');
  updateIconPreview('preview_cmsCard1CustomIcon', card1Val, '👥');

  const card2Val = getVal('cmsCard2CustomIcon');
  updateIconPreview('preview_cmsCard2CustomIcon', card2Val, '📈');

  updateIconPreview('preview_cmsStep1Icon', getVal('cmsStep1Icon'), '👤');
  updateIconPreview('preview_cmsStep2Icon', getVal('cmsStep2Icon'), '📝');
  updateIconPreview('preview_cmsStep3Icon', getVal('cmsStep3Icon'), '✨');

  updateIconPreview('preview_cmsFeat1CustomIcon', getVal('cmsFeat1CustomIcon'), '⭐');
  updateIconPreview('preview_cmsFeat2CustomIcon', getVal('cmsFeat2CustomIcon'), '🗺️');
  updateIconPreview('preview_cmsFeat3CustomIcon', getVal('cmsFeat3CustomIcon'), '✈️');
  updateIconPreview('preview_cmsFeat4CustomIcon', getVal('cmsFeat4CustomIcon'), '🔒');

  const iconInputs = [
    ['cmsLogoSvg', 'preview_cmsLogoSvg', '🌐'],
    ['cmsLogoImageUrl', 'preview_cmsLogoImageUrl', '🖼️'],
    ['cmsCard1CustomIcon', 'preview_cmsCard1CustomIcon', '👥'],
    ['cmsCard2CustomIcon', 'preview_cmsCard2CustomIcon', '📈'],
    ['cmsStep1Icon', 'preview_cmsStep1Icon', '👤'],
    ['cmsStep2Icon', 'preview_cmsStep2Icon', '📝'],
    ['cmsStep3Icon', 'preview_cmsStep3Icon', '✨'],
    ['cmsFeat1CustomIcon', 'preview_cmsFeat1CustomIcon', '⭐'],
    ['cmsFeat2CustomIcon', 'preview_cmsFeat2CustomIcon', '🗺️'],
    ['cmsFeat3CustomIcon', 'preview_cmsFeat3CustomIcon', '✈️'],
    ['cmsFeat4CustomIcon', 'preview_cmsFeat4CustomIcon', '🔒']
  ];

  iconInputs.forEach(([inputId, prevId, defSym]) => {
    const el = document.getElementById(inputId);
    if (el && !el.__previewBound) {
      el.__previewBound = true;
      el.addEventListener('input', () => {
        updateIconPreview(prevId, el.value, defSym);
        triggerLiveSync();
      });
    }
  });
}


// ==============================================================================
// LIVE VISUAL BUILDER & SYNC HELPERS
// ==============================================================================
function setSliderVal(sliderId, badgeId, valStr) {
  const num = parseInt(valStr, 10);
  const slider = document.getElementById(sliderId);
  const badge = document.getElementById(badgeId);
  if (slider && !isNaN(num)) slider.value = num;
  if (badge) badge.textContent = (isNaN(num) ? valStr : num + 'px');
}

function updateSizeInput(inputId, badgeId, unit = 'px') {
  const el = document.getElementById(inputId);
  const badge = document.getElementById(badgeId);
  if (el && badge) {
    badge.textContent = el.value + unit;
  }
  triggerLiveSync();
}

function updateLayoutInput(inputId, badgeId, unit = 'px', cssVar = '') {
  const el = document.getElementById(inputId);
  const badge = document.getElementById(badgeId);
  if (el && badge) {
    badge.textContent = el.value + unit;
  }
  const frame = document.getElementById('liveSiteFrame');
  if (frame && frame.contentWindow && cssVar && el) {
    try {
      frame.contentWindow.document.documentElement.style.setProperty(cssVar, el.value + unit);
    } catch (e) {}
  }
  triggerLiveSync();
}

function applyContainerPreset(val) {
  const badge = document.getElementById('cmsLayoutContainerMaxWidthVal');
  const slider = document.getElementById('cmsLayoutContainerMaxWidth');
  if (badge) badge.textContent = val;
  if (slider && val !== '100%') {
    slider.value = parseInt(val, 10);
  }
  const frame = document.getElementById('liveSiteFrame');
  if (frame && frame.contentWindow) {
    try {
      frame.contentWindow.document.documentElement.style.setProperty('--container-max-width', val);
    } catch (e) {}
  }
  triggerLiveSync();
}

function setCmsMode(mode) {
  const container = document.getElementById('cmsSplitContainer');
  if (!container) return;
  document.querySelectorAll('.cms-mode-btn').forEach(b => b.classList.remove('active'));
  const btn = document.getElementById(`btnMode${mode.charAt(0).toUpperCase() + mode.slice(1)}`);
  if (btn) btn.classList.add('active');
  container.className = `cms-split-container mode-${mode}`;
  const devWrap = document.getElementById('cmsDeviceSwitchWrap');
  if (devWrap) devWrap.style.display = (mode === 'form') ? 'none' : 'inline-flex';
}

function setCmsDevice(dev) {
  const frame = document.getElementById('liveSiteFrame');
  if (!frame) return;
  document.querySelectorAll('.cms-device-btn').forEach(b => b.classList.remove('active'));
  const btn = document.getElementById(`devBtn${dev.charAt(0).toUpperCase() + dev.slice(1)}`);
  if (btn) btn.classList.add('active');
  frame.className = `browser-viewport-iframe dev-${dev}`;
}

function reloadLiveFrame() {
  const frame = document.getElementById('liveSiteFrame');
  if (frame) {
    frame.src = frame.src;
    showToast("Jonli ko'rinish qayta yuklandi", "info");
  }
}

function buildCmsPayload() {
  const heroTitleSize = document.getElementById('cmsHeroTitleSize') ? document.getElementById('cmsHeroTitleSize').value + 'px' : '54px';
  const heroSubtitleSize = document.getElementById('cmsHeroSubtitleSize') ? document.getElementById('cmsHeroSubtitleSize').value + 'px' : '16px';
  const heroHighlightBg = document.getElementById('cmsHeroHighlightBg') ? document.getElementById('cmsHeroHighlightBg').value : '#0084d1';

  const statNumSize = document.getElementById('cmsStatNumSize') ? document.getElementById('cmsStatNumSize').value + 'px' : '44px';
  const statLabelSize = document.getElementById('cmsStatLabelSize') ? document.getElementById('cmsStatLabelSize').value + 'px' : '12px';

  const chooseTitleSize = document.getElementById('cmsChooseTitleSize') ? document.getElementById('cmsChooseTitleSize').value + 'px' : '36px';
  const cardTitleSize = document.getElementById('cmsCardTitleSize') ? document.getElementById('cmsCardTitleSize').value + 'px' : '18px';
  const cardDescSize = document.getElementById('cmsCardDescSize') ? document.getElementById('cmsCardDescSize').value + 'px' : '14px';
  const cardIconSize = document.getElementById('cmsCardIconSize') ? document.getElementById('cmsCardIconSize').value + 'px' : '34px';

  return {
    layout: {
      container_max_width: document.getElementById('cmsLayoutContainerMaxWidthVal') ? document.getElementById('cmsLayoutContainerMaxWidthVal').textContent : '1180px',
      container_padding: document.getElementById('cmsLayoutContainerPaddingVal') ? document.getElementById('cmsLayoutContainerPaddingVal').textContent : '24px',
      section_spacing: document.getElementById('cmsLayoutSectionSpacingVal') ? document.getElementById('cmsLayoutSectionSpacingVal').textContent : '85px',
      nav_max_width: document.getElementById('cmsLayoutNavMaxWidthVal') ? document.getElementById('cmsLayoutNavMaxWidthVal').textContent : '1040px',
      hero_content_max_width: document.getElementById('cmsLayoutHeroMaxWidthVal') ? document.getElementById('cmsLayoutHeroMaxWidthVal').textContent : '820px',
      stats_card_max_width: document.getElementById('cmsLayoutStatsMaxWidthVal') ? document.getElementById('cmsLayoutStatsMaxWidthVal').textContent : '980px',
      cta_card_max_width: document.getElementById('cmsLayoutCtaMaxWidthVal') ? document.getElementById('cmsLayoutCtaMaxWidthVal').textContent : '1000px',
      card_border_radius: document.getElementById('cmsLayoutCardRadiusVal') ? document.getElementById('cmsLayoutCardRadiusVal').textContent : '24px',
      card_gap: document.getElementById('cmsLayoutCardGapVal') ? document.getElementById('cmsLayoutCardGapVal').textContent : '28px'
    },
    general: {
      site_name: getVal('cmsSiteName') || 'DevStartBridge',
      logo_text: getVal('cmsLogoText') || 'DevStartBridge',
      logo_icon_type: getVal('cmsLogoIconType') || 'svg',
      logo_svg: document.getElementById('cmsLogoSvg') ? document.getElementById('cmsLogoSvg').value : '',
      logo_image_url: getVal('cmsLogoImageUrl'),
      nav_btn_text: getVal('cmsNavBtnText') || 'Boshlash'
    },
    hero: {
      title_line1: getVal('cmsHeroTitleLine1'),
      title_highlight: getVal('cmsHeroTitleHighlight'),
      title_line2: getVal('cmsHeroTitleLine2'),
      subtitle: getVal('cmsHeroSubtitle'),
      widget_rec_name: getVal('cmsWidgetRecName'),
      widget_cal_title: getVal('cmsWidgetCalTitle'),
      title_size: heroTitleSize,
      subtitle_size: heroSubtitleSize,
      highlight_bg: heroHighlightBg
    },
    ticker: {
      top_label: getVal('cmsTickerTopLabel') || 'KIMLAR UCHUN',
      roles: getVal('cmsTickerRoles').split(',').map(s => s.trim()).filter(Boolean)
    },
    stats: {
      stat1_number: getVal('cmsStat1Num') || '173',
      stat1_label: getVal('cmsStat1Label') || 'UMUMIY TASHRIFLAR',
      stat2_number: getVal('cmsStat2Num') || '8',
      stat2_label: getVal('cmsStat2Label') || 'HAMKOR KOMPANIYALAR',
      stat3_number: getVal('cmsStat3Num') || '12',
      stat3_label: getVal('cmsStat3Label') || 'JAMOADOSHLAR SONI',
      num_size: statNumSize,
      label_size: statLabelSize
    },
    choose: {
      title: getVal('cmsChooseTitle'),
      subtitle: getVal('cmsChooseSubtitle'),
      card1_icon_type: getVal('cmsCard1IconType'),
      card1_custom_icon: getVal('cmsCard1CustomIcon'),
      card1_title: getVal('cmsCard1Title'),
      card1_desc: getVal('cmsCard1Desc'),
      card1_btn_text: getVal('cmsCard1Btn'),
      card2_icon_type: getVal('cmsCard2IconType'),
      card2_custom_icon: getVal('cmsCard2CustomIcon'),
      card2_title: getVal('cmsCard2Title'),
      card2_desc: getVal('cmsCard2Desc'),
      card2_btn_text: getVal('cmsCard2Btn'),
      title_size: chooseTitleSize,
      card_title_size: cardTitleSize,
      card_desc_size: cardDescSize,
      icon_size: cardIconSize
    },
    steps: {
      tag: getVal('cmsStepsTag'),
      title: getVal('cmsStepsTitle'),
      subtitle: getVal('cmsStepsSubtitle'),
      step1_title: getVal('cmsStep1Title'),
      step1_icon: getVal('cmsStep1Icon'),
      step1_desc: getVal('cmsStep1Desc'),
      step2_title: getVal('cmsStep2Title'),
      step2_icon: getVal('cmsStep2Icon'),
      step2_desc: getVal('cmsStep2Desc'),
      step3_title: getVal('cmsStep3Title'),
      step3_icon: getVal('cmsStep3Icon'),
      step3_desc: getVal('cmsStep3Desc'),
      step1_scale: getVal('cmsStep1Scale') || '1.0',
      step2_scale: getVal('cmsStep2Scale') || '1.0',
      step3_scale: getVal('cmsStep3Scale') || '1.0'
    },
    analysis: {
      title: getVal('cmsAnalysisTitle'),
      subtitle: getVal('cmsAnalysisSubtitle')
    },
    features: {
      tag: getVal('cmsFeaturesTag'),
      title: getVal('cmsFeaturesTitle'),
      subtitle: getVal('cmsFeaturesSubtitle'),
      item1_icon_type: getVal('cmsFeat1IconType'),
      item1_custom_icon: getVal('cmsFeat1CustomIcon'),
      item1_title: getVal('cmsFeat1Title'),
      item1_desc: getVal('cmsFeat1Desc'),
      item2_icon_type: getVal('cmsFeat2IconType'),
      item2_custom_icon: getVal('cmsFeat2CustomIcon'),
      item2_title: getVal('cmsFeat2Title'),
      item2_desc: getVal('cmsFeat2Desc'),
      item3_icon_type: getVal('cmsFeat3IconType'),
      item3_custom_icon: getVal('cmsFeat3CustomIcon'),
      item3_title: getVal('cmsFeat3Title'),
      item3_desc: getVal('cmsFeat3Desc'),
      item4_icon_type: getVal('cmsFeat4IconType'),
      item4_custom_icon: getVal('cmsFeat4CustomIcon'),
      item4_title: getVal('cmsFeat4Title'),
      item4_desc: getVal('cmsFeat4Desc')
    },
    cta: {
      title: getVal('cmsCtaTitle'),
      subtitle: getVal('cmsCtaSubtitle'),
      btn_primary_text: getVal('cmsCtaBtn1'),
      btn_secondary_text: getVal('cmsCtaBtn2')
    },
    footer: {
      copyright: getVal('cmsFooterCopyright'),
      email: getVal('cmsFooterEmail'),
      phone: getVal('cmsFooterPhone'),
      privacy_alert_text: getVal('cmsFooterPrivacyAlert')
    }
  };
}

function triggerLiveSync() {
  const frame = document.getElementById('liveSiteFrame');
  if (!frame || !frame.contentWindow) return;
  const payload = buildCmsPayload();
  try {
    frame.contentWindow.postMessage({ type: 'APPLY_CMS_SETTINGS', settings: payload }, '*');
  } catch (e) {
    console.warn('Sync postMessage warning:', e);
  }
}

async function saveSiteSettings() {
  const frame = document.getElementById('liveSiteFrame');
  const payload = buildCmsPayload();

  // If in-place editor frame is active, notify it
  if (frame && frame.contentWindow) {
    try {
      frame.contentWindow.postMessage({ type: 'TRIGGER_SAVE' }, '*');
    } catch (e) {
      console.warn('Frame save fallback to form payload');
    }
  }

  try {
    const res = await fetch(`${API_BASE}/settings`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error("Saqlashda server xatoligi");
    const data = await res.json();
    cachedSiteSettings = data.settings || payload;
    showToast("Barcha o'zgarishlar va o'lchamlar muvaffaqiyatli saqlandi!", "success");
    triggerLiveSync();
  } catch (err) {
    console.error('Save error:', err);
    showToast("Saqlashda xatolik yuz berdi: " + err.message, "error");
  }
}

// Jonli Sayt Muharriridan kelgan xabarlarni tinglash
window.addEventListener('message', (event) => {
  if (!event.data) return;
  if (event.data.type === 'ON_PAGE_SAVED') {
    showToast("Saytdagi barcha o'zgarishlar muvaffaqiyatli saqlandi!", "success");
    if (event.data.payload) {
      cachedSiteSettings = event.data.payload;
    }
  } else if (event.data.type === 'ON_PAGE_DIRTY') {
    // Unsaved changes
  }
});

async function resetSiteSettings() {
  if (!confirm("Barcha sozlamalar va o'lchamlarni birlamchi holatga qaytarmoqchimisiz?")) return;
  try {
    const res = await fetch(`${API_BASE}/settings/reset`, { method: 'POST' });
    if (!res.ok) throw new Error("Qaytarishda server xatoligi");
    showToast("Sayt sozlamalari birlamchi holatga qaytarildi!", "info");
    await loadSiteSettings();
    triggerLiveSync();
  } catch (err) {
    console.error('Reset error:', err);
    showToast("Qaytarishda xatolik yuz berdi", "error");
  }
}

// ==============================================================================
// 7. AUDIT LOGS VA MODERATSIYA (SECURITY & UGC)
// ==============================================================================
async function loadAuditLogs() {
  const tbody = document.getElementById('auditLogsTableBody');
  if (!tbody) return;
  tbody.innerHTML = '<tr><td colspan="6" style="text-align:center; color:var(--text-muted); padding:20px;">Yuklanmoqda...</td></tr>';
  try {
    const res = await fetch(`${API_BASE}/audit-logs`);
    if (!res.ok) throw new Error('Audit loglar yuklanmadi');
    const logs = await res.json();
    if (!Array.isArray(logs) || logs.length === 0) {
      tbody.innerHTML = '<tr><td colspan="6" style="text-align:center; color:var(--text-muted); padding:20px;">Hozircha audit loglar mavjud emas</td></tr>';
      return;
    }
    tbody.innerHTML = logs.map(l => `
      <tr>
        <td style="font-size:12px; font-family:monospace; color:var(--text-muted);">${l.created_at ? new Date(l.created_at).toLocaleString() : '-'}</td>
        <td><span class="status-badge" style="background:#e0f2fe; color:#0369a1; font-weight:700;">${escapeHtml(l.action)}</span></td>
        <td style="font-size:12.5px; font-weight:600;">${escapeHtml(l.user_email || ('User #' + (l.user_id || 'System')))}</td>
        <td style="font-size:12px; color:var(--text-muted);">${escapeHtml(l.entity_name || '-')}</td>
        <td style="font-size:12px; font-family:monospace;">${escapeHtml(l.ip_address || '-')}</td>
        <td style="font-size:12px; color:var(--text-muted); max-width:240px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${escapeHtml(l.details || '-')}</td>
      </tr>
    `).join('');
  } catch (err) {
    console.error('Audit load error:', err);
    tbody.innerHTML = '<tr><td colspan="6" style="text-align:center; color:var(--danger); padding:20px;">Audit jurnali yuklanishida xatolik</td></tr>';
  }
}

async function loadModerationReports() {
  const tbody = document.getElementById('moderationTableBody');
  if (!tbody) return;
  tbody.innerHTML = '<tr><td colspan="6" style="text-align:center; color:var(--text-muted); padding:20px;">Yuklanmoqda...</td></tr>';
  try {
    const res = await fetch(`${API_BASE}/moderation-reports`, { headers: getAuthHeaders() });
    if (!res.ok) {
      tbody.innerHTML = '<tr><td colspan="6" style="text-align:center; color:var(--text-muted); padding:20px;">Shikoyatlar mavjud emas</td></tr>';
      return;
    }
    const reports = await res.json();
    const countBadge = document.getElementById('navCountReports');
    if (countBadge) countBadge.textContent = reports.length;
    if (!Array.isArray(reports) || reports.length === 0) {
      tbody.innerHTML = '<tr><td colspan="6" style="text-align:center; color:var(--text-muted); padding:20px;">Hech qanday shikoyat kelib tushmagan (Platforma toza)</td></tr>';
      return;
    }
    tbody.innerHTML = reports.map(r => `
      <tr>
        <td style="font-size:12px; color:var(--text-muted);">${r.created_at ? new Date(r.created_at).toLocaleString() : '-'}</td>
        <td style="font-size:13px; font-weight:600;">Foydalanuvchi #${r.reporter_id}</td>
        <td style="font-size:13px;">${r.reported_user_id ? 'Foydalanuvchi #' + r.reported_user_id : (r.project_id ? 'Loyiha #' + r.project_id : '-')}</td>
        <td><span class="status-badge busy" style="font-size:11px;">${escapeHtml(r.reason)}</span></td>
        <td style="font-size:12px; color:var(--text-muted); max-width:220px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${escapeHtml(r.details || '-')}</td>
        <td>
          <div style="display:flex; align-items:center; gap:8px;">
            <span class="status-badge" style="background:#fef3c7; color:#92400e; font-weight:600;">${escapeHtml(r.status)}</span>
            ${r.status === 'PENDING' ? `
              <button class="btn-xs-preset" onclick="handleModerationActionDirect(${r.id}, 'RESOLVED')" title="Hal qilindi deb belgilash" style="color:#059669; border-color:#a7f3d0; cursor:pointer;">✓ Hal qilish</button>
              <button class="btn-xs-preset" onclick="handleModerationActionDirect(${r.id}, 'DISMISSED')" title="Bekor qilish" style="color:#64748b; border-color:#cbd5e1; cursor:pointer;">✕ Rad etish</button>
              ${r.reported_user_id ? `<button class="btn-xs-preset" onclick="handleModerationActionDirect(${r.id}, 'BLOCK_USER')" title="Qoidabuzarni bloklash" style="color:#dc2626; border-color:#fca5a5; cursor:pointer;">🚫 Bloklash</button>` : ''}
            ` : ''}
          </div>
        </td>
      </tr>
    `).join('');
  } catch (err) {
    console.error('Moderation load error:', err);
    tbody.innerHTML = '<tr><td colspan="6" style="text-align:center; color:var(--text-muted); padding:20px;">Hozircha shikoyatlar mavjud emas</td></tr>';
  }
}

async function updateReportStatus(reportId, newStatus) {
  try {
    const res = await fetch(`${API_BASE}/moderation-reports/${reportId}/status?status_val=${newStatus}`, {
      method: 'POST'
    });
    if (!res.ok) throw new Error("Holatni yangilab bo'lmadi");
    showToast(`Shikoyat holati '${newStatus}' ga o'zgartirildi`, 'success');
    await loadModerationReports();
  } catch (e) {
    console.error(e);
    showToast(e.message, 'error');
  }
}




// ==============================================================================
// /* === ENTERPRISE ADMIN EXTENSIONS (RBAC, USERS, I18N, CHARTS, BACKUP) === */
// ==============================================================================

// --- 1. MULTILINGUAL SUPPORT (i18n) ---
let currentAdminLang = localStorage.getItem('devstart_admin_lang') || 'uz';

const I18N_DICT = {
  uz: {
    nav_main: "Asosiy Bo'limlar",
    tab_dashboard: "Boshqaruv Paneli",
    tab_users: "Foydalanuvchilar & RBAC",
    tab_specialists: "Mutaxassislar",
    tab_faqs: "FAQ Savollar",
    nav_resources: "Platforma Resurslari",
    tab_projects: "Startap Loyihalari",
    tab_contracts: "Shartnomalar",
    tab_partners: "Hamkorlar",
    tab_broadcast: "Bildirishnomalar",
    tab_translations: "Ko'p tillilik (i18n)",
    nav_security: "Xavfsizlik & Monitoring",
    tab_audit: "Xavfsizlik & Audit",
    tab_moderation: "Shikoyatlar (UGC)",
    tab_system: "Zaxira & Tizim",
    nav_design: "Veb-Sayt Dizayni",
    tab_cms: "Saytni Tahrirlash (CMS)",
    btn_logout: "Chiqish",
    btn_add_user: "Yangi Foydalanuvchi",
    btn_export: "CSV Eksport"
  },
  uz_cyrl: {
    nav_main: "Асосий Бўлимлар",
    tab_dashboard: "Бошқарув Панели",
    tab_users: "Фойдаланувчилар & RBAC",
    tab_specialists: "Мутахассислар",
    tab_faqs: "FAQ Саволлар",
    nav_resources: "Платформа Ресурслари",
    tab_projects: "Стартап Лойиҳалари",
    tab_contracts: "Шартномалар",
    tab_partners: "Ҳамкорлар",
    tab_broadcast: "Билдиришномалар",
    tab_translations: "Кўп тиллилик (i18n)",
    nav_security: "Хавфсизлик & Мониторинг",
    tab_audit: "Хавфсизлик & Аудит",
    tab_moderation: "Шикоятлар (UGC)",
    tab_system: "Захира & Тизим",
    nav_design: "Веб-Сайт Дизайни",
    tab_cms: "Сайтни Таҳрирлаш (CMS)",
    btn_logout: "Чиқиш",
    btn_add_user: "Янги Фойдаланувчи",
    btn_export: "CSV Экспорт"
  },
  ru: {
    nav_main: "Основные Разделы",
    tab_dashboard: "Панель Управления",
    tab_users: "Пользователи и RBAC",
    tab_specialists: "Специалисты",
    tab_faqs: "База Знаний (FAQ)",
    nav_resources: "Ресурсы Платформы",
    tab_projects: "Стартап Проекты",
    tab_contracts: "Смарт-Контракты",
    tab_partners: "Партнеры",
    tab_broadcast: "Уведомления",
    tab_translations: "Мультиязычность (i18n)",
    nav_security: "Безопасность и Аудит",
    tab_audit: "Журнал Безопасности",
    tab_moderation: "Жалобы (UGC)",
    tab_system: "Бэкап и Система",
    nav_design: "Дизайн Сайта",
    tab_cms: "Редактор Сайта (CMS)",
    btn_logout: "Выйти",
    btn_add_user: "Новый Пользователь",
    btn_export: "Экспорт CSV"
  },
  en: {
    nav_main: "Main Sections",
    tab_dashboard: "Dashboard",
    tab_users: "Users & RBAC",
    tab_specialists: "Specialists",
    tab_faqs: "FAQ Database",
    nav_resources: "Platform Resources",
    tab_projects: "Startup Projects",
    tab_contracts: "Digital Contracts",
    tab_partners: "Partners",
    tab_broadcast: "Announcements",
    tab_translations: "Internationalization (i18n)",
    nav_security: "Security & Monitoring",
    tab_audit: "Security & Audit",
    tab_moderation: "Complaints (UGC)",
    tab_system: "Backup & Health",
    nav_design: "Website Design",
    tab_cms: "Live CMS Editor",
    btn_logout: "Logout",
    btn_add_user: "New User",
    btn_export: "Export CSV"
  }
};

function initThemeAndLanguage() {
  // Theme
  const isDark = localStorage.getItem('devstart_admin_theme') === 'dark';
  if (isDark) {
    document.body.classList.add('dark-theme');
    const icon = document.getElementById('themeToggleIcon');
    if (icon) icon.textContent = '☀️';
  }

  // Language
  const langSelect = document.getElementById('adminLangSelect');
  if (langSelect) {
    langSelect.value = currentAdminLang;
  }
  applyLanguage(currentAdminLang);
}

function toggleDarkMode() {
  const isDark = document.body.classList.toggle('dark-theme');
  localStorage.setItem('devstart_admin_theme', isDark ? 'dark' : 'light');
  const icon = document.getElementById('themeToggleIcon');
  if (icon) icon.textContent = isDark ? '☀️' : '🌙';
  showToast(isDark ? "Tungi rejim yoqildi" : "Kunduzgi rejim yoqildi", "info");
}

function changeAdminLanguage(lang) {
  currentAdminLang = lang;
  localStorage.setItem('devstart_admin_lang', lang);
  applyLanguage(lang);
  showToast("Til o'zgartirildi: " + lang.toUpperCase(), "info");

  try {
    const token = localStorage.getItem('devstart_admin_token') || localStorage.getItem('access_token');
    if (token) {
      fetch(`${API_HOST}/api/v1/profile/language`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ language: lang })
      }).catch(() => {});
    }
  } catch (e) {}
}

function applyLanguage(lang) {
  const dict = I18N_DICT[lang] || I18N_DICT.uz;
  document.querySelectorAll('[data-i18n]').forEach(el => {
    const key = el.getAttribute('data-i18n');
    if (dict[key]) {
      el.textContent = dict[key];
    }
  });
}

function toggleSidebar() {
  const sb = document.querySelector('.admin-sidebar');
  if (sb) sb.classList.toggle('open');
}


// --- 2. AUTHENTICATION & SESSION (JWT + RBAC) ---
let currentAdminUser = null;

function getAuthHeaders() {
  const token = localStorage.getItem('devstart_admin_token');
  const headers = { 'Content-Type': 'application/json' };
  if (token) headers['Authorization'] = 'Bearer ' + token;
  return headers;
}

async function initAdminAuth() {
  const token = localStorage.getItem('devstart_admin_token');
  if (!token) {
    document.body.classList.remove('authenticated');
    showAdminLoginOverlay();
    return;
  }
  try {
    const res = await fetch(`${API_BASE}/auth/me`, { headers: getAuthHeaders() });
    if (res.ok) {
      currentAdminUser = await res.json();
      document.body.classList.add('authenticated');
      updateAdminChip();
      hideAdminLoginOverlay();
    } else {
      document.body.classList.remove('authenticated');
      localStorage.removeItem('devstart_admin_token');
      if (res.status === 403) {
        alert("Ruxsat berilmagan hisob! Siz asosiy saytga yo'naltirilmoqdasiz.");
        window.location.href = window.location.hostname.endsWith('devstartbridge.uz') ? "https://devstartbridge.uz/" : "/";
        return;
      }
      showAdminLoginOverlay();
    }
  } catch (e) {
    document.body.classList.remove('authenticated');
    showAdminLoginOverlay();
  }
}

function updateAdminChip() {
  if (!currentAdminUser) return;
  const nameEl = document.getElementById('topbarAdminName');
  const roleEl = document.getElementById('topbarAdminRole');
  const avatarEl = document.getElementById('topbarAdminAvatar');
  if (nameEl) nameEl.textContent = currentAdminUser.full_name;
  if (roleEl) roleEl.textContent = currentAdminUser.role;
  if (avatarEl) avatarEl.textContent = getInitials(currentAdminUser.full_name);
}

function showAdminLoginOverlay() {
  document.body.classList.remove('authenticated');
  const overlay = document.getElementById('adminLoginOverlay');
  if (overlay) overlay.style.display = 'flex';
}

function hideAdminLoginOverlay() {
  const overlay = document.getElementById('adminLoginOverlay');
  if (overlay) overlay.style.display = 'none';
}

async function handleAdminLoginSubmit(e) {
  e.preventDefault();
  const loginVal = document.getElementById('loginAdminEmail').value.trim();
  const pwdInput = document.getElementById('loginAdminPassword');
  const password = pwdInput ? pwdInput.value : '';

  if (!loginVal || !password) {
    showToast("Telefon raqami yoki login va parolni kiriting", "error");
    return;
  }

  try {
    const res = await fetch(`${API_BASE}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: loginVal, login: loginVal, phone: loginVal, password })
    });
    if (!res.ok) {
      // Parol noto'g'ri bo'lsa yoki ruxsatsiz bo'lsa: darhol 404 ga o'tsin avto
      window.location.replace(window.location.hostname.endsWith('devstartbridge.uz') ? "https://devstartbridge.uz/404" : "/404");
      return;
    }

    const data = await res.json();
    localStorage.setItem('devstart_admin_token', data.access_token);
    currentAdminUser = data.user || {
      id: data.user_id,
      full_name: data.full_name || 'Admin',
      role: data.role || 'SUPER_ADMIN',
      email: data.email,
      phone: data.phone
    };
    document.body.classList.add('authenticated');
    updateAdminChip();
    hideAdminLoginOverlay();
    showToast(`Xush kelibsiz, ${currentAdminUser.full_name}!`, "success");
    loadAllData();
  } catch (err) {
    showToast(err.message, "error");
  }
}

function handleAdminLogout() {
  if (!confirm("Admin boshqaruv panelidan chiqmoqchimisiz?")) return;
  localStorage.removeItem('devstart_admin_token');
  currentAdminUser = null;
  document.body.classList.remove('authenticated');
  showAdminLoginOverlay();
  showToast("Tizimdan muvaffaqiyatli chiqildi", "info");
}

async function openRbacMatrixModal() {
  try {
    const res = await fetch(`${API_BASE}/roles-permissions`);
    if (!res.ok) throw new Error("Rollar ro'yxati yuklanmadi");
    const data = await res.json();
    const container = document.getElementById('rbacMatrixContainer');
    if (!container) return;

    let html = `
      <div style="margin-bottom:16px; font-size:13px; color:var(--text-muted);">
        Har bir ma'muriy rol uchun tizimdagi harakatlar va ruxsatlar taqsimoti:
      </div>
      <table class="admin-table">
        <thead>
          <tr>
            <th>Rol</th>
            <th>Tavsifi</th>
            <th>Ruxsatlar Soni</th>
            <th>Huquqlari</th>
          </tr>
        </thead>
        <tbody>
    `;

    for (const r of data.roles) {
      const isSuper = r.id === 'SUPER_ADMIN';
      const permsBadge = isSuper 
        ? '<span class="role-badge super-admin">★ BARCHA RUXSATLAR (ALL)</span>'
        : r.permissions.slice(0, 4).map(p => `<span class="skill-tag" style="font-size:10.5px;">${p}</span>`).join(' ') + (r.permissions.length > 4 ? ` <span style="font-size:11px; color:var(--text-muted);">+${r.permissions.length - 4} ta</span>` : '');

      html += `
        <tr>
          <td><span class="role-badge ${r.id.toLowerCase().replace('_', '-')}">${r.name}</span></td>
          <td style="font-size:12.5px;">${escapeHtml(r.description)}</td>
          <td><b>${r.permissions.length} ta</b></td>
          <td>${permsBadge}</td>
        </tr>
      `;
    }

    html += `</tbody></table>`;
    container.innerHTML = html;
    openModal('rbacMatrixModal');
  } catch (err) {
    showToast(err.message, "error");
  }
}


// --- 3. DYNAMIC CHARTS IN DASHBOARD ---
async function loadChartsData() {
  try {
    const res = await fetch(`${API_BASE}/stats/chart-data`);
    if (!res.ok) return;
    const data = await res.json();

    // 1. Render Registration Trend SVG Chart
    const trendContainer = document.getElementById('regTrendChart');
    if (trendContainer && Array.isArray(data.registration_trend)) {
      const maxVal = Math.max(...data.registration_trend.map(d => d.users), 1);
      trendContainer.innerHTML = data.registration_trend.map(d => {
        const heightPct = Math.max(12, Math.round((d.users / maxVal) * 100));
        return `
          <div class="chart-bar-group">
            <span class="chart-bar-val">${d.users}</span>
            <div class="chart-bar" style="height: ${heightPct}px;" title="${d.date}: ${d.users} ta yangi foydalanuvchi"></div>
            <span class="chart-bar-label">${d.date}</span>
          </div>
        `;
      }).join('');
    }

    // 2. Render Categories List
    const catContainer = document.getElementById('catChartList');
    if (catContainer && Array.isArray(data.categories_distribution)) {
      const totalCat = data.categories_distribution.reduce((acc, c) => acc + c.count, 0) || 1;
      catContainer.innerHTML = data.categories_distribution.map(c => {
        const pct = Math.round((c.count / totalCat) * 100);
        return `
          <div style="margin-bottom: 12px;">
            <div style="display:flex; justify-content:space-between; font-size:13px; font-weight:600; margin-bottom:4px;">
              <span>${escapeHtml(c.label)}</span>
              <span style="color:var(--primary); font-weight:700;">${c.count} ta (${pct}%)</span>
            </div>
            <div style="width:100%; height:7px; background:#f1f5f9; border-radius:999px; overflow:hidden;">
              <div style="width:${pct}%; height:100%; background:linear-gradient(90deg, #38bdf8, #0284c7); border-radius:999px;"></div>
            </div>
          </div>
        `;
      }).join('');
    }

  } catch (err) {
    console.warn("Chart data load error:", err);
  }
}

function clearAdminCache() {
  loadStats();
  loadChartsData();
  showToast("Tizim statistikasi va kesh yangilandi!", "success");
}


// --- 4. USERS MANAGEMENT (CRUD, SEARCH, FILTER, PAGINATION, BULK) ---
let usersData = [];
let usersCurrentPage = 1;
let usersTotalPages = 1;
let selectedUserIds = new Set();
let editingUserId = null;

async function loadUsers(page = 1) {
  usersCurrentPage = page;
  const tbody = document.getElementById('usersTableBody');
  if (tbody) tbody.innerHTML = '<tr><td colspan="7" style="text-align:center; padding:20px; color:var(--text-muted);">Foydalanuvchilar yuklanmoqda...</td></tr>';

  try {
    const search = document.getElementById('userSearchInput')?.value || '';
    const role = document.getElementById('userRoleFilter')?.value || '';
    const status = document.getElementById('userStatusFilter')?.value || '';

    const params = new URLSearchParams();
    params.append('page', page);
    params.append('limit', 12);
    if (search) params.append('search', search);
    if (role) params.append('role', role);
    if (status) params.append('is_active', status);

    const res = await fetch(`${API_BASE}/users?${params.toString()}`, { headers: getAuthHeaders() });
    if (!res.ok) throw new Error("Foydalanuvchilarni yuklab bo'lmadi");
    const data = await res.json();

    usersData = data.items || [];
    usersTotalPages = data.pages || 1;

    const countBadge = document.getElementById('navCountUsers');
    if (countBadge) countBadge.textContent = data.total;
    const filterCount = document.getElementById('usersFilterCount');
    if (filterCount) filterCount.textContent = `(${data.total} ta)`;

    renderUsersTable();
    renderUsersPagination(data.total, data.page, data.pages);
  } catch (err) {
    console.error("Users load error:", err);
    if (tbody) tbody.innerHTML = '<tr><td colspan="7" style="text-align:center; padding:20px; color:var(--danger);">Yuklashda xatolik yuz berdi</td></tr>';
  }
}

function renderUsersTable() {
  const tbody = document.getElementById('usersTableBody');
  if (!tbody) return;

  if (usersData.length === 0) {
    tbody.innerHTML = '<tr><td colspan="7" style="text-align:center; padding:30px; color:var(--text-muted);">Foydalanuvchilar topilmadi</td></tr>';
    return;
  }

  tbody.innerHTML = usersData.map(u => {
    const isChecked = selectedUserIds.has(u.id);
    const roleClass = (u.role || 'founder').toLowerCase().replace('_', '-');
    return `
      <tr>
        <td>
          <input type="checkbox" value="${u.id}" ${isChecked ? 'checked' : ''} onchange="toggleSelectUser(${u.id}, this.checked)">
        </td>
        <td>
          <div style="display:flex; align-items:center; gap:10px;">
            <div style="width:34px; height:34px; border-radius:50%; background:#e0f2fe; color:#0284c7; display:flex; align-items:center; justify-content:center; font-weight:700; font-size:12px;">
              ${getInitials(u.full_name)}
            </div>
            <div>
              <div style="font-weight:700; color:var(--dark-navy);">${escapeHtml(u.full_name)} ${u.is_superuser ? '👑' : ''}</div>
              <div style="font-size:11.5px; color:var(--text-muted);">${escapeHtml(u.email || u.phone || "Aloqa yo'q")}</div>
            </div>
          </div>
        </td>
        <td>
          <span class="role-badge ${roleClass}">${escapeHtml(u.role)}</span>
        </td>
        <td>
          <span class="status-badge ${u.is_active ? 'available' : 'busy'}">
            ● ${u.is_active ? 'Faol' : 'Bloklangan'}
          </span>
        </td>
        <td>
          <b>${u.projects_count} ta loyiha</b>
        </td>
        <td style="font-size:12px; color:var(--text-muted);">
          ${u.created_at || '—'}
        </td>
        <td style="text-align:right;">
          <div style="display:inline-flex; gap:6px;">
            <button class="icon-btn" title="Foydalanuvchi nomidan kirish (Impersonate)" onclick="impersonateUserDirect(${u.id}, '${escapeHtml(u.full_name)}')">👤</button>
            <button class="icon-btn" title="Tahrirlash" onclick="openEditUserModal(${u.id})">✏️</button>
            <button class="icon-btn" title="Parolni yangilash" onclick="openResetPasswordModal(${u.id}, '${escapeHtml(u.full_name)}')">🔑</button>
            <button class="icon-btn ${u.is_active ? 'danger' : ''}" title="${u.is_active ? 'Bloklash' : 'Faollashtirish'}" onclick="toggleUserStatus(${u.id}, ${!u.is_active})">
              ${u.is_active ? '🚫' : '✓'}
            </button>
            <button class="icon-btn danger" title="O'chirish" onclick="deleteUser(${u.id}, '${escapeHtml(u.full_name)}')">🗑️</button>
          </div>
        </td>
      </tr>
    `;
  }).join('');
}

function renderUsersPagination(total, page, pages) {
  const info = document.getElementById('usersPaginationInfo');
  if (info) info.textContent = `Sahifa ${page} / ${pages} (Jami: ${total} ta foydalanuvchi)`;

  const container = document.getElementById('usersPaginationBtns');
  if (!container) return;

  let html = `
    <button class="btn-page" ${page <= 1 ? 'disabled' : ''} onclick="loadUsers(${page - 1})">&lsaquo; Oldingi</button>
  `;

  for (let i = 1; i <= pages; i++) {
    if (i === 1 || i === pages || (i >= page - 1 && i <= page + 1)) {
      html += `<button class="btn-page ${i === page ? 'active' : ''}" onclick="loadUsers(${i})">${i}</button>`;
    } else if (i === page - 2 || i === page + 2) {
      html += `<span style="padding:0 4px;">...</span>`;
    }
  }

  html += `
    <button class="btn-page" ${page >= pages ? 'disabled' : ''} onclick="loadUsers(${page + 1})">Keyingi &rsaquo;</button>
  `;

  container.innerHTML = html;
}

function toggleSelectUser(id, checked) {
  if (checked) selectedUserIds.add(id);
  else selectedUserIds.delete(id);
  updateUsersBulkBar();
}

function toggleSelectAllUsers(masterCheckbox) {
  if (masterCheckbox.checked) {
    usersData.forEach(u => selectedUserIds.add(u.id));
  } else {
    selectedUserIds.clear();
  }
  renderUsersTable();
  updateUsersBulkBar();
}

function updateUsersBulkBar() {
  const bar = document.getElementById('usersBulkBar');
  const countEl = document.getElementById('usersBulkCount');
  if (!bar) return;
  const count = selectedUserIds.size;
  if (count > 0) {
    bar.classList.add('active');
    if (countEl) countEl.textContent = `${count} ta foydalanuvchi tanlandi`;
  } else {
    bar.classList.remove('active');
  }
}

async function handleBulkUsers(action) {
  const ids = Array.from(selectedUserIds);
  if (ids.length === 0) return;

  if (action === 'delete' && !confirm(`Rostdan ham tanlangan ${ids.length} ta foydalanuvchini o'chirmoqchimisiz?`)) {
    return;
  }

  try {
    const res = await fetch(`${API_BASE}/users/bulk-action`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify({ action, ids })
    });
    if (!res.ok) throw new Error("Ommaviy amalni bajarib bo'lmadi");
    const data = await res.json();
    showToast(data.message, "success");
    selectedUserIds.clear();
    updateUsersBulkBar();
    loadUsers(usersCurrentPage);
    loadStats();
  } catch (err) {
    showToast(err.message, "error");
  }
}

function openAddUserModal() {
  editingUserId = null;
  document.getElementById('userModalTitle').textContent = "Yangi Foydalanuvchi / Admin Qo'shish";
  document.getElementById('userForm').reset();
  document.getElementById('adminUserId').value = '';
  document.getElementById('adminUserActive').checked = true;
  document.getElementById('adminUserPasswordGroup').style.display = 'block';
  openModal('userModal');
}

function openEditUserModal(id) {
  const user = usersData.find(u => u.id === id);
  if (!user) return;
  editingUserId = id;
  document.getElementById('userModalTitle').textContent = "Foydalanuvchi Ma'lumotlarini Tahrirlash";
  document.getElementById('adminUserId').value = user.id;
  document.getElementById('adminUserFullName').value = user.full_name || '';
  document.getElementById('adminUserEmail').value = user.email || '';
  document.getElementById('adminUserPhone').value = user.phone || '';
  document.getElementById('adminUserRole').value = user.role || 'FOUNDER';
  document.getElementById('adminUserActive').checked = user.is_active;
  document.getElementById('adminUserPasswordGroup').style.display = 'none';
  openModal('userModal');
}

async function handleUserFormSubmit(e) {
  e.preventDefault();
  const fullName = document.getElementById('adminUserFullName').value.trim();
  const email = document.getElementById('adminUserEmail').value.trim();
  const phone = document.getElementById('adminUserPhone').value.trim();
  const role = document.getElementById('adminUserRole').value;
  const isActive = document.getElementById('adminUserActive').checked;
  const password = document.getElementById('adminUserPassword').value;

  if (!fullName) {
    showToast("Ism va familiyani kiritish shart", "error");
    return;
  }

  const isTeamRole = ['SUPER_ADMIN', 'ADMIN', 'DEVELOPER', 'MANAGER', 'MODERATOR', 'OPERATOR'].includes(role);
  if (isTeamRole && !phone) {
    showToast("DevStartBridge jamoasi a'zolari uchun telefon raqami (kirish logini) kiritilishi shart!", "error");
    return;
  }
  if (!editingUserId && isTeamRole && (!password || password.length < 6)) {
    showToast("DevStartBridge jamoasi a'zolari uchun parol (kamida 6 ta belgi) kiritilishi shart!", "error");
    return;
  }

  try {
    let res;
    if (editingUserId) {
      res = await fetch(`${API_BASE}/users/${editingUserId}`, {
        method: 'PUT',
        headers: getAuthHeaders(),
        body: JSON.stringify({ full_name: fullName, email, phone, role, is_active: isActive })
      });
    } else {
      res = await fetch(`${API_BASE}/users`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({ full_name: fullName, email, phone, role, is_active: isActive, password: password || "DevStart2026!" })
      });
    }

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || "Saqlashda xatolik yuz berdi");
    }

    closeModal('userModal');
    showToast(editingUserId ? "Foydalanuvchi yangilandi!" : "Yangi foydalanuvchi yaratildi!", "success");
    loadUsers(usersCurrentPage);
    loadStats();
  } catch (err) {
    showToast(err.message, "error");
  }
}

async function toggleUserStatus(id, isActive) {
  try {
    const res = await fetch(`${API_BASE}/users/${id}/status?is_active=${isActive}`, {
      method: 'PATCH',
      headers: getAuthHeaders()
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || "Holatni o'zgartirib bo'lmadi");
    }
    showToast(`Foydalanuvchi ${isActive ? 'faollashtirildi' : 'bloklandi'}`, "success");
    loadUsers(usersCurrentPage);
  } catch (err) {
    showToast(err.message, "error");
  }
}

function openResetPasswordModal(id, name) {
  document.getElementById('resetUserId').value = id;
  document.getElementById('resetNewPassword').value = '';
  document.getElementById('resetUserPrompt').textContent = `"${name}" foydalanuvchisi uchun yangi parol o'rnating:`;
  openModal('userResetPasswordModal');
}

async function handleResetPasswordSubmit(e) {
  e.preventDefault();
  const id = document.getElementById('resetUserId').value;
  const newPass = document.getElementById('resetNewPassword').value.trim();

  if (newPass.length < 6) {
    showToast("Parol kamida 6 ta belgidan iborat bo'lishi kerak", "error");
    return;
  }

  try {
    const res = await fetch(`${API_BASE}/users/${id}/reset-password?new_password=${encodeURIComponent(newPass)}`, {
      method: 'POST',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error("Parolni yangilab bo'lmadi");
    closeModal('userResetPasswordModal');
    showToast("Parol muvaffaqiyatli yangilandi!", "success");
  } catch (err) {
    showToast(err.message, "error");
  }
}

async function deleteUser(id, name) {
  if (!confirm(`Rostdan ham "${name}" foydalanuvchisini o'chirmoqchimisiz?`)) return;

  try {
    const res = await fetch(`${API_BASE}/users/${id}`, {
      method: 'DELETE',
      headers: getAuthHeaders()
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || "O'chirishda xatolik");
    }
    showToast(`"${name}" o'chirildi!`, "success");
    loadUsers(usersCurrentPage);
    loadStats();
  } catch (err) {
    showToast(err.message, "error");
  }
}


// --- 5. BROADCAST NOTIFICATIONS & AI PUSH ---

async function generateAdminAINotification() {
  const audience = document.getElementById('aiBroadcastAudience')?.value || 'ALL';
  const prompt = document.getElementById('aiBroadcastPrompt')?.value.trim() || '';
  const btn = document.getElementById('btnGenerateAiBroadcast');
  const originalText = btn ? btn.innerHTML : '';

  if (btn) {
    btn.disabled = true;
    btn.innerHTML = '⏳ AI Tahlil qilmoqda...';
  }

  try {
    const res = await fetch(`${API_BASE}/notifications/ai-generate`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify({
        target_audience: audience,
        prompt: prompt || null
      })
    });

    if (!res.ok) throw new Error("AI tahlilda xatolik yuz berdi");
    const data = await res.json();

    // Formaga ma'lumotlarni to'ldirish
    if (document.getElementById('broadcastTargetRole')) {
      document.getElementById('broadcastTargetRole').value = data.target_audience || 'ALL';
    }
    if (document.getElementById('broadcastTitle')) {
      document.getElementById('broadcastTitle').value = data.title || '';
    }
    if (document.getElementById('broadcastSubtitle')) {
      document.getElementById('broadcastSubtitle').value = data.subtitle || '';
    }
    if (document.getElementById('broadcastMessage')) {
      document.getElementById('broadcastMessage').value = data.message || '';
    }
    if (document.getElementById('broadcastActionUrl')) {
      document.getElementById('broadcastActionUrl').value = data.action_url || '';
    }

    // AI Reasoning ko'rsatish
    const rBox = document.getElementById('aiBroadcastReasoningBox');
    const rText = document.getElementById('aiBroadcastReasoningText');
    if (rBox && rText && data.reasoning) {
      rText.textContent = data.reasoning + (data.estimated_reach ? ` (Taxminiy qamrov: ${data.estimated_reach} ta foydalanuvchi)` : '');
      rBox.style.display = 'block';
    }

    showToast("AI xabarnomani muvaffaqiyatli tuzdi! Matnni tekshirib yuborishingiz mumkin.", "success");
  } catch (err) {
    showToast(err.message, "error");
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = originalText;
    }
  }
}

async function loadNotificationHistory() {
  const tbody = document.getElementById('notifHistoryTableBody');
  const countEl = document.getElementById('notifHistoryCount');
  if (!tbody) return;

  try {
    const res = await fetch(`${API_BASE}/notifications/history`, { headers: getAuthHeaders() });
    if (!res.ok) return;
    const data = await res.json();
    const list = data.history || [];

    if (countEl) countEl.textContent = `Jami: ${data.total_notifications || list.length} ta`;

    if (list.length === 0) {
      tbody.innerHTML = `<tr><td colspan="6" style="text-align:center; padding:18px; color:var(--text-muted);">Yuborilgan xabarnomalar mavjud emas</td></tr>`;
      return;
    }

    tbody.innerHTML = list.map(item => {
      const dt = item.created_at ? new Date(item.created_at).toLocaleString('uz-UZ') : '-';
      const isReadBadge = item.is_read 
        ? `<span style="background:#e0f2fe; color:#0284c7; padding:3px 8px; border-radius:6px; font-size:11px; font-weight:700;">O'qilgan</span>` 
        : `<span style="background:#fef3c7; color:#b45309; padding:3px 8px; border-radius:6px; font-size:11px; font-weight:700;">Yangi</span>`;

      return `
        <tr>
          <td><strong>#${item.id}</strong></td>
          <td style="font-weight:700; color:var(--dark-navy);">${escapeHtml(item.title)}</td>
          <td>
            <div style="font-weight:600;">${escapeHtml(item.user_name || 'Foydalanuvchi')}</div>
            <div style="font-size:11.5px; color:var(--text-muted);">${escapeHtml(item.user_phone || '')}</div>
          </td>
          <td style="max-width:280px; font-size:12.5px; color:#475569; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;" title="${escapeHtml(item.message || '')}">
            ${escapeHtml(item.message || '-')}
          </td>
          <td style="font-size:12px; color:var(--text-muted);">${dt}</td>
          <td>${isReadBadge}</td>
        </tr>
      `;
    }).join('');
  } catch (err) {
    console.error("loadNotificationHistory error:", err);
  }
}

async function handleSendBroadcast(e) {
  e.preventDefault();
  const targetRole = document.getElementById('broadcastTargetRole').value;
  const title = document.getElementById('broadcastTitle').value.trim();
  const subtitle = document.getElementById('broadcastSubtitle').value.trim();
  const message = document.getElementById('broadcastMessage').value.trim();
  const actionUrl = document.getElementById('broadcastActionUrl').value.trim();
  const submitBtn = document.getElementById('btnSendBroadcastSubmit');

  if (!title || !message) {
    showToast("Sarlavha va xabar matnini kiritish shart", "error");
    return;
  }

  if (!confirm(`Barcha tanlangan (${targetRole}) foydalanuvchilarga In-App va Firebase Push xabar yuborilsinmi?`)) {
    return;
  }

  if (submitBtn) {
    submitBtn.disabled = true;
    submitBtn.innerHTML = '⏳ Yuborilmoqda...';
  }

  try {
    const res = await fetch(`${API_BASE}/broadcast-notification`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify({
        title,
        subtitle: subtitle || null,
        message,
        target_role: targetRole,
        action_url: actionUrl || null
      })
    });

    if (!res.ok) throw new Error("Bildirishnoma yuborilmadi");
    const data = await res.json();
    showToast(data.message || "Bildirishnomalar muvaffaqiyatli yuborildi! 🎉", "success");
    
    document.getElementById('broadcastTitle').value = '';
    document.getElementById('broadcastSubtitle').value = '';
    document.getElementById('broadcastMessage').value = '';
    document.getElementById('broadcastActionUrl').value = '';
    
    const rBox = document.getElementById('aiBroadcastReasoningBox');
    if (rBox) rBox.style.display = 'none';

    loadNotificationHistory();
  } catch (err) {
    showToast(err.message, "error");
  } finally {
    if (submitBtn) {
      submitBtn.disabled = false;
      submitBtn.innerHTML = '🚀 Bildirishnoma & Push Yuborish';
    }
  }
}


// --- 6. SYSTEM HEALTH & BACKUP / RESTORE ---
async function loadSystemHealth() {
  try {
    const res = await fetch(`${API_BASE}/system/health`, { headers: getAuthHeaders() });
    if (!res.ok) return;
    const data = await res.json();

    const container = document.getElementById('systemHealthCards');
    if (container) {
      container.innerHTML = `
        <div class="health-card">
          <div class="health-icon">💾</div>
          <div class="health-info">
            <span class="health-val">${data.database_size_mb} MB</span>
            <span class="health-lbl">Baza Hajmi (SQLite)</span>
          </div>
        </div>

        <div class="health-card">
          <div class="health-icon">👥</div>
          <div class="health-info">
            <span class="health-val">${data.records_count?.users || 0} ta</span>
            <span class="health-lbl">Jami Foydalanuvchilar</span>
          </div>
        </div>

        <div class="health-card">
          <div class="health-icon">🚀</div>
          <div class="health-info">
            <span class="health-val">${data.records_count?.projects || 0} ta</span>
            <span class="health-lbl">Startap Loyihalari</span>
          </div>
        </div>

        <div class="health-card">
          <div class="health-icon">⚡</div>
          <div class="health-info">
            <span class="health-val" style="color:var(--success);">Ishchi (100%)</span>
            <span class="health-lbl">API Server Holati</span>
          </div>
        </div>
      `;
    }

    // Load audit logs into system logs table
    const logRes = await fetch(`${API_BASE}/audit-logs?limit=25`, { headers: getAuthHeaders() });
    if (logRes.ok) {
      const logs = await logRes.json();
      const tbody = document.getElementById('systemLogsTableBody');
      if (tbody) {
        tbody.innerHTML = logs.map(l => `
          <tr>
            <td style="font-size:12px; font-family:monospace;">${l.created_at ? new Date(l.created_at).toLocaleString() : '—'}</td>
            <td><span class="status-badge available" style="font-size:11px;">${escapeHtml(l.action)}</span></td>
            <td style="font-size:12.5px; font-weight:600;">${escapeHtml(l.user_email || 'System')}</td>
            <td style="font-size:12px;">${escapeHtml(l.entity_name || '—')}</td>
            <td style="font-size:12px; font-family:monospace;">${escapeHtml(l.ip_address || '—')}</td>
            <td style="font-size:12px; color:var(--text-muted); max-width:240px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${escapeHtml(l.details || '—')}</td>
          </tr>
        `).join('');
      }
    }

  } catch (err) {
    console.warn("System health error:", err);
  }
}

function downloadDatabaseBackup() {
  showToast("Zaxira nusxasi tayyorlanmoqda...", "info");
  window.location.href = `${API_BASE}/system/backup`;
}

async function handleRestoreBackup(input) {
  const file = input.files[0];
  if (!file) return;

  const lbl = document.getElementById('restoreFileSelectedName');
  if (lbl) lbl.textContent = file.name;

  if (!confirm(`Haqiqatan ham "${file.name}" faylidan ma'lumotlarni tiklamoqchimisiz?`)) {
    input.value = '';
    return;
  }

  const formData = new FormData();
  formData.append('file', file);

  try {
    showToast("Zaxiradan tiklanmoqda...", "info");
    const res = await fetch(`${API_BASE}/system/restore`, {
      method: 'POST',
      body: formData
    });
    if (!res.ok) throw new Error("Tiklashda server xatoligi yuz berdi");
    const data = await res.json();
    showToast("Ma'lumotlar muvaffaqiyatli tiklandi!", "success");
    loadAllData();
  } catch (err) {
    showToast(err.message, "error");
  } finally {
    input.value = '';
  }
}

// User Search & Filters Debounce
document.addEventListener('DOMContentLoaded', () => {
  const uSearch = document.getElementById('userSearchInput');
  if (uSearch) {
    let uTimer;
    uSearch.addEventListener('input', () => {
      clearTimeout(uTimer);
      uTimer = setTimeout(() => loadUsers(1), 300);
    });
  }
  const uRole = document.getElementById('userRoleFilter');
  if (uRole) uRole.addEventListener('change', () => loadUsers(1));
  const uStatus = document.getElementById('userStatusFilter');
  if (uStatus) uStatus.addEventListener('change', () => loadUsers(1));
});

// IMPERSONATION (FOYDALANUVCHI NOMIDAN KIRISH)
let lastImpersonatedToken = '';

async function impersonateUserDirect(userId, userName) {
  try {
    const res = await fetch(`${API_BASE}/users/${userId}/impersonate`, {
      method: 'POST',
      headers: getAuthHeaders()
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || "Foydalanuvchi nomidan kirib bo'lmadi");
    }
    const data = await res.json();
    lastImpersonatedToken = data.access_token;

    document.getElementById('impersonateUserName').textContent = `${data.user.full_name} (${data.user.role})`;
    document.getElementById('impersonateUserInfo').textContent = `Email: ${data.user.email || '—'} | Tel: ${data.user.phone || '—'} | ID: ${data.user.id}`;
    document.getElementById('impersonateTokenVal').value = data.access_token;

    openModal('impersonateModal');
    showToast(`'${userName}' hisobiga muvaffaqiyatli ulandi!`, "success");
  } catch (err) {
    showToast(err.message, "error");
  }
}

function copyImpersonateToken() {
  const tokenInput = document.getElementById('impersonateTokenVal');
  tokenInput.select();
  navigator.clipboard.writeText(tokenInput.value);
  showToast("JWT token xotiraga nusxalandi!", "success");
}

function openPlatformWithToken() {
  if (!lastImpersonatedToken) return;
  // Set token to localStorage for mobile web testing
  localStorage.setItem('devstart_token', lastImpersonatedToken);
  window.open('http://127.0.0.1:8080/#/main', '_blank');
}

// MODERATION ACTIONS
async function handleModerationActionDirect(reportId, action) {
  try {
    const res = await fetch(`${API_BASE}/moderation-reports/${reportId}/action?action=${action}`, {
      method: 'POST',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error("Amal bajarilmadi");
    const data = await res.json();
    showToast(data.message, "success");
    loadModerationReports();
    loadStats();
  } catch (err) {
    showToast(err.message, "error");
  }
}

// AUDIT LOGS CLEAR
async function clearAuditLogsDirect() {
  if (!confirm("Barcha xavfsizlik audit jurnallarini tozalamoqchimisiz?")) return;
  try {
    const res = await fetch(`${API_BASE}/audit-logs/clear`, {
      method: 'DELETE',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error("Audit loglarini tozalab bo'lmadi");
    showToast("Audit jurnali muvaffaqiyatli tozalandi!", "success");
    loadAuditLogs();
  } catch (err) {
    showToast(err.message, "error");
  }
}

// SYSTEM SEED DEMO & CACHE
async function seedDemoDataDirect() {
  if (!confirm("Barcha boshlang'ich startaplar, mutaxassislar va FAQ ma'lumotlarini qayta tiklamoqchimisiz?")) return;
  try {
    const res = await fetch(`${API_BASE}/system/seed-demo`, {
      method: 'POST',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error("Ma'lumotlarni qayta tiklashda xatolik");
    showToast("Boshlang'ich demo ma'lumotlar tiklandi!", "success");
    loadAllData();
  } catch (err) {
    showToast(err.message, "error");
  }
}

async function clearSystemCacheDirect() {
  try {
    const res = await fetch(`${API_BASE}/system/clear-cache`, {
      method: 'POST',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error("Keshni tozalab bo'lmadi");
    showToast("Tizim keshi tozalandi!", "success");
    loadStats();
    loadChartsData();
  } catch (err) {
    showToast(err.message, "error");
  }
}

// ==============================================================================
// I18N & MULTI-LANGUAGE TRANSLATION CONTROLLERS
// ==============================================================================

function renderBadge(elId, meta) {
  const el = document.getElementById(elId);
  if (!el) return;
  if (!meta) {
    el.innerHTML = '';
    return;
  }
  if (meta.is_verified) {
    el.innerHTML = `<span class="badge-verified" style="background:#d1fae5; color:#065f46; padding:2px 7px; border-radius:4px; font-size:11px; font-weight:600; display:inline-flex; align-items:center; gap:3px;">✓ Tasdiqlangan</span>`;
  } else if (meta.is_auto) {
    el.innerHTML = `<span class="badge-auto" style="background:#fef3c7; color:#b45309; padding:2px 7px; border-radius:4px; font-size:11px; font-weight:600; display:inline-flex; align-items:center; gap:3px;">🤖 Avto</span>`;
  } else {
    el.innerHTML = '';
  }
}

// --- FAQ Modal Multi-Language Tabs ---
let currentFaqLang = 'uz';
let faqTranslationsCache = {
  question: { uz: '', uz_cyrl: '', ru: '', en: '' },
  answer: { uz: '', uz_cyrl: '', ru: '', en: '' }
};
let faqFieldMeta = { question: {}, answer: {} };

async function initFaqModalTranslations(faqId, currentQ, currentA) {
  currentFaqLang = 'uz';
  updateFaqModalTabsUI();
  faqTranslationsCache = {
    question: { uz: currentQ || '', uz_cyrl: '', ru: '', en: '' },
    answer: { uz: currentA || '', uz_cyrl: '', ru: '', en: '' }
  };
  faqFieldMeta = { question: {}, answer: {} };

  if (faqId) {
    try {
      const res = await fetch(`/api/v1/i18n/admin/translations/faq_item/${faqId}`);
      if (res.ok) {
        const data = await res.json();
        if (data.question) {
          ['uz', 'uz_cyrl', 'ru', 'en'].forEach(l => {
            if (data.question[l]) {
              faqTranslationsCache.question[l] = data.question[l].value || '';
              faqFieldMeta.question[l] = data.question[l];
            }
          });
        }
        if (data.answer) {
          ['uz', 'uz_cyrl', 'ru', 'en'].forEach(l => {
            if (data.answer[l]) {
              faqTranslationsCache.answer[l] = data.answer[l].value || '';
              faqFieldMeta.answer[l] = data.answer[l];
            }
          });
        }
      }
    } catch (e) {
      console.warn("FAQ translations load failed:", e);
    }
  }
  updateFaqFieldInputsAndBadges();
}

function updateFaqModalTabsUI() {
  document.querySelectorAll('#faqI18nTabBar .btn-tab-lang').forEach(btn => {
    btn.classList.toggle('active', btn.getAttribute('data-lang') === currentFaqLang);
  });
}

function switchFaqModalLang(newLang) {
  if (faqTranslationsCache.question) {
    faqTranslationsCache.question[currentFaqLang] = document.getElementById('faqQuestion').value;
    faqTranslationsCache.answer[currentFaqLang] = document.getElementById('faqAnswer').value;
  }
  currentFaqLang = newLang;
  updateFaqModalTabsUI();
  updateFaqFieldInputsAndBadges();
}

function updateFaqFieldInputsAndBadges() {
  const qVal = faqTranslationsCache.question[currentFaqLang] || '';
  const aVal = faqTranslationsCache.answer[currentFaqLang] || '';

  document.getElementById('faqQuestion').value = qVal;
  document.getElementById('faqAnswer').value = aVal;

  const qMeta = faqFieldMeta.question[currentFaqLang];
  const aMeta = faqFieldMeta.answer[currentFaqLang];

  renderBadge('faqQuestionBadge', qMeta);
  renderBadge('faqAnswerBadge', aMeta);

  const banner = document.getElementById('faqI18nStatusBanner');
  if (banner) {
    if (currentFaqLang === 'uz') {
      banner.innerHTML = `<span style="color:#2563eb; font-weight:600;">Asosiy manba tili (O'zbekcha). Boshqa tillarga shu tildan avtomatik tarjima qilinadi.</span>`;
    } else {
      const isAuto = qMeta && qMeta.is_auto;
      banner.innerHTML = isAuto 
        ? `<span class="badge-auto" style="background:#fef3c7; color:#b45309; padding:2px 7px; border-radius:4px;">🤖 Ushbu tildagi matn avtomatik tarjima qilingan. Tahrirlab saqlasangiz, tasdiqlangan deb belgilanadi.</span>`
        : `<span class="badge-verified" style="background:#d1fae5; color:#065f46; padding:2px 7px; border-radius:4px;">✓ Tasdiqlangan / Qo'lda kiritilgan tarjima</span>`;
    }
  }
}

async function retranslateCurrentFaq() {
  const uzQ = faqTranslationsCache.question.uz || document.getElementById('faqQuestion').value.trim();
  const uzA = faqTranslationsCache.answer.uz || document.getElementById('faqAnswer').value.trim();

  if (!uzQ || !uzA) {
    showToast("Asl manba (O'zbekcha) savol va javob matni kiritilmagan", "error");
    return;
  }

  const tgt = currentFaqLang === 'uz' ? 'ru' : currentFaqLang;
  showToast(`Tarjima qilinmoqda (${tgt.toUpperCase()})...`, "info");
  try {
    const [resQ, resA] = await Promise.all([
      fetch(`${API_HOST}/api/v1/i18n/translate-text`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: uzQ, source_lang: 'uz', target_lang: tgt })
      }).then(r => r.json()),
      fetch(`${API_HOST}/api/v1/i18n/translate-text`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: uzA, source_lang: 'uz', target_lang: tgt })
      }).then(r => r.json())
    ]);

    faqTranslationsCache.question[tgt] = resQ.translated_text || uzQ;
    faqTranslationsCache.answer[tgt] = resA.translated_text || uzA;
    faqFieldMeta.question[tgt] = { is_auto: true, is_verified: false };
    faqFieldMeta.answer[tgt] = { is_auto: true, is_verified: false };

    if (currentFaqLang === tgt) {
      document.getElementById('faqQuestion').value = faqTranslationsCache.question[tgt];
      document.getElementById('faqAnswer').value = faqTranslationsCache.answer[tgt];
      updateFaqFieldInputsAndBadges();
    }
    showToast(`${tgt.toUpperCase()} tiliga tarjima tayyor!`, "success");
  } catch (err) {
    showToast("Tarjima qilishda xatolik: " + err.message, "error");
  }
}

// --- Partner Modal Multi-Language Tabs ---
let currentPartnerLang = 'uz';
let partnerTranslationsCache = {
  name: { uz: '', uz_cyrl: '', ru: '', en: '' },
  description: { uz: '', uz_cyrl: '', ru: '', en: '' }
};
let partnerFieldMeta = { name: {}, description: {} };

async function initPartnerModalTranslations(partnerId, currentName, currentDesc) {
  currentPartnerLang = 'uz';
  updatePartnerModalTabsUI();
  partnerTranslationsCache = {
    name: { uz: currentName || '', uz_cyrl: '', ru: '', en: '' },
    description: { uz: currentDesc || '', uz_cyrl: '', ru: '', en: '' }
  };
  partnerFieldMeta = { name: {}, description: {} };

  if (partnerId) {
    try {
      const res = await fetch(`/api/v1/i18n/admin/translations/partner_company/${partnerId}`);
      if (res.ok) {
        const data = await res.json();
        if (data.name) {
          ['uz', 'uz_cyrl', 'ru', 'en'].forEach(l => {
            if (data.name[l]) {
              partnerTranslationsCache.name[l] = data.name[l].value || '';
              partnerFieldMeta.name[l] = data.name[l];
            }
          });
        }
        if (data.description) {
          ['uz', 'uz_cyrl', 'ru', 'en'].forEach(l => {
            if (data.description[l]) {
              partnerTranslationsCache.description[l] = data.description[l].value || '';
              partnerFieldMeta.description[l] = data.description[l];
            }
          });
        }
      }
    } catch (e) {
      console.warn("Partner translations load failed:", e);
    }
  }
  updatePartnerFieldInputsAndBadges();
}

function updatePartnerModalTabsUI() {
  document.querySelectorAll('#partnerI18nTabBar .btn-tab-lang').forEach(btn => {
    btn.classList.toggle('active', btn.getAttribute('data-lang') === currentPartnerLang);
  });
}

function switchPartnerModalLang(newLang) {
  if (partnerTranslationsCache.name) {
    partnerTranslationsCache.name[currentPartnerLang] = document.getElementById('partnerName').value;
    partnerTranslationsCache.description[currentPartnerLang] = document.getElementById('partnerDesc').value;
  }
  currentPartnerLang = newLang;
  updatePartnerModalTabsUI();
  updatePartnerFieldInputsAndBadges();
}

function updatePartnerFieldInputsAndBadges() {
  const nVal = partnerTranslationsCache.name[currentPartnerLang] || '';
  const dVal = partnerTranslationsCache.description[currentPartnerLang] || '';

  document.getElementById('partnerName').value = nVal;
  document.getElementById('partnerDesc').value = dVal;

  const nMeta = partnerFieldMeta.name[currentPartnerLang];
  const dMeta = partnerFieldMeta.description[currentPartnerLang];

  renderBadge('partnerNameBadge', nMeta);
  renderBadge('partnerDescBadge', dMeta);

  const banner = document.getElementById('partnerI18nStatusBanner');
  if (banner) {
    if (currentPartnerLang === 'uz') {
      banner.innerHTML = `<span style="color:#2563eb; font-weight:600;">Asosiy manba tili (O'zbekcha). Boshqa tillarga shu tildan avtomatik tarjima qilinadi.</span>`;
    } else {
      const isAuto = nMeta && nMeta.is_auto;
      banner.innerHTML = isAuto 
        ? `<span class="badge-auto" style="background:#fef3c7; color:#b45309; padding:2px 7px; border-radius:4px;">🤖 Ushbu tildagi matn avtomatik tarjima qilingan. Tahrirlab saqlasangiz, tasdiqlangan deb belgilanadi.</span>`
        : `<span class="badge-verified" style="background:#d1fae5; color:#065f46; padding:2px 7px; border-radius:4px;">✓ Tasdiqlangan / Qo'lda kiritilgan tarjima</span>`;
    }
  }
}

async function retranslateCurrentPartner() {
  const uzName = partnerTranslationsCache.name.uz || document.getElementById('partnerName').value.trim();
  const uzDesc = partnerTranslationsCache.description.uz || document.getElementById('partnerDesc').value.trim();

  if (!uzName) {
    showToast("Asl manba (O'zbekcha) kompaniya nomi kiritilmagan", "error");
    return;
  }

  const tgt = currentPartnerLang === 'uz' ? 'ru' : currentPartnerLang;
  showToast(`Tarjima qilinmoqda (${tgt.toUpperCase()})...`, "info");
  try {
    const promises = [
      fetch(`${API_HOST}/api/v1/i18n/translate-text`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: uzName, source_lang: 'uz', target_lang: tgt })
      }).then(r => r.json())
    ];

    if (uzDesc) {
      promises.push(
        fetch(`${API_HOST}/api/v1/i18n/translate-text`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ text: uzDesc, source_lang: 'uz', target_lang: tgt })
        }).then(r => r.json())
      );
    }

    const [resN, resD] = await Promise.all(promises);

    partnerTranslationsCache.name[tgt] = resN.translated_text || uzName;
    if (resD) partnerTranslationsCache.description[tgt] = resD.translated_text || uzDesc;
    partnerFieldMeta.name[tgt] = { is_auto: true, is_verified: false };
    if (resD) partnerFieldMeta.description[tgt] = { is_auto: true, is_verified: false };

    if (currentPartnerLang === tgt) {
      document.getElementById('partnerName').value = partnerTranslationsCache.name[tgt];
      if (resD) document.getElementById('partnerDesc').value = partnerTranslationsCache.description[tgt];
      updatePartnerFieldInputsAndBadges();
    }
    showToast(`${tgt.toUpperCase()} tiliga tarjima tayyor!`, "success");
  } catch (err) {
    showToast("Tarjima qilishda xatolik: " + err.message, "error");
  }
}

// --- Translations Explorer Tab ---
async function loadI18nEntityTable(entityType = 'faq_item') {
  const tbody = document.getElementById('i18nTranslationsTableBody');
  if (!tbody) return;
  tbody.innerHTML = '<tr><td colspan="7" style="text-align:center; padding:24px; color:var(--text-muted);">Yuklanmoqda...</td></tr>';

  try {
    let items = [];
    if (entityType === 'faq_item') {
      const res = await fetch(`${API_BASE}/faqs`);
      const faqs = await res.json();
      items = faqs.map(f => ({
        id: f.id,
        field: 'question',
        uz: f.translations?.question?.uz?.value || f.question,
        uz_cyrl: f.translations?.question?.uz_cyrl?.value || '',
        ru: f.translations?.question?.ru?.value || '',
        en: f.translations?.question?.en?.value || '',
        is_auto_ru: f.translations?.question?.ru?.is_auto,
        is_verified_ru: f.translations?.question?.ru?.is_verified,
        onEdit: `openEditFaqModal(${f.id})`
      }));
    } else if (entityType === 'partner_company') {
      const res = await fetch(`${API_BASE}/partners`);
      const partners = await res.json();
      items = partners.map(p => ({
        id: p.id,
        field: 'name',
        uz: p.translations?.name?.uz?.value || p.name,
        uz_cyrl: p.translations?.name?.uz_cyrl?.value || '',
        ru: p.translations?.name?.ru?.value || '',
        en: p.translations?.name?.en?.value || '',
        is_auto_ru: p.translations?.name?.ru?.is_auto,
        is_verified_ru: p.translations?.name?.ru?.is_verified,
        onEdit: `openEditPartnerModal(${p.id})`
      }));
    } else {
      const res = await fetch(`${API_BASE}/projects`);
      const projects = await res.json();
      items = projects.map(p => ({
        id: p.id,
        field: 'title',
        uz: p.title,
        uz_cyrl: '',
        ru: '',
        en: '',
        onEdit: `openEditProjectModal(${p.id})`
      }));
    }

    if (items.length === 0) {
      tbody.innerHTML = '<tr><td colspan="7" style="text-align:center; padding:24px; color:var(--text-muted);">Ma\'lumot topilmadi</td></tr>';
      return;
    }

    tbody.innerHTML = items.map(it => `
      <tr>
        <td><strong>#${it.id}</strong></td>
        <td><code>${it.field}</code></td>
        <td>${escapeHtml(it.uz || '-')}</td>
        <td>${escapeHtml(it.uz_cyrl || '-')}</td>
        <td>
          ${escapeHtml(it.ru || '-')}
          ${it.is_auto_ru ? '<span class="badge-auto" style="background:#fef3c7; color:#b45309; padding:2px 6px; border-radius:4px; font-size:11px; margin-left:4px;">Avto</span>' : (it.is_verified_ru ? '<span class="badge-verified" style="background:#d1fae5; color:#065f46; padding:2px 6px; border-radius:4px; font-size:11px; margin-left:4px;">✓</span>' : '')}
        </td>
        <td>${escapeHtml(it.en || '-')}</td>
        <td>
          <button class="icon-btn" title="Tahrirlash va tarjimalarni ko'rish" onclick="${it.onEdit}">✏️</button>
        </td>
      </tr>
    `).join('');
  } catch (err) {
    tbody.innerHTML = `<tr><td colspan="7" style="color:red; text-align:center;">Xatolik: ${err.message}</td></tr>`;
  }
}

async function testLiveTranslation(targetLang) {
  const text = (document.getElementById('liveTranslateInput').value || '').trim();
  const resBox = document.getElementById('liveTranslateResult');
  if (!text) {
    showToast("Sinov uchun matn kiriting", "error");
    return;
  }
  resBox.textContent = "Tarjima qilinmoqda...";
  try {
    const res = await fetch(`${API_HOST}/api/v1/i18n/translate-text`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, source_lang: 'uz', target_lang: targetLang })
    });
    const data = await res.json();
    resBox.innerHTML = `<strong>[${targetLang.toUpperCase()}]:</strong> ${escapeHtml(data.translated_text || '')}`;
  } catch (err) {
    resBox.textContent = "Xatolik: " + err.message;
  }
}

async function runBatchTranslation() {
  if (!confirm("Barcha FAQ, hamkorlar va loyihalarni 4 ta tilga ommaviy sinxronlashni boshlaysizmi?")) return;
  showToast("Ommaviy tarjima jarayoni fon rejimida boshlandi!", "info");
  try {
    await fetch(`${API_HOST}/api/v1/i18n/admin/translations/retranslate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ entity_type: 'faq_item', entity_id: '1', source_lang: 'uz' })
    });
    setTimeout(() => {
      showToast("Tarjimalar yangilandi!", "success");
      loadI18nEntityTable();
      loadFaqs();
      loadPartners();
    }, 2000);
  } catch (err) {
    showToast("Xatolik: " + err.message, "error");
  }
}

// ==============================================================================
// TELEGRAM SUPPORT BOT INTEGRATION (@devstartbridgesupportbot)
// ==============================================================================
const SUPPORT_API = (window.location.protocol.startsWith('http') ? '' : 'http://127.0.0.1:8000') + '/api/v1/support';

let activeSupportChatId = null;
let activeSupportChatData = null;
let supportStatusFilter = '';
let supportSearchQuery = '';
let supportPollingTimer = null;
let supportSearchDebounce = null;

async function loadSupportStats() {
  try {
    const res = await fetch(`${SUPPORT_API}/stats`, { headers: getAuthHeaders() });
    if (!res.ok) return;
    const data = await res.json();
    const unreadCount = data.unread_messages || 0;
    const badge = document.getElementById('navCountSupport');
    if (badge) {
      badge.textContent = unreadCount;
      if (unreadCount > 0) {
        badge.style.display = 'inline-block';
        badge.style.background = '#ef4444';
        badge.style.color = '#fff';
      } else {
        badge.style.background = '#e2e8f0';
        badge.style.color = '#64748b';
      }
    }
    const statUnreadEl = document.getElementById('supportStatUnread');
    if (statUnreadEl) {
      statUnreadEl.textContent = `${unreadCount} ta`;
      statUnreadEl.style.color = unreadCount > 0 ? '#ef4444' : '#10b981';
    }
  } catch (e) {
    console.warn('loadSupportStats error:', e);
  }
}

async function loadSupportConversations(showLoader = false) {
  const listEl = document.getElementById('supportChatsList');
  if (!listEl) return;

  if (showLoader && listEl.children.length === 0) {
    listEl.innerHTML = '<div style="padding:30px 20px; text-align:center; color:#94a3b8; font-size:13px;">Xabarlar yuklanmoqda...</div>';
  }

  try {
    const params = new URLSearchParams();
    if (supportStatusFilter) params.append('status', supportStatusFilter);
    if (supportSearchQuery) params.append('search', supportSearchQuery);

    const res = await fetch(`${SUPPORT_API}/conversations?${params.toString()}`, { headers: getAuthHeaders() });
    if (!res.ok) throw new Error('Murojaatlar ro\'yxatini yuklab bo\'lmadi');
    const conversations = await res.json();

    loadSupportStats();

    if (!conversations || conversations.length === 0) {
      listEl.innerHTML = `
        <div style="padding:40px 20px; text-align:center; color:#94a3b8; font-size:13px;">
          <div style="font-size:32px; margin-bottom:8px;">📬</div>
          <div style="font-weight:600; color:var(--dark-navy);">Hozircha murojaatlar yo'q</div>
          <div style="font-size:11.5px; margin-top:4px; color:#64748b;">
            Telegram bot orqali yozilgan xabarlar (<a href="https://t.me/devstartbridgesupportbot" target="_blank" style="color:#0284c7; text-decoration:none;">@devstartbridgesupportbot</a>) avtomatik shu yerda ko'rinadi.
          </div>
        </div>
      `;
      return;
    }

    let html = '';
    conversations.forEach(c => {
      const isActive = activeSupportChatId === c.chat_id;
      const initial = (c.first_name || c.username || 'U').charAt(0).toUpperCase();
      const fullName = [c.first_name, c.last_name].filter(Boolean).join(' ') || (c.username ? `@${c.username}` : `Foydalanuvchi #${c.chat_id}`);
      const usernameText = c.username ? `@${c.username}` : `ID: ${c.chat_id}`;
      const timeStr = formatSupportTime(c.last_message_time);
      const statusBadge = getSupportStatusBadge(c.status);

      html += `
        <div class="support-chat-item ${isActive ? 'active' : ''}" onclick="selectSupportChat('${c.chat_id}')">
          <div class="support-avatar">${escapeHtml(initial)}</div>
          <div class="support-chat-item-content">
            <div class="support-chat-item-row">
              <span class="support-chat-item-name">${escapeHtml(fullName)}</span>
              <span class="support-chat-item-time">${escapeHtml(timeStr)}</span>
            </div>
            <div style="font-size:11.5px; color:#64748b; margin-bottom:2px;">${escapeHtml(usernameText)}</div>
            <div class="support-chat-item-row">
              <span class="support-chat-item-preview">${escapeHtml(c.last_message || 'Xabar matni yo\'q')}</span>
              <div style="display:flex; align-items:center; gap:6px;">
                ${c.unread_count > 0 ? `<span class="support-unread-badge">${c.unread_count}</span>` : ''}
                ${statusBadge}
              </div>
            </div>
          </div>
        </div>
      `;
    });
    listEl.innerHTML = html;
  } catch (err) {
    console.error('loadSupportConversations error:', err);
    if (showLoader) {
      listEl.innerHTML = `<div style="padding:20px; text-align:center; color:#ef4444; font-size:13px;">Xatolik yuz berdi: ${escapeHtml(err.message)}</div>`;
    }
  }
}

async function selectSupportChat(chatId) {
  activeSupportChatId = chatId;

  document.querySelectorAll('.support-chat-item').forEach(el => {
    el.classList.remove('active');
  });

  const emptyState = document.getElementById('supportEmptyState');
  const chatWrapper = document.getElementById('supportActiveChatWrapper');
  if (emptyState) emptyState.style.display = 'none';
  if (chatWrapper) chatWrapper.style.display = 'flex';

  await refreshActiveChatMessages();
  loadSupportConversations(false);
}

async function refreshActiveChatMessages() {
  if (!activeSupportChatId) return;
  try {
    const res = await fetch(`${SUPPORT_API}/conversations/${activeSupportChatId}`, { headers: getAuthHeaders() });
    if (!res.ok) throw new Error('Xabarlar yuklanmadi');
    const data = await res.json();
    const messages = Array.isArray(data) ? data : (data.messages || []);
    activeSupportChatData = messages;

    const userMsg = messages.find(m => m.first_name || m.username) || (messages.length ? messages[0] : {});
    const fullName = [userMsg.first_name, userMsg.last_name].filter(Boolean).join(' ') || (userMsg.username ? `@${userMsg.username}` : `Foydalanuvchi #${activeSupportChatId}`);
    const initial = (userMsg.first_name || userMsg.username || 'U').charAt(0).toUpperCase();
    const latestMsg = messages.length ? messages[messages.length - 1] : {};

    const nameEl = document.getElementById('activeChatName');
    const avatarEl = document.getElementById('activeChatAvatar');
    const metaEl = document.getElementById('activeChatMeta');
    const statusSelect = document.getElementById('activeChatStatusSelect');

    if (nameEl) nameEl.textContent = fullName;
    if (avatarEl) avatarEl.textContent = initial;
    if (metaEl) metaEl.textContent = `${userMsg.username ? '@' + userMsg.username + ' • ' : ''}Telegram ID: ${activeSupportChatId}`;
    if (statusSelect && latestMsg.status) statusSelect.value = latestMsg.status;

    renderSupportMessages(messages);
  } catch (err) {
    console.error('refreshActiveChatMessages error:', err);
  }
}

function renderSupportMessages(messages) {
  const container = document.getElementById('supportMessagesContainer');
  if (!container) return;

  if (messages.length === 0) {
    container.innerHTML = '<div style="padding:30px; text-align:center; color:#94a3b8; font-size:13px;">Hozircha xabarlar yo\'q</div>';
    return;
  }

  const isScrolledToBottom = (container.scrollHeight - container.clientHeight) <= (container.scrollTop + 60);

  let html = '';
  messages.forEach(m => {
    const isAdmin = m.sender_type === 'admin';
    const bubbleClass = isAdmin ? 'admin' : 'user';
    const time = formatSupportTime(m.created_at);

    html += `
      <div class="support-bubble ${bubbleClass}">
        <div class="support-bubble-text">${escapeHtml(m.text || '')}</div>
        <div class="support-bubble-time">
          ${isAdmin ? '<span>Admin</span> • ' : ''}${escapeHtml(time)}
          ${isAdmin ? '<span style="font-size:11px; margin-left:3px;">✓</span>' : ''}
        </div>
      </div>
    `;
  });

  container.innerHTML = html;
  if (isScrolledToBottom || container.children.length <= messages.length) {
    container.scrollTop = container.scrollHeight;
  }
}

async function sendActiveSupportReply() {
  if (!activeSupportChatId) {
    showToast('Muloqot tanlanmagan', 'error');
    return;
  }
  const textInput = document.getElementById('supportReplyText');
  const sendBtn = document.getElementById('btnSendSupportReply');
  const text = (textInput?.value || '').trim();
  if (!text) {
    if (textInput) textInput.focus();
    return;
  }

  if (sendBtn) {
    sendBtn.disabled = true;
    sendBtn.style.opacity = '0.6';
  }

  try {
    const res = await fetch(`${SUPPORT_API}/conversations/${activeSupportChatId}/reply`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify({ text })
    });
    if (!res.ok) {
      const errData = await res.json().catch(() => ({}));
      throw new Error(errData.detail || 'Xabarni yuborib bo\'lmadi');
    }
    const result = await res.json();
    textInput.value = '';

    const sentMessage = result.message || (result.id ? result : null);
    if (sentMessage) {
      appendSupportMessage(sentMessage);
    } else {
      await refreshActiveChatMessages();
    }
    loadSupportConversations(false);
    showToast('Javob Telegram bot orqali yuborildi', 'success');
  } catch (err) {
    console.error('sendActiveSupportReply error:', err);
    showToast('Xatolik: ' + err.message, 'error');
  } finally {
    if (sendBtn) {
      sendBtn.disabled = false;
      sendBtn.style.opacity = '1';
    }
    if (textInput) textInput.focus();
  }
}

function appendSupportMessage(msg) {
  const container = document.getElementById('supportMessagesContainer');
  if (!container) return;
  const isAdmin = msg.sender_type === 'admin';
  const bubble = document.createElement('div');
  bubble.className = `support-bubble ${isAdmin ? 'admin' : 'user'}`;
  bubble.innerHTML = `
    <div class="support-bubble-text">${escapeHtml(msg.text || '')}</div>
    <div class="support-bubble-time">
      ${isAdmin ? '<span>Admin</span> • ' : ''}${escapeHtml(formatSupportTime(msg.created_at))}
      ${isAdmin ? '<span style="font-size:11px; margin-left:3px;">✓</span>' : ''}
    </div>
  `;
  container.appendChild(bubble);
  container.scrollTop = container.scrollHeight;
}

function onSupportReplyKeydown(event) {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault();
    sendActiveSupportReply();
  }
}

function insertMentorGreetingTemplate() {
  const textarea = document.getElementById('supportReplyText');
  if (!textarea) return;
  const mentorName = currentAdminUser?.full_name || 'DevStartBridge Mentori';
  let chatUser = 'foydalanuvchi';
  const headerElem = document.getElementById('supportActiveChatName');
  if (headerElem && headerElem.textContent) {
    const raw = headerElem.textContent.trim();
    if (raw && !raw.startsWith('+') && !raw.startsWith('Chat #')) {
      chatUser = raw;
    }
  }
  const template = `${mentorName}\n\nAssalomu alaykum "${chatUser}".\nDevstartBridgega xush kelibsiz.\n\n`;
  textarea.value = template;
  textarea.focus();
  textarea.setSelectionRange(textarea.value.length, textarea.value.length);
}

function insertQuickReply(text) {
  const textarea = document.getElementById('supportReplyText');
  if (textarea) {
    textarea.value = text;
    textarea.focus();
  }
}

async function changeActiveChatStatus(newStatus) {
  if (!activeSupportChatId) return;
  try {
    const res = await fetch(`${SUPPORT_API}/conversations/${activeSupportChatId}/status`, {
      method: 'PUT',
      headers: getAuthHeaders(),
      body: JSON.stringify({ status: newStatus })
    });
    if (!res.ok) throw new Error('Statusni o\'zgartirib bo\'lmadi');
    showToast('Status yangilandi', 'success');
    loadSupportConversations(false);
  } catch (e) {
    showToast('Xatolik: ' + e.message, 'error');
  }
}

function setSupportStatusFilter(status, el) {
  supportStatusFilter = status;
  document.querySelectorAll('.support-filter-tab').forEach(t => t.classList.remove('active'));
  if (el) el.classList.add('active');
  loadSupportConversations(true);
}

function onSupportSearchInput() {
  clearTimeout(supportSearchDebounce);
  supportSearchDebounce = setTimeout(() => {
    const input = document.getElementById('supportSearchInput');
    supportSearchQuery = (input?.value || '').trim();
    loadSupportConversations(false);
  }, 350);
}

function startSupportPolling() {
  stopSupportPolling();
  supportPollingTimer = setInterval(() => {
    if (currentTab === 'support') {
      loadSupportConversations(false);
      if (activeSupportChatId) {
        refreshActiveChatMessages();
      }
    } else {
      stopSupportPolling();
    }
  }, 4000);
}

function stopSupportPolling() {
  if (supportPollingTimer) {
    clearInterval(supportPollingTimer);
    supportPollingTimer = null;
  }
}

function formatSupportTime(isoString) {
  if (!isoString) return '';
  try {
    const date = new Date(isoString);
    if (isNaN(date.getTime())) return '';
    const now = new Date();
    const isToday = date.toDateString() === now.toDateString();
    const hours = String(date.getHours()).padStart(2, '0');
    const minutes = String(date.getMinutes()).padStart(2, '0');
    if (isToday) return `${hours}:${minutes}`;
    const day = String(date.getDate()).padStart(2, '0');
    const month = String(date.getMonth() + 1).padStart(2, '0');
    return `${day}.${month} ${hours}:${minutes}`;
  } catch (e) {
    return '';
  }
}

function getSupportStatusBadge(status) {
  if (status === 'new') {
    return '<span style="font-size:10px; padding:2px 6px; border-radius:100px; background:#fef3c7; color:#b45309; font-weight:700;">Yangi</span>';
  } else if (status === 'in_progress') {
    return '<span style="font-size:10px; padding:2px 6px; border-radius:100px; background:#e0f2fe; color:#0369a1; font-weight:700;">Jarayonda</span>';
  } else if (status === 'resolved') {
    return '<span style="font-size:10px; padding:2px 6px; border-radius:100px; background:#dcfce7; color:#15803d; font-weight:700;">Hal qilindi</span>';
  }
  return '';
}

// ==============================================================================
// PAYMENTS & PRO SUBSCRIPTIONS (@devstartbridgepaymentbot)
// ==============================================================================
function getPaymentApiBase() {
  const loc = window.location;
  if (loc.hostname.endsWith('devstartbridge.uz')) {
    return `${loc.protocol}//api.devstartbridge.uz/api/v1/payment`;
  }
  if (loc.hostname.endsWith('localhost')) {
    return `${loc.protocol}//api.localhost:${loc.port || '8000'}/api/v1/payment`;
  }
  return (window.location.protocol.startsWith('http') ? '' : 'https://api.devstartbridge.uz') + '/api/v1/payment';
}
const PAYMENT_API = getPaymentApiBase();

let paymentOrdersData = [];
let paymentStatusFilter = 'ALL';
let paymentSearchQuery = '';
let paymentSearchDebounce = null;

async function loadPaymentsTab() {
  await Promise.allSettled([
    loadPaymentStats(),
    loadPaymentSettings(),
    loadPaymentOrders()
  ]);
}

async function loadPaymentStats() {
  try {
    const res = await fetch(`${PAYMENT_API}/admin/stats`, { headers: getAuthHeaders() });
    if (!res.ok) return;
    const stats = await res.json();

    const revEl = document.getElementById('payStatRevenue');
    if (revEl) revEl.textContent = (stats.total_revenue || 0).toLocaleString() + " so'm";

    const urEl = document.getElementById('payStatUnderReview');
    if (urEl) urEl.textContent = stats.under_review_count || 0;

    const apEl = document.getElementById('payStatApproved');
    if (apEl) apEl.textContent = stats.approved_count || 0;

    const rjEl = document.getElementById('payStatRejected');
    if (rjEl) rjEl.textContent = stats.rejected_count || 0;

    // Sidebar badge
    const badge = document.getElementById('navCountPayments');
    if (badge) {
      const pendingCount = stats.under_review_count || 0;
      badge.textContent = pendingCount;
      if (pendingCount > 0) {
        badge.style.display = 'inline-block';
        badge.style.background = '#f59e0b';
      } else {
        badge.style.display = 'none';
      }
    }
  } catch (err) {
    console.error('loadPaymentStats error:', err);
  }
}

async function loadPaymentSettings() {
  try {
    const res = await fetch(`${PAYMENT_API}/admin/settings`, { headers: getAuthHeaders() });
    if (!res.ok) return;
    const set = await res.json();

    const cardNum = document.getElementById('paySetCardNumber');
    if (cardNum) cardNum.value = set.card_number || '';

    const cardHolder = document.getElementById('paySetCardHolder');
    if (cardHolder) cardHolder.value = set.card_holder || '';

    const bankName = document.getElementById('paySetBankName');
    if (bankName) bankName.value = set.bank_name || '';

    const price = document.getElementById('paySetMonthlyPrice');
    if (price) price.value = set.monthly_price || 50000;

    const discActive = document.getElementById('paySetDiscountActive');
    if (discActive) discActive.checked = !!set.discount_active;

    const discPercent = document.getElementById('paySetDiscountPercent');
    if (discPercent) discPercent.value = set.discount_percent || 0;

    const discPrice = document.getElementById('paySetDiscountPrice');
    if (discPrice) discPrice.value = set.discount_price || set.monthly_price || 50000;

    const promo = document.getElementById('paySetPromoText');
    if (promo) promo.value = set.promo_text || '';

    toggleDiscountInputs();
  } catch (err) {
    console.error('loadPaymentSettings error:', err);
  }
}

function toggleDiscountInputs() {
  const active = document.getElementById('paySetDiscountActive')?.checked;
  const percentEl = document.getElementById('paySetDiscountPercent');
  const priceEl = document.getElementById('paySetDiscountPrice');
  if (percentEl) percentEl.disabled = !active;
  if (priceEl) priceEl.disabled = !active;
}

function calculateDiscountPrice() {
  const monthlyPrice = parseInt(document.getElementById('paySetMonthlyPrice')?.value) || 0;
  const percent = parseInt(document.getElementById('paySetDiscountPercent')?.value) || 0;
  const priceEl = document.getElementById('paySetDiscountPrice');
  if (priceEl && monthlyPrice > 0) {
    const discounted = Math.max(0, Math.round(monthlyPrice * (1 - percent / 100)));
    priceEl.value = discounted;
  }
}

async function savePaymentSettings() {
  const cardNumber = document.getElementById('paySetCardNumber')?.value.trim();
  const cardHolder = document.getElementById('paySetCardHolder')?.value.trim();
  const bankName = document.getElementById('paySetBankName')?.value.trim();
  const monthlyPrice = parseInt(document.getElementById('paySetMonthlyPrice')?.value) || 50000;
  const discountActive = document.getElementById('paySetDiscountActive')?.checked || false;
  const discountPercent = parseInt(document.getElementById('paySetDiscountPercent')?.value) || 0;
  const discountPrice = parseInt(document.getElementById('paySetDiscountPrice')?.value) || monthlyPrice;
  const promoText = document.getElementById('paySetPromoText')?.value.trim();

  if (!cardNumber) {
    showToast("Iltimos, karta raqamini kiriting", "warning");
    return;
  }

  const payload = {
    card_number: cardNumber,
    card_holder: cardHolder || "DEVSTARTBRIDGE PLATFORM",
    bank_name: bankName || "Kapitalbank ATB",
    monthly_price: monthlyPrice,
    discount_active: discountActive,
    discount_percent: discountPercent,
    discount_price: discountPrice,
    promo_text: promoText
  };

  try {
    const res = await fetch(`${PAYMENT_API}/admin/settings`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        ...getAuthHeaders()
      },
      body: JSON.stringify(payload)
    });
    if (!res.ok) throw new Error("Sozlamalarni saqlashda xatolik yuz berdi");
    showToast("To'lov sozlamalari muvaffaqiyatli saqlandi! 🎉", "success");
  } catch (err) {
    showToast(err.message, "error");
  }
}

function filterPaymentOrders(filter, btnEl) {
  paymentStatusFilter = filter;
  const buttons = document.querySelectorAll('#payFilterButtons .btn-secondary');
  buttons.forEach(b => b.classList.remove('active'));
  if (btnEl) btnEl.classList.add('active');
  loadPaymentOrders();
}

function onPaymentSearchInput() {
  clearTimeout(paymentSearchDebounce);
  paymentSearchDebounce = setTimeout(() => {
    paymentSearchQuery = document.getElementById('paySearchInput')?.value.trim() || '';
    loadPaymentOrders();
  }, 350);
}

async function loadPaymentOrders() {
  const tbody = document.getElementById('paymentOrdersTableBody');
  if (!tbody) return;

  try {
    const params = new URLSearchParams();
    if (paymentStatusFilter && paymentStatusFilter !== 'ALL') {
      params.append('status_filter', paymentStatusFilter);
    }
    if (paymentSearchQuery) {
      params.append('search', paymentSearchQuery);
    }

    const res = await fetch(`${PAYMENT_API}/admin/orders?${params.toString()}`, { headers: getAuthHeaders() });
    if (!res.ok) throw new Error("Arizalarni yuklab bo'lmadi");
    const orders = await res.json();
    paymentOrdersData = orders;

    if (!orders || orders.length === 0) {
      tbody.innerHTML = `
        <tr>
          <td colspan="9" style="text-align:center; padding: 36px 20px; color: #94a3b8;">
            <div style="font-size:28px; margin-bottom:8px;">💳</div>
            <div>To'lov arizalari topilmadi</div>
          </td>
        </tr>
      `;
      return;
    }

    tbody.innerHTML = orders.map(o => {
      const dateStr = o.created_at ? formatSupportTime(o.created_at) : '—';
      const tgDisplay = o.telegram_username ? `@${o.telegram_username}` : (o.telegram_chat_id ? `ID: ${o.telegram_chat_id}` : '—');

      // Status badge
      let statusBadge = '';
      if (o.status === 'UNDER_REVIEW') {
        statusBadge = '<span style="font-size:11px; padding:3px 8px; border-radius:100px; background:#fef3c7; color:#b45309; font-weight:700;">⏳ Tekshiruvda</span>';
      } else if (o.status === 'APPROVED') {
        statusBadge = '<span style="font-size:11px; padding:3px 8px; border-radius:100px; background:#dcfce7; color:#15803d; font-weight:700;">✅ Tasdiqlangan</span>';
      } else if (o.status === 'REJECTED') {
        statusBadge = '<span style="font-size:11px; padding:3px 8px; border-radius:100px; background:#fee2e2; color:#b91c1c; font-weight:700;">❌ Rad etilgan</span>';
      } else if (o.status === 'WAITING_RECEIPT') {
        statusBadge = '<span style="font-size:11px; padding:3px 8px; border-radius:100px; background:#e0f2fe; color:#0369a1; font-weight:700;">⏳ Kvitansiya kutilmoqda</span>';
      } else {
        statusBadge = '<span style="font-size:11px; padding:3px 8px; border-radius:100px; background:#f1f5f9; color:#475569; font-weight:700;">🆕 Kod berildi</span>';
      }

      // Receipt cell
      let receiptHtml = '—';
      if (o.receipt_file_url) {
        receiptHtml = `
          <button class="btn-secondary" style="padding:3px 8px; font-size:11.5px; border-radius:6px; background:#f8fafc;" onclick="viewReceiptModal('${o.receipt_file_url}', '${o.receipt_file_name || 'kvitansiya'}', '${o.payment_code}')">
            📄 Chekni Ko'rish
          </button>
        `;
      }

      // Actions cell
      let actionsHtml = '';
      if (o.status === 'APPROVED') {
        actionsHtml = `<span style="color:#10b981; font-weight:700; font-size:12px;">💎 Pro Faol</span>`;
      } else {
        actionsHtml = `
          <div style="display:flex; justify-content:flex-end; gap:6px;">
            <button class="btn-primary" style="padding:4px 10px; font-size:11.5px; border-radius:6px; background:#10b981; border:none; cursor:pointer;" onclick="approvePaymentOrder(${o.id})">
              Tasdiqlash
            </button>
            <button class="btn-secondary" style="padding:4px 10px; font-size:11.5px; border-radius:6px; color:#ef4444; border-color:#fca5a5; cursor:pointer;" onclick="openRejectModal(${o.id})">
              Rad etish
            </button>
          </div>
        `;
      }

      return `
        <tr>
          <td><strong style="font-family:monospace; color:#0284c7; font-size:13px;">${o.payment_code}</strong></td>
          <td>
            <div style="font-weight:700; color:var(--dark-navy);">${escapeHtml(o.user_name || 'Startapper')}</div>
            <div style="font-size:11.5px; color:var(--text-muted);">${escapeHtml(o.user_phone || o.user_email || '')}</div>
          </td>
          <td><span style="font-weight:600;">${escapeHtml(o.project_name || '—')}</span></td>
          <td>
            <div style="font-weight:800; color:#10b981;">${(o.amount || 0).toLocaleString()} so'm</div>
            ${o.discount_applied > 0 ? `<div style="font-size:10px; color:#f59e0b; text-decoration:line-through;">${(o.original_amount || 0).toLocaleString()} so'm</div>` : ''}
          </td>
          <td>${receiptHtml}</td>
          <td><span style="font-size:12px; color:#64748b;">${escapeHtml(tgDisplay)}</span></td>
          <td><span style="font-size:12px; color:var(--text-muted);">${dateStr}</span></td>
          <td>${statusBadge}</td>
          <td style="text-align:right;">${actionsHtml}</td>
        </tr>
      `;
    }).join('');
  } catch (err) {
    console.error('loadPaymentOrders error:', err);
    tbody.innerHTML = `
      <tr>
        <td colspan="9" style="text-align:center; padding: 24px; color: #ef4444;">
          Arizalarni yuklashda xatolik yuz berdi: ${err.message}
        </td>
      </tr>
    `;
  }
}

async function approvePaymentOrder(orderId) {
  if (!confirm("Ushbu to'lovni tasdiqlaysizmi? Startapperga 30 kunlik Pro ta'rif faollashadi va Telegram boti orqali bildirishnoma yuboriladi.")) {
    return;
  }
  try {
    const res = await fetch(`${PAYMENT_API}/admin/orders/${orderId}/approve`, {
      method: 'POST',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error("To'lovni tasdiqlashda xatolik yuz berdi");
    showToast("To'lov tasdiqlandi va Pro obuna yoqildi! 🎉", "success");
    loadPaymentOrders();
    loadPaymentStats();
  } catch (err) {
    showToast(err.message, "error");
  }
}

function openRejectModal(orderId) {
  document.getElementById('rejectTargetOrderId').value = orderId;
  document.getElementById('rejectReasonInput').value = "Kvitansiya ma'lumotlari mos kelmadi yoki to'lov summasi to'liq emas.";
  openModal('rejectOrderModal');
}

async function submitRejectOrder() {
  const orderId = document.getElementById('rejectTargetOrderId')?.value;
  const reason = document.getElementById('rejectReasonInput')?.value.trim();
  if (!orderId) return;

  try {
    const res = await fetch(`${PAYMENT_API}/admin/orders/${orderId}/reject`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...getAuthHeaders()
      },
      body: JSON.stringify({ reason })
    });
    if (!res.ok) throw new Error("To'lovni rad etishda xatolik yuz berdi");
    closeModal('rejectOrderModal');
    showToast("To'lov arizasi rad etildi va foydalanuvchiga Telegramda bildirishnoma bordi.", "info");
    loadPaymentOrders();
    loadPaymentStats();
  } catch (err) {
    showToast(err.message, "error");
  }
}

function viewReceiptModal(fileUrl, fileName, code) {
  const modalTitle = document.getElementById('receiptModalTitle');
  const container = document.getElementById('receiptModalContent');
  const dlBtn = document.getElementById('receiptDownloadBtn');

  if (modalTitle) modalTitle.textContent = `📄 To'lov Kvitansiyasi (${code})`;
  if (dlBtn) {
    dlBtn.href = fileUrl;
    dlBtn.download = fileName || `receipt_${code}.pdf`;
  }

  if (container) {
    const isImage = /\.(jpg|jpeg|png|webp|gif)$/i.test(fileUrl);
    if (isImage) {
      container.innerHTML = `<img src="${fileUrl}" alt="Kvitansiya" style="max-width:100%; max-height:550px; border-radius:8px; box-shadow:0 4px 14px rgba(0,0,0,0.1);">`;
    } else {
      container.innerHTML = `<iframe src="${fileUrl}" style="width:100%; height:550px; border:none; border-radius:8px; background:#f8fafc;"></iframe>`;
    }
  }

  openModal('receiptViewModal');
}
