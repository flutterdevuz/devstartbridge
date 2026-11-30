
window._currentOtpCode = '5555';

function autoFillOtpCode(customCode) {
  const c = (customCode || window._currentOtpCode || '5555').toString().trim();
  const digits = c.split('');
  for (let i = 1; i <= 4; i++) {
    const el = document.getElementById('otp-' + i);
    if (el) el.value = digits[i - 1] || '';
  }
}

function showSiteSmsNotification(code) {
  const c = (code || '5555').toString().trim();
  window._currentOtpCode = c;

  const siteCode = document.getElementById('site-sms-code-val');
  if (siteCode) siteCode.textContent = c;
  const siteBadge = document.getElementById('site-sms-badge');
  if (siteBadge) siteBadge.style.display = 'flex';

  const pushCode = document.getElementById('push-code-val');
  if (pushCode) pushCode.textContent = c;
  const pushBox = document.getElementById('phone-push-notification');
  if (pushBox) {
    pushBox.style.display = 'flex';
  }

  // Also auto-fill inputs immediately so user sees it right away!
  autoFillOtpCode(c);
}

/**



 * DevStartBridge — Interaktiv Veb-Sayt Skripti



 * Slayder, Animatsiyalar va Backend API bilan to'liq integratsiya



 */







// ==========================================



// 1. HERO SLIDER LOGIKASI (ANIMATSIYALI SLAYDER)



// ==========================================



let currentSlideIndex = 0;



let sliderInterval = null;







function getSlides() {



  return document.querySelectorAll('.hero-slide');



}







function getDots() {



  return document.querySelectorAll('.slider-dots .dot');



}







function showSlide(index) {



  const slides = getSlides();



  const dots = getDots();



  if (!slides.length) return;



  



  if (index >= slides.length) {



    currentSlideIndex = 0;



  } else if (index < 0) {



    currentSlideIndex = slides.length - 1;



  } else {



    currentSlideIndex = index;



  }







  slides.forEach((slide, i) => {



    slide.classList.toggle('active', i === currentSlideIndex);



  });







  dots.forEach((dot, i) => {



    dot.classList.toggle('active', i === currentSlideIndex);



  });



}







function nextSlide() {



  showSlide(currentSlideIndex + 1);



}







function prevSlide() {



  showSlide(currentSlideIndex - 1);



}







function goToSlide(index) {



  showSlide(index);



  resetSliderTimer();



}







function startSliderTimer() {



  clearInterval(sliderInterval);



  sliderInterval = setInterval(nextSlide, 5500);



}







function resetSliderTimer() {



  clearInterval(sliderInterval);



  startSliderTimer();



}







// Sliderga sichqoncha kelganda avto-almashtirishni to'xtatish



const heroSection = document.querySelector('.hero-section');



if (heroSection) {



  heroSection.addEventListener('mouseenter', () => clearInterval(sliderInterval));



  heroSection.addEventListener('mouseleave', () => startSliderTimer());



}







// ==========================================



// 2. FAQ ACCORDION (SAVOL-JAVOBLAR)



// ==========================================



function toggleFaq(button) {



  const item = button.closest('.faq-card-item');



  const allItems = document.querySelectorAll('.faq-card-item');







  allItems.forEach(it => {



    if (it !== item) {



      it.classList.remove('active');



    }



  });







  item.classList.toggle('active');



}







// ==========================================
// KO'P TILLILIK (i18n) — LANDING PAGE (uz, ru, en)
// ==========================================
const I18N_SITE_DICT = {
  uz: {
    nav_how: "Qanday ishlaydi?",
    nav_startups: "Startuplar uchun",
    nav_specialists: "Mutaxassislar uchun",
    nav_privacy: "G'oya himoyasi",
    nav_faq: "Savollar",
    nav_start: "Boshlash",
    widget_stage: "Loyiha holati",
    widget_idea: "G'oya",
    widget_ai_rec: "AI tavsiyasi",
    widget_mvp_period: "MVP davri",
    hero_slide1_title: "G'oyangiz tayyor.<br>Endi <span class=\"hero-jamoa-pill\">jamoa</span> kerak",
    hero_slide1_sub: "DevStartBridge loyihangizni sun'iy intellekt bilan tahlil qiladi, yetishmayotgan rollarni<br>aniqlaydi va sizni mos dasturchi, dizayner va mutaxassislar bilan bog'laydi.",
    hero_slide2_title: "Sun'iy intellekt bilan<br><span class=\"hero-jamoa-pill\">10 ballik</span> tahlil",
    hero_slide2_sub: "G'oya unikalligi, muammo dolzarbligi, bozor ehtiyoji va texnik imkoniyatlar bo'yicha<br>loyihani to'liq baholaymiz va kuchli jamoa shakllantiramiz.",
    hero_slide3_title: "Kafolatlangan hamkorlik,<br><span class=\"hero-jamoa-pill\">xavfsiz</span> natija",
    hero_slide3_sub: "Avtomatik yuridik shartnomalar, ulush va maoshlar bo'yicha kafolat hamda<br>loyihaning to'liq shaffof rivojlanishi — barchasi bitta joyda.",
    ticker_label: "KIMLAR UCHUN",
    choose_title: "Siz qaysi tomondasiz?",
    choose_sub: "Rolingizni tanlang — platforma takliflar, tahlil va jamoa xaritasini aynan siz uchun moslaydi.",
    choose_founder_title: "G'oyam bor, menga jamoa kerak",
    choose_founder_desc: "AI loyihani tahlil qilib, qaysi mutaxassislar kerakligini aytadi va ularga taklif yuborishga yordam beradi.",
    choose_founder_btn: "Jamoa topish &rsaquo;",
    choose_spec_title: "Qiziqarli startapga qo'shilaman",
    choose_spec_desc: "Rolingiz va sohagingizga mos loyihalar taklif qilinadi — jamoa tarkibi va loyiha bahosini oldindan ko'rasiz.",
    choose_spec_btn: "Jamoaga qo'shilish",
    steps_tag: "QANDAY ISHLAYDI?",
    steps_title: "Uch qadam — va<br>jamoangiz tayyor.",
    steps_sub: "Ma'lumot kiritish 30 soniya oladi. Qolgan ishni sun'iy intellekt bajaradi: baholaydi, rollarni aniqlaydi va mos odamlarni topadi.",
    step1_title: "Rolingizni tanlang",
    step1_desc: "Startap egasi yoki jamoa a'zosi —<br>tanlovingiz butun tajribani moslaydi.",
    step2_title: "Loyihani tasvirlang",
    step2_desc: "Nomi, tavsifi, kategoriya, auditoriya va<br>bosqich — jami 30 soniya.",
    step3_title: "AI jamoani tuzadi",
    step3_desc: "Loyiha 4 mezon bo'yicha baholanadi,<br>zarur rollar va mos kandidatlar chiqariladi.",
    analysis_title: "Taxmin emas — aniq<br>tahlil, ikkala tomon uchun.",
    analysis_desc: "AI loyihani 4 mezon bo'yicha baholaydi va asoschiga zaif joylarni<br>ko'rsatadi. Mutaxassisga esa unga eng mos startaplar moslik foizi bilan<br>tavsiya qiladi.",
    feat_tag: "AFZALLIKLAR",
    feat_title: "Nega aynan<br>DevStartBridge?",
    feat_desc: "Biz jamoa qidirishni tasodifdan tizimga aylantiramiz: har<br>bir qaror ma'lumotga, har bir taklif moslikka asoslanadi.",
    feat1_title: "10 BALLIK BAHO",
    feat1_desc: "Loyiha aniqligi, muammo, bozor<br>va texnika alohida baholanadi.",
    feat2_title: "ROL-XARITA",
    feat2_desc: "Zarur mutaxassislar prioritet<br>bo'yicha tartiblab chiqariladi.",
    feat3_title: "TEZ TAKLIF",
    feat3_desc: "Bir tugma bilan butun jamoaga<br>taklif yuborasiz.",
    feat4_title: "MAXFIYLIK",
    feat4_desc: "Ma'lumotlaringiz faqat siz<br>tanlagan doirada ko'rinadi.",
    stat_visits: "UMUMIY TASHRIFLAR",
    stat_partners: "HAMKOR KOMPANIYALAR",
    stat_team: "JAMOADOSHLAR SONI",
    partners_tag: "HAMKORLAR",
    partners_title: "Hamkor kompaniyalar",
    partners_sub: "Startaplarimiz va iqtidorli mutaxassislarimizni qo'llab-quvvatlovchi yetakchi tashkilotlar hamda venchur fondlar.",
    team_tag: "JAMOA",
    team_title: "Loyiha a'zolari",
    faq_tag: "SAVOLLAR",
    faq_title: "Ko'p beriladigan<br>savollar",
    faq_sub: "Biz jamoa qidirishni tasodifdan tizimga aylantiramiz: har bir qaror ma'lumotga, har bir taklif moslikka asoslanadi.",
    cta_title: "Ilovani yuklab olish",
    cta_sub: "Rolingizni tanlang — qolganini sun'iy intellekt bilan birga<br>hal qilamiz.",
    cta_founder_btn: "Jamoa topish &rsaquo;",
    cta_spec_btn: "Jamoaga qo'shilish",
    footer_rights: "&copy; 2026 DevStartBridge. Barcha huquqlar himoyalangan.",
    footer_contact: "Aloqa uchun:",
    footer_privacy: "Maxfiylik siyosati"
  },
  ru: {
    nav_how: "Как это работает?",
    nav_startups: "Для стартапов",
    nav_specialists: "Для специалистов",
    nav_privacy: "Защита идеи",
    nav_faq: "Вопросы",
    nav_start: "Начать",
    widget_stage: "Статус проекта",
    widget_idea: "Идея",
    widget_ai_rec: "Рекомендация ИИ",
    widget_mvp_period: "Период MVP",
    hero_slide1_title: "Идея готова.<br>Теперь нужна <span class=\"hero-jamoa-pill\">команда</span>",
    hero_slide1_sub: "DevStartBridge анализирует проект с помощью ИИ, определяет недостающие роли<br>и соединяет вас с подходящими разработчиками, дизайнерами и экспертами.",
    hero_slide2_title: "Оценка проекта на<br><span class=\"hero-jamoa-pill\">10 баллов</span> с ИИ",
    hero_slide2_sub: "Полная оценка уникальности идеи, актуальности проблемы, рынка и технологий<br>для формирования сильной и мотивированной команды.",
    hero_slide3_title: "Гарантированное партнерство,<br><span class=\"hero-jamoa-pill\">безопасный</span> результат",
    hero_slide3_sub: "Автоматические юридические договоры, гарантия долей и выплат —<br>полная прозрачность развития проекта в одном месте.",
    ticker_label: "ДЛЯ КОГО",
    choose_title: "На какой вы стороне?",
    choose_sub: "Выберите роль — платформа адаптирует предложения, анализ и карту команды именно для вас.",
    choose_founder_title: "Есть идея, нужна команда",
    choose_founder_desc: "ИИ проанализирует стартап, укажет нужных специалистов и поможет отправить им офферы.",
    choose_founder_btn: "Найти команду &rsaquo;",
    choose_spec_title: "Присоединюсь к стартапу",
    choose_spec_desc: "Проекты подбираются под вашу роль и стек — вы заранее видите состав команды и оценку идеи.",
    choose_spec_btn: "Вступить в команду",
    steps_tag: "КАК ЭТО РАБОТАЕТ?",
    steps_title: "Три шага — и<br>ваша команда готова.",
    steps_sub: "Ввод данных занимает 30 секунд. Остальное сделает искусственный интеллект: оценит, выявит роли и найдет людей.",
    step1_title: "Выберите роль",
    step1_desc: "Фаундер стартапа или участник команды —<br>выбор настраивает весь пользовательский опыт.",
    step2_title: "Опишите проект",
    step2_desc: "Название, описание, категория, аудитория и<br>текущая стадия — всего 30 секунд.",
    step3_title: "ИИ формирует команду",
    step3_desc: "Проект оценивается по 4 критериям,<br>определяются роли и подходящие кандидаты.",
    analysis_title: "Не догадки — точный<br>анализ для обеих сторон.",
    analysis_desc: "ИИ оценивает проект по 4 критериям и показывает фаундеру точки роста,<br>а специалисту рекомендует стартапы с точным процентом соответствия.",
    feat_tag: "ПРЕИМУЩЕСТВА",
    feat_title: "Почему именно<br>DevStartBridge?",
    feat_desc: "Мы превращаем поиск команды из случайности в систему: каждое<br>решение основано на данных, а каждое предложение — на совпадении интересов.",
    feat1_title: "10-БАЛЛЬНАЯ ОЦЕНКА",
    feat1_desc: "Четкость идеи, проблема, рынок<br>и технологии оцениваются отдельно.",
    feat2_title: "КАРТА РОЛЕЙ",
    feat2_desc: "Необходимые специалисты сортируются<br>по строгому приоритету.",
    feat3_title: "БЫСТРЫЙ ОФФЕР",
    feat3_desc: "Отправляйте приглашения всей<br>команде в один клик.",
    feat4_title: "КОНФИДЕНЦИАЛЬНОСТЬ",
    feat4_desc: "Ваши данные видны только в<br>выбранном вами кругу доступа.",
    stat_visits: "ОБЩИЕ ВИЗИТЫ",
    stat_partners: "КОМПАНИИ-ПАРТНЕРЫ",
    stat_team: "ЧЛЕНОВ КОМАНДЫ",
    partners_tag: "ПАРТНЕРЫ",
    partners_title: "Компании-партнеры",
    partners_sub: "Ведущие организации и венчурные фонды, поддерживающие наши стартапы и специалистов.",
    team_tag: "КОМАНДА",
    team_title: "Участники проекта",
    faq_tag: "ВОПРОСЫ И ОТВЕТЫ",
    faq_title: "Часто задаваемые<br>вопросы",
    faq_sub: "Мы превращаем поиск команды из случайности в систему: решения на основе данных, предложения на основе совпадения.",
    cta_title: "Скачать приложение",
    cta_sub: "Выберите свою роль — остальное решим вместе с искусственным интеллектом.",
    cta_founder_btn: "Найти команду &rsaquo;",
    cta_spec_btn: "Вступить в команду",
    footer_rights: "&copy; 2026 DevStartBridge. Все права защищены.",
    footer_contact: "Для связи:",
    footer_privacy: "Политика конфиденциальности"
  },
  en: {
    nav_how: "How it works?",
    nav_startups: "For Startups",
    nav_specialists: "For Specialists",
    nav_privacy: "Idea Protection",
    nav_faq: "FAQ",
    nav_start: "Get Started",
    widget_stage: "Project Stage",
    widget_idea: "Idea",
    widget_ai_rec: "AI Recommendation",
    widget_mvp_period: "MVP Period",
    hero_slide1_title: "Idea is ready.<br>Now you need a <span class=\"hero-jamoa-pill\">team</span>",
    hero_slide1_sub: "DevStartBridge analyzes your project with AI, determines missing roles,<br>and matches you with suitable developers, designers, and specialists.",
    hero_slide2_title: "10-point AI analysis<br>for your <span class=\"hero-jamoa-pill\">startup</span>",
    hero_slide2_sub: "We evaluate uniqueness, problem urgency, market demand, and technical feasibility<br>to build a high-performing and dedicated team.",
    hero_slide3_title: "Guaranteed partnership,<br><span class=\"hero-jamoa-pill\">secure</span> results",
    hero_slide3_sub: "Automated legal agreements, equity and stipend security, and transparent collaboration —<br>all in one place.",
    ticker_label: "DESIGNED FOR",
    choose_title: "Which side are you on?",
    choose_sub: "Select your role — the platform tailors offers, insights, and team maps specifically for you.",
    choose_founder_title: "I have an idea, I need a team",
    choose_founder_desc: "AI evaluates the project, highlights needed specialists, and helps you send invitations.",
    choose_founder_btn: "Find a Team &rsaquo;",
    choose_spec_title: "I want to join a startup",
    choose_spec_desc: "Projects matched to your role and tech stack — preview team composition and project score upfront.",
    choose_spec_btn: "Join a Team",
    steps_tag: "HOW IT WORKS",
    steps_title: "Three steps — and<br>your team is ready.",
    steps_sub: "Entering information takes 30 seconds. AI handles the rest: evaluates, pinpoints roles, and finds candidates.",
    step1_title: "Select your role",
    step1_desc: "Startup founder or team member —<br>your choice tailors the whole experience.",
    step2_title: "Describe the project",
    step2_desc: "Title, description, category, audience, and<br>stage — only takes 30 seconds.",
    step3_title: "AI assembles the team",
    step3_desc: "Evaluated across 4 key metrics,<br>required roles and candidate matches are generated.",
    analysis_title: "Not guesswork — precise<br>analysis for both sides.",
    analysis_desc: "AI evaluates the venture across 4 metrics, showing founders room for improvement<br>while recommending projects to specialists with exact match scores.",
    feat_tag: "ADVANTAGES",
    feat_title: "Why choose<br>DevStartBridge?",
    feat_desc: "We turn team hunting from random chance into an exact system: every decision is data-backed, every match is verified.",
    feat1_title: "10-POINT SCORE",
    feat1_desc: "Clarity, problem urgency, market<br>and tech are evaluated individually.",
    feat2_title: "ROLE MAP",
    feat2_desc: "Crucial specialists are sorted and<br>highlighted by strict priority.",
    feat3_title: "INSTANT OFFERS",
    feat3_desc: "Send invites to the entire candidate<br>pool with a single click.",
    feat4_title: "CONFIDENTIALITY",
    feat4_desc: "Your data is only visible to the<br>exact audience you choose.",
    stat_visits: "TOTAL VISITS",
    stat_partners: "PARTNER COMPANIES",
    stat_team: "TEAM MEMBERS",
    partners_tag: "PARTNERS",
    partners_title: "Partner Companies",
    partners_sub: "Leading organizations and venture funds supporting our startups and skilled specialists.",
    team_tag: "OUR TEAM",
    team_title: "Project Members",
    faq_tag: "FAQ",
    faq_title: "Frequently Asked<br>Questions",
    faq_sub: "We turn team building from chance into a system: data-driven decisions and tailored recommendations.",
    cta_title: "Download the App",
    cta_sub: "Choose your role — we'll handle the rest together with artificial intelligence.",
    cta_founder_btn: "Find a Team &rsaquo;",
    cta_spec_btn: "Join a Team",
    footer_rights: "&copy; 2026 DevStartBridge. All rights reserved.",
    footer_contact: "Contact us:",
    footer_privacy: "Privacy Policy"
  }
};

let currentSiteLang = localStorage.getItem('devstart_site_lang') || 'uz';

function applyWebsiteLanguage(lang) {
  if (!['uz', 'ru', 'en'].includes(lang)) {
    lang = 'uz';
  }
  currentSiteLang = lang;
  try {
    localStorage.setItem('devstart_site_lang', lang);
  } catch (e) {}

  const selectEl = document.getElementById('siteLangSelect');
  if (selectEl && selectEl.value !== lang) {
    selectEl.value = lang;
  }

  // Update Flag Buttons active indicator
  document.querySelectorAll('.btn-flag').forEach(btn => {
    const isCur = btn.getAttribute('data-lang') === lang;
    btn.classList.toggle('active', isCur);
    if (isCur) {
      btn.setAttribute('aria-pressed', 'true');
    } else {
      btn.removeAttribute('aria-pressed');
    }
  });

  const dict = I18N_SITE_DICT[lang] || I18N_SITE_DICT['uz'];
  document.querySelectorAll('[data-i18n]').forEach(el => {
    const key = el.getAttribute('data-i18n');
    if (dict[key]) {
      el.innerHTML = dict[key];
    }
  });

  if (document.documentElement) {
    document.documentElement.lang = lang;
  }
}

function changeWebsiteLanguage(lang) {
  applyWebsiteLanguage(lang);
  if (typeof fetchSystemData === 'function') {
    fetchSystemData();
  }
}
window.changeWebsiteLanguage = changeWebsiteLanguage;
window.applyWebsiteLanguage = applyWebsiteLanguage;

function initWebsiteLanguage() {
  const saved = localStorage.getItem('devstart_site_lang') || 'uz';
  applyWebsiteLanguage(saved);
}

// ==========================================
// 3. BACKEND API BILAN INTEGRATSIYA (DYNAMIC FETCH)
// ==========================================



function getAppApiBase() {
  const loc = window.location;
  if (loc && loc.hostname && loc.hostname.endsWith('devstartbridge.uz')) {
    return `${loc.protocol}//api.devstartbridge.uz`;
  }
  if (loc && loc.hostname && loc.hostname.endsWith('localhost')) {
    return `${loc.protocol}//api.localhost:${loc.port || '8000'}`;
  }
  if (loc && loc.protocol && loc.protocol.startsWith('http')) {
    if (loc.hostname.includes('devstartbridge.uz')) {
      return `${loc.protocol}//api.devstartbridge.uz`;
    }
    const parts = loc.hostname.split('.');
    if (parts.length > 1) {
      return `${loc.protocol}//api.${loc.hostname}${loc.port ? ':' + loc.port : ''}`;
    }
    return `${loc.protocol}//api.localhost:${loc.port || '8000'}`;
  }
  return 'https://api.devstartbridge.uz';
}



const API_BASE = getAppApiBase();







function resolveMediaUrl(url) {



  if (!url) return '';



  if (url.startsWith('http://') || url.startsWith('https://') || url.startsWith('data:')) {



    return url;



  }



  return `${API_BASE}${url.startsWith('/') ? '' : '/'}${url}`;



}







async function fetchSystemData() {



  try {



    // 0. Dinamik sayt sozlamalari (Live CMS)



    try {



      const setRes = await fetch(`${API_BASE}/api/v1/system/settings`);



      if (setRes.ok) {



        const settings = await setRes.json();



        applySiteSettings(settings);



      }



    } catch (e) {



      console.warn('Settings load warning:', e);



    }







    // 0. Tashrifni qayd etish (/api/v1/system/track-visit)
    try {
      const visitRes = await fetch(`${API_BASE}/api/v1/system/track-visit`, { method: 'POST' });
      if (visitRes.ok) {
        const visitData = await visitRes.json();
        const visitsEl = document.getElementById('stat-visits-count');
        if (visitsEl && visitData.total_visits !== undefined && !window.__cmsStatVisitsOverridden) {
          visitsEl.setAttribute('data-target', visitData.total_visits);
          visitsEl.textContent = visitData.total_visits;
        }
      }
    } catch (e) {
      console.warn('Track visit warning:', e);
    }

    // 1. Platforma statistikasi va Ticker rollari (/api/v1/system/stats)



    try {



      const statsRes = await fetch(`${API_BASE}/api/v1/system/stats`);



      if (statsRes.ok) {



        const stats = await statsRes.json();



        



        // Ticker rollari



        if (stats.ticker_roles && stats.ticker_roles.length > 0 && !window.__cmsTickerOverridden) {



          const itemsHtml = stats.ticker_roles.map(r => `<span class="ticker-role">${r}</span>`).join('');



          document.querySelectorAll('.ticker-item-block').forEach(b => {



            b.innerHTML = itemsHtml;



          });



        }







        // Statistika: Umumiy tashriflar soni
        const visitsStatEl = document.getElementById('stat-visits-count');
        if (visitsStatEl && stats.total_visits !== undefined && !window.__cmsStatVisitsOverridden) {
          visitsStatEl.setAttribute('data-target', stats.total_visits);
          visitsStatEl.textContent = stats.total_visits;
        }

        // Statistika: Hamkor kompaniyalar soni
        const partnersStatEl = document.getElementById('stat-partners-count');
        if (partnersStatEl && stats.total_partners !== undefined && !window.__cmsStatPartnersOverridden) {
          partnersStatEl.setAttribute('data-target', stats.total_partners);
          partnersStatEl.textContent = stats.total_partners;
        }

        // Statistika: Jamoa a'zolari / mutaxassislar soni
        const teamCountEl = document.getElementById('stat-team-count');
        if (teamCountEl && stats.total_specialists !== undefined && !window.__cmsStatTeamOverridden) {
          teamCountEl.setAttribute('data-target', stats.total_specialists);
          teamCountEl.textContent = stats.total_specialists;
        }



      }



    } catch (e) {



      console.warn('Platform stats error:', e);



    }







    // 2. Tizim va Kontaktlar ma'lumotlari (/api/v1/system/info)



    try {



      const infoRes = await fetch(`${API_BASE}/api/v1/system/info`);



      if (infoRes.ok) {



        const info = await infoRes.json();



        if (info.contacts) {



          const emailEl = document.getElementById('footer-email');



          const phoneEl = document.getElementById('footer-phone');



          if (emailEl) {



            emailEl.textContent = info.contacts.email;



            emailEl.href = `mailto:${info.contacts.email}`;



          }



          if (phoneEl) {



            phoneEl.textContent = info.contacts.phone;



          }



        }



      }



    } catch (e) {



      console.warn('Info load warning:', e);



    }







    // 3. Hamkor kompaniyalarni olish (/api/v1/system/partners)



    try {



      const partnersRes = await fetch(`${API_BASE}/api/v1/system/partners?lang=${encodeURIComponent(currentSiteLang)}`, {
        headers: { 'Accept-Language': currentSiteLang }
      });



      if (partnersRes.ok) {
        const partners = await partnersRes.json();
        const pContainer = document.getElementById('partners-container');
        const pSection = document.getElementById('hamkorlar');
        const navLinks = document.querySelectorAll('a[href="#hamkorlar"]');

        if (Array.isArray(partners) && partners.length > 0) {
          if (pSection) {
            pSection.classList.remove('is-hidden');
            pSection.style.setProperty('display', 'block', 'important');
          }
          navLinks.forEach(l => {
            const li = l.closest('li');
            if (li) li.style.setProperty('display', '', '');
            else l.style.setProperty('display', '', '');
          });

          if (pContainer) {
            pContainer.innerHTML = partners.map(p => {
              const resolvedLogo = resolveMediaUrl(p.logo_url);
              const logoHtml = resolvedLogo
                ? `<img src="${resolvedLogo}" alt="${p.name}" onerror="this.outerHTML='<span>${(p.name || 'DS').substring(0, 2).toUpperCase()}</span>'">`
                : `<span>${(p.name || 'DS').substring(0, 2).toUpperCase()}</span>`;
              const linkStart = p.website_url ? `<a href="${p.website_url}" target="_blank" rel="noopener" class="partner-company-card">` : `<div class="partner-company-card">`;
              const linkEnd = p.website_url ? `</a>` : `</div>`;
              return `
                ${linkStart}
                  <div class="partner-logo-box">${logoHtml}</div>
                  <div class="partner-name">${p.name}</div>
                  <span class="partner-category">${p.category || 'Hamkor'}</span>
                  <div class="partner-desc">${p.description || ''}</div>
                ${linkEnd}
              `;
            }).join('');
          }

          // Hamkorlar sonini stat-partners-count ga sinxronlash
          const pCountEl = document.getElementById('stat-partners-count');
          if (pCountEl && !window.__cmsStatPartnersOverridden) {
            pCountEl.setAttribute('data-target', partners.length);
            pCountEl.textContent = partners.length;
          }
        } else {
          // Hamkorlar bo'sh bo'lsa butun boshli "HAMKORLAR / Hamkor kompaniyalar" blokini qat'iy yashirish
          if (pSection) {
            pSection.classList.add('is-hidden');
            pSection.style.setProperty('display', 'none', 'important');
          }
          if (pContainer) pContainer.innerHTML = '';
          navLinks.forEach(l => {
            const li = l.closest('li');
            if (li) li.style.setProperty('display', 'none', 'important');
            else l.style.setProperty('display', 'none', 'important');
          });
          const pCountEl = document.getElementById('stat-partners-count');
          if (pCountEl && !window.__cmsStatPartnersOverridden) {
            pCountEl.setAttribute('data-target', 0);
            pCountEl.textContent = '0';
          }
        }
      } else {
        const pSection = document.getElementById('hamkorlar');
        if (pSection) {
          pSection.classList.add('is-hidden');
          pSection.style.setProperty('display', 'none', 'important');
        }
      }
    } catch (e) {
      console.warn('Partners load warning:', e);
      const pSection = document.getElementById('hamkorlar');
      if (pSection) {
        pSection.classList.add('is-hidden');
        pSection.style.setProperty('display', 'none', 'important');
      }
    }







    // 4. Haqiqiy Mutaxassislar va Jamoa (/api/v1/specialists)



    try {



      let specialists = [];



      const specRes = await fetch(`${API_BASE}/api/v1/system/team?lang=${encodeURIComponent(currentSiteLang)}`, {
        headers: { 'Accept-Language': currentSiteLang }
      });



      if (specRes.ok) {



        specialists = await specRes.json();



      }







      const container = document.getElementById('team-container');



      if (container && specialists.length > 0) {



        container.innerHTML = specialists.map(s => {



          const resolvedAvatar = resolveMediaUrl(s.avatar_url);



          const avatarHtml = resolvedAvatar



            ? `<img src="${resolvedAvatar}" alt="${s.full_name}" class="member-photo-img" onerror="this.outerHTML='<div class=\'member-placeholder-shape\'></div>'">`



            : `<div class="member-placeholder-shape"></div>`;







          return `



            <div class="team-member-card">



              <div class="member-avatar-box">${avatarHtml}</div>



              <div class="member-info-content">



                <div class="member-name">${s.full_name}</div>



                <div class="member-role">${s.role_title || s.title_role || 'Mutaxassis'}</div>



              </div>



            </div>



          `;



        }).join('');







        // Statistika blokidagi jamoa sonini ham yangilash



        const teamStatEl = document.getElementById('stat-team-count');



        if (teamStatEl && !window.__cmsStatTeamOverridden) {



          teamStatEl.setAttribute('data-target', specialists.length);



          teamStatEl.textContent = specialists.length;



        }







        // Hero AI tavsiyasi widgetiga haqiqiy mutaxassislarni ko'rsatish



        if (specialists[0] && !window.__cmsHeroNameOverridden) {



          const candEl = document.querySelector('.cand-name-text');



          if (candEl) candEl.textContent = specialists[0].full_name;



        }



        if (specialists[1]) {



          const layer2 = document.querySelector('.candidate-pill-layer.layer-2 .cand-layer-text');



          if (layer2) layer2.textContent = specialists[1].full_name;



        }



        if (specialists[2]) {



          const layer3 = document.querySelector('.candidate-pill-layer.layer-3 .cand-layer-text');



          if (layer3) layer3.textContent = specialists[2].full_name;



        }



      } else {



        // Fallback: /api/v1/system/team



        const teamRes = await fetch(`${API_BASE}/api/v1/system/team?lang=${encodeURIComponent(currentSiteLang)}`, {
          headers: { 'Accept-Language': currentSiteLang }
        });



        if (teamRes.ok) {



          const team = await teamRes.json();



          if (container && team.length > 0) {



            container.innerHTML = team.slice(0, 4).map(m => `



              <div class="team-member-card">



                <div class="member-avatar-box"><div class="member-placeholder-shape"></div></div>



                <div class="member-info-content">



                  <div class="member-name">${m.full_name}</div>



                  <div class="member-role">${m.role_title || 'Mutaxassis'}</div>



                </div>



              </div>



            `).join('');



          }



        }



      }



    } catch (e) {



      console.warn('Specialists load warning:', e);



    }







    // 5. FAQ savollarini olish (/api/v1/system/faqs)



    try {



      const faqRes = await fetch(`${API_BASE}/api/v1/system/faqs?lang=${encodeURIComponent(currentSiteLang)}`, {
        headers: { 'Accept-Language': currentSiteLang }
      });



      if (faqRes.ok) {



        const faqs = await faqRes.json();



        const faqContainer = document.getElementById('faq-container');



        if (faqContainer && faqs.length > 0) {



          faqContainer.innerHTML = faqs.map((faq, index) => `



            <div class="faq-card-item ${index === 0 ? 'active' : ''}">



              <button class="faq-btn-trigger" onclick="toggleFaq(this)">



                <span class="faq-question-text">${faq.question}</span>



                <svg class="faq-chevron-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">



                  <path d="M6 9l6 6 6-6"/>



                </svg>



              </button>



              <div class="faq-card-body">



                <p>${faq.answer}</p>



              </div>



            </div>



          `).join('');



        }



      }



    } catch (e) {



      console.warn('FAQ load warning:', e);



    }







    // Barcha ma'lumotlar yangilangach, statistika raqamlarini animatsiya qilish



    initStatsCounter();







  } catch (error) {



    console.log("API ma'lumotlarini yuklashda tarmoq kutilmoqda:", error);



  }



}







// ==========================================





// ==========================================
// 4. LANDING PAGE NAVIGATION & SMOOTH SCROLL
// ==========================================

function scrollToSection(sectionId) {
  const el = document.getElementById(sectionId);
  if (el) {
    el.scrollIntoView({ behavior: 'smooth' });
  }
}
window.scrollToSection = scrollToSection;

function openModal(preferredRole) {
  if (preferredRole === 'founder') {
    scrollToSection('startaplar');
  } else if (preferredRole === 'specialist') {
    scrollToSection('mutaxassislar');
  } else {
    scrollToSection('qanday-ishlaydi');
  }
}
window.openModal = openModal;
window.openAuthModal = openModal;

function handleNavBoshlashClick() {
  scrollToSection('startaplar');
}
window.handleNavBoshlashClick = handleNavBoshlashClick;

// Floating navbar scroll effect
window.addEventListener('scroll', () => {
  const nav = document.querySelector('.navbar-floating-wrap');
  if (nav) {
    if (window.scrollY > 20) {
      nav.classList.add('scrolled');
    } else {
      nav.classList.remove('scrolled');
    }
  }
});

// Clear any residual workspace or redirect state
try {
  localStorage.removeItem('onboarding_completed');
  localStorage.removeItem('active_user_id');
  localStorage.removeItem('user_role');
} catch (e) {}

// Initial load
document.addEventListener('DOMContentLoaded', () => {
  if (typeof initWebsiteLanguage === 'function') {
    initWebsiteLanguage();
  }
  if (typeof fetchSystemData === 'function') {
    fetchSystemData();
  }
  if (typeof fetchWebsitePaymentSettings === 'function') {
    fetchWebsitePaymentSettings();
  }
  if (typeof startSliderTimer === 'function') {
    startSliderTimer();
  }
});

async function fetchWebsitePaymentSettings() {
  try {
    const res = await fetch(`${API_BASE}/api/v1/payment/settings`);
    if (!res.ok) return;
    const data = await res.json();
    const monthly = data.monthly_price || 50000;
    const finalPrice = data.final_price || monthly;
    const discountActive = data.discount_active === true;
    const discountPercent = data.discount_percent || 0;
    const promo = data.promo_text || '';
    const card = data.card_number || '';
    const bank = data.bank_name || '';

    const priceEl = document.getElementById('siteProPrice');
    if (priceEl) {
      priceEl.textContent = Number(finalPrice).toLocaleString('uz-UZ').replace(/,/g, ' ');
    }

    const oldPriceEl = document.getElementById('siteProOldPrice');
    const badgeEl = document.getElementById('siteProDiscountBadge');
    if (discountActive && finalPrice < monthly) {
      if (oldPriceEl) {
        oldPriceEl.textContent = Number(monthly).toLocaleString('uz-UZ').replace(/,/g, ' ') + " so'm";
        oldPriceEl.style.display = 'inline';
      }
      if (badgeEl) {
        badgeEl.textContent = discountPercent > 0 ? `🔥 -${discountPercent}% AKSIYA` : '🔥 Maxsus taklif';
        badgeEl.style.display = 'inline-block';
      }
    } else if (badgeEl) {
      badgeEl.style.display = 'inline-block';
    }

    const promoEl = document.getElementById('siteProPromoText');
    if (promoEl && promo && discountActive) {
      promoEl.textContent = promo;
      promoEl.style.display = 'block';
    }

    const stepPriceEl = document.getElementById('siteProStepPrice');
    if (stepPriceEl) {
      stepPriceEl.textContent = Number(finalPrice).toLocaleString('uz-UZ').replace(/,/g, ' ');
    }

    const cardEl = document.getElementById('siteProCardNumber');
    if (cardEl && card) {
      cardEl.textContent = card;
    }
    const bankEl = document.getElementById('siteProBankName');
    if (bankEl && bank) {
      bankEl.textContent = bank;
    }
  } catch (e) {
    console.warn("fetchWebsitePaymentSettings error:", e);
  }
}
window.fetchWebsitePaymentSettings = fetchWebsitePaymentSettings;


function initStatsCounter() {
  const statNums = document.querySelectorAll('.stat-num');
  if (!statNums.length) return;
  statNums.forEach(el => {
    const raw = el.textContent.replace(/[^0-9]/g, '');
    const target = parseInt(el.getAttribute('data-target') || raw) || 0;
    if (target > 0) {
      let current = 0;
      const step = Math.max(1, Math.ceil(target / 30));
      const suffix = el.textContent.includes('%') ? '%' : '+';
      const timer = setInterval(() => {
        current += step;
        if (current >= target) {
          el.textContent = target + suffix;
          clearInterval(timer);
        } else {
          el.textContent = current + suffix;
        }
      }, 35);
    }
  });
}
window.initStatsCounter = initStatsCounter;

function applySiteSettings(data) {
  if (!data) return;

  // 1. Umumiy va Brending
  if (data.general) {
    const g = data.general;
    if (g.site_name) {
      document.title = g.site_name + " — G'oyadan jamoagacha";
    }
    if (g.logo_text) {
      document.querySelectorAll('.logo-text, .mobile-nav-brand').forEach(el => el.textContent = g.logo_text);
    }
    if (g.nav_btn_text) {
      document.querySelectorAll('.btn-nav-boshlash, .mobile-cta-btn').forEach(el => el.textContent = g.nav_btn_text);
    }
    if (g.logo_icon_type === 'image' && g.logo_image_url) {
      document.querySelectorAll('.logo-svg, .mobile-nav-logo svg').forEach(svg => {
        const img = document.createElement('img');
        img.src = g.logo_image_url;
        img.alt = g.logo_text || 'Logo';
        img.style.maxHeight = '28px';
        img.style.objectFit = 'contain';
        svg.parentNode.replaceChild(img, svg);
      });
    }
  }

  // 2. Hero Bo'limi
  if (data.hero) {
    const h = data.hero;
    const heroTitle = document.querySelector('.hero-title');
    if (heroTitle) {
      const l1 = h.title_line1 || "G'oyangiz tayyor.";
      const hl = h.title_highlight || "jamoa";
      const l2 = h.title_line2 || "kerak";
      heroTitle.innerHTML = `${escapeHtml(l1)} <span class="hero-jamoa-pill" style="${h.highlight_bg ? 'background-color:' + h.highlight_bg + ';' : ''}">${escapeHtml(hl)}</span> ${escapeHtml(l2)}`;
      if (h.title_size) heroTitle.style.fontSize = h.title_size;
    }
    const heroSub = document.querySelector('.hero-subtitle');
    if (heroSub) {
      if (h.subtitle) heroSub.textContent = h.subtitle;
      if (h.subtitle_size) heroSub.style.fontSize = h.subtitle_size;
    }
    if (h.widget_rec_name) {
      const rec = document.querySelector('.cand-name-text');
      if (rec) rec.textContent = h.widget_rec_name;
    }
    if (h.widget_cal_title) {
      const cal = document.querySelector('.cal-title');
      if (cal) cal.textContent = h.widget_cal_title;
    }
  }

  // 3. Ticker
  if (data.ticker) {
    if (data.ticker.top_label) {
      const tLabel = document.querySelector('.ticker-top-label');
      if (tLabel) tLabel.textContent = data.ticker.top_label;
    }
    if (Array.isArray(data.ticker.roles) && data.ticker.roles.length > 0) {
      window.__cmsTickerOverridden = true;
      const rolesHtml = data.ticker.roles.map(r => `<span class="ticker-role">${escapeHtml(r)}</span>`).join('');
      document.querySelectorAll('.ticker-item-block').forEach(b => b.innerHTML = rolesHtml);
    }
  }

  // 4. Statistika
  if (data.stats) {
    const s = data.stats;
    const vEl = document.getElementById('stat-visits-count');
    const pEl = document.getElementById('stat-partners-count');
    const tEl = document.getElementById('stat-team-count');

    if (s.stat1_number && vEl) {
      window.__cmsStatVisitsOverridden = true;
      vEl.setAttribute('data-target', s.stat1_number);
      vEl.textContent = s.stat1_number;
    }
    if (s.stat2_number && pEl) {
      window.__cmsStatPartnersOverridden = true;
      pEl.setAttribute('data-target', s.stat2_number);
      pEl.textContent = s.stat2_number;
    }
    if (s.stat3_number && tEl) {
      window.__cmsStatTeamOverridden = true;
      tEl.setAttribute('data-target', s.stat3_number);
      tEl.textContent = s.stat3_number;
    }
    const labels = document.querySelectorAll('.stats-counter-card .stat-label, .section-stats-banner .stat-label');
    if (labels && labels.length >= 3) {
      if (s.stat1_label) labels[0].textContent = s.stat1_label;
      if (s.stat2_label) labels[1].textContent = s.stat2_label;
      if (s.stat3_label) labels[2].textContent = s.stat3_label;
    }
  }

  // 5. "Siz qaysi tomondasiz?" (Choose cards)
  if (data.choose) {
    const c = data.choose;
    const chTitle = document.querySelector('.section-choose .section-serif-title');
    if (chTitle && c.title) chTitle.textContent = c.title;
    const chSub = document.querySelector('.section-choose .section-serif-sub');
    if (chSub && c.subtitle) chSub.textContent = c.subtitle;

    const card1Title = document.querySelector('.choose-card:nth-child(1) h3');
    if (card1Title && c.card1_title) card1Title.textContent = c.card1_title;
    const card1Desc = document.querySelector('.choose-card:nth-child(1) p');
    if (card1Desc && c.card1_desc) card1Desc.textContent = c.card1_desc;
    const card1Btn = document.querySelector('.choose-card:nth-child(1) .btn');
    if (card1Btn && c.card1_btn_text) card1Btn.textContent = c.card1_btn_text;

    const card2Title = document.querySelector('.choose-card:nth-child(2) h3');
    if (card2Title && c.card2_title) card2Title.textContent = c.card2_title;
    const card2Desc = document.querySelector('.choose-card:nth-child(2) p');
    if (card2Desc && c.card2_desc) card2Desc.textContent = c.card2_desc;
    const card2Btn = document.querySelector('.choose-card:nth-child(2) .btn');
    if (card2Btn && c.card2_btn_text) card2Btn.textContent = c.card2_btn_text;
  }

  // 6. "Qanday ishlaydi?" (Steps)
  if (data.steps) {
    const st = data.steps;
    const stTag = document.querySelector('.section-steps .section-tag-cyan');
    if (stTag && st.tag) stTag.textContent = st.tag;
    const stTitle = document.querySelector('.section-steps .section-serif-title');
    if (stTitle && st.title) stTitle.innerHTML = st.title;
    const stSub = document.querySelector('.section-steps p');
    if (stSub && st.subtitle) stSub.textContent = st.subtitle;

    const s1H = document.querySelector('.step-box:nth-child(1) h4');
    if (s1H && st.step1_title) s1H.textContent = st.step1_title;
    const s1P = document.querySelector('.step-box:nth-child(1) p');
    if (s1P && st.step1_desc) s1P.textContent = st.step1_desc;

    const s2H = document.querySelector('.step-box:nth-child(2) h4');
    if (s2H && st.step2_title) s2H.textContent = st.step2_title;
    const s2P = document.querySelector('.step-box:nth-child(2) p');
    if (s2P && st.step2_desc) s2P.textContent = st.step2_desc;

    const s3H = document.querySelector('.step-box:nth-child(3) h4');
    if (s3H && st.step3_title) s3H.textContent = st.step3_title;
    const s3P = document.querySelector('.step-box:nth-child(3) p');
    if (s3P && st.step3_desc) s3P.textContent = st.step3_desc;
  }

  // 7. 4 Himoya Qalqoni (Features)
  if (data.features) {
    const f = data.features;
    const fTag = document.querySelector('.features-left-col .section-tag-cyan');
    if (fTag && f.tag) fTag.textContent = f.tag;
    const fTitle = document.querySelector('.features-left-col .section-serif-title');
    if (fTitle && f.title) fTitle.textContent = f.title;
    const fSub = document.querySelector('.features-subtext');
    if (fSub && f.subtitle) fSub.textContent = f.subtitle;

    const f1H = document.querySelector('.feature-cell:nth-child(1) h4');
    if (f1H && f.item1_title) f1H.textContent = f.item1_title;
    const f1P = document.querySelector('.feature-cell:nth-child(1) p');
    if (f1P && f.item1_desc) f1P.textContent = f.item1_desc;

    const f2H = document.querySelector('.feature-cell:nth-child(2) h4');
    if (f2H && f.item2_title) f2H.textContent = f.item2_title;
    const f2P = document.querySelector('.feature-cell:nth-child(2) p');
    if (f2P && f.item2_desc) f2P.textContent = f.item2_desc;

    const f3H = document.querySelector('.feature-cell:nth-child(3) h4');
    if (f3H && f.item3_title) f3H.textContent = f.item3_title;
    const f3P = document.querySelector('.feature-cell:nth-child(3) p');
    if (f3P && f.item3_desc) f3P.textContent = f.item3_desc;

    const f4H = document.querySelector('.feature-cell:nth-child(4) h4');
    if (f4H && f.item4_title) f4H.textContent = f.item4_title;
    const f4P = document.querySelector('.feature-cell:nth-child(4) p');
    if (f4P && f.item4_desc) f4P.textContent = f.item4_desc;
  }

  // 8. CTA & Banner
  if (data.cta) {
    const ct = data.cta;
    const cTitle = document.querySelector('.cta-content h2, .section-cta h2');
    if (cTitle && ct.title) cTitle.textContent = ct.title;
    const cSub = document.querySelector('.cta-content p, .section-cta p');
    if (cSub && ct.subtitle) cSub.textContent = ct.subtitle;
    const cBtn1 = document.querySelector('.cta-btn-primary');
    if (cBtn1 && ct.btn1_text) cBtn1.textContent = ct.btn1_text;
    const cBtn2 = document.querySelector('.cta-btn-secondary');
    if (cBtn2 && ct.btn2_text) cBtn2.textContent = ct.btn2_text;
  }

  // 9. Footer
  if (data.footer) {
    const ft = data.footer;
    const fEmail = document.getElementById('footer-email');
    if (fEmail && ft.email) {
      fEmail.textContent = ft.email;
      fEmail.href = 'mailto:' + ft.email;
    }
    const fPhone = document.getElementById('footer-phone');
    if (fPhone && ft.phone) {
      fPhone.textContent = ft.phone;
      fPhone.href = 'tel:' + ft.phone;
    }
    const fCopy = document.querySelector('.footer-copyright, .footer-legal-copy');
    if (fCopy && ft.copyright) fCopy.textContent = ft.copyright;
  }

  // 10. Layout O'lchamlari (CSS Variables)
  if (data.layout) {
    const root = document.documentElement;
    if (data.layout.container_max_width) root.style.setProperty('--container-max-width', data.layout.container_max_width);
    if (data.layout.container_padding) root.style.setProperty('--container-padding', data.layout.container_padding);
    if (data.layout.section_spacing) root.style.setProperty('--section-spacing-y', data.layout.section_spacing);
    if (data.layout.nav_max_width) root.style.setProperty('--nav-max-width', data.layout.nav_max_width);
    if (data.layout.hero_content_max_width) root.style.setProperty('--hero-content-max-width', data.layout.hero_content_max_width);
    if (data.layout.stats_card_max_width) root.style.setProperty('--stats-card-max-width', data.layout.stats_card_max_width);
    if (data.layout.cta_card_max_width) root.style.setProperty('--cta-card-max-width', data.layout.cta_card_max_width);
    if (data.layout.card_border_radius) root.style.setProperty('--card-border-radius', data.layout.card_border_radius);
    if (data.layout.card_gap) root.style.setProperty('--card-gap', data.layout.card_gap);
  }
}

// Jonli sinxronizatsiya postMessage tinglovchisi
window.addEventListener('message', (event) => {
  if (!event.data) return;
  if (event.data.type === 'APPLY_CMS_SETTINGS' || event.data.type === 'APPLY_SETTINGS_LIVE') {
    applySiteSettings(event.data.settings);
  }
});

window.applySiteSettings = applySiteSettings;

// ================= MOBILE NAVIGATION DRAWER =================
function toggleMobileMenu() {
  const drawer = document.getElementById('mobileNavDrawer');
  const toggle = document.getElementById('mobileMenuToggle');
  if (!drawer || !toggle) return;
  const isOpen = drawer.classList.contains('active');
  if (isOpen) {
    closeMobileMenu();
  } else {
    drawer.classList.add('active');
    drawer.setAttribute('aria-hidden', 'false');
    toggle.classList.add('active');
    toggle.setAttribute('aria-expanded', 'true');
    document.body.classList.add('mobile-menu-open');
  }
}

function closeMobileMenu() {
  const drawer = document.getElementById('mobileNavDrawer');
  const toggle = document.getElementById('mobileMenuToggle');
  if (drawer) {
    drawer.classList.remove('active');
    drawer.setAttribute('aria-hidden', 'true');
  }
  if (toggle) {
    toggle.classList.remove('active');
    toggle.setAttribute('aria-expanded', 'false');
  }
  document.body.classList.remove('mobile-menu-open');
}
window.toggleMobileMenu = toggleMobileMenu;
window.closeMobileMenu = closeMobileMenu;

document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    closeMobileMenu();
  }
});

