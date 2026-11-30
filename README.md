# 🚀 DevStartBridge (StartupBridge) — Yagona Birlashgan Backend API

**FastAPI** va **PostgreSQL** asosida yaratilgan **Veb-sayt** va **Mobil ilova** uchun **YAGONA**, markazlashgan va to'liq REST API platformasi.

> **Shior:** *"G'oyangiz tayyor. Endi jamoa kerak"*  
> Veb-sayt ham, mobil ilova ham bitta umumiy backend, bitta baza va bitta Swagger hujjatlari (`/docs`) orqali ishlaydi. Alohida yoki ajratilgan API yo'q — barcha ekranlar va funksiyalar yagona tizimga birlashtirilgan!

---

## 📸 Skrinshotlardagi Barcha Ekranlar (To'liq Yagona API)

### 1. Autentifikatsiya (Email & Telefon SMS OTP)
- **SMS OTP:** Telefon raqamini kiritish (`+998 91 234 57 89`) -> 4 xonali kod jo'natish -> tekshirish (`5555`).
- Xato kod kiritilganda: `✖ Kod noto'g'ri` (400 xatolik).
- To'g'ri kod kiritilganda: `✔ Muvaffaqiyatli` (200 holat va JWT Bearer token).
- Email va parol orqali kirish / ro'yxatdan o'tish ham to'liq qo'llab-quvvatlanadi.

### 2. Onboarding (Startapchi va Nomzod)
- **Rol tanlash:** `Startup egasiman` (`FOUNDER`) yoki `Jamoa qidiryapman` (`SPECIALIST`).
- **Startap Onboarding (EduPay):**
  - **1/3 — Startup haqida:** Nomi: `EduPay`, Tavsif, Kategoriya chipslari (`EdTech`, `FinTech`, `AI`, `SaaS`, `E-commerce`, `HealthTech`).
  - **2/3 — Auditoriya va bosqich:** Auditoriya chipslari (`Talabalar`, `Yoshlar`, `OTM'lar`, `Bank`), Bosqich slayderi (`G'oya`, `MVP`, `Prototip`, `O'sish`).
  - **3/3 — AI jamoani tuzadi:** 10 ballik 4 mezonli baholash (`8/10`, `8/10`, `3/10`, `7/10`), Rol-xarita (`+ Qo'shish` va `- Olib tashlash` imkoniyati bilan) va mos nomzodlar.
- **Mutaxassis Onboarding (Aziz):**
  - **1/3 — O'zingiz haqida:** Ism, Familiya, Kasbi, Tajriba (`1-3 yil`), Ish sharoiti (`Masofaviy`, `Ofisda`, `Gibrid`).
  - **2/3 — Ko'nikmalar:** Ko'nikmalar qidiruvi va teglari (`NextJS`, `SQLite`, `LLM`, `No-code`, `React`).
  - **3/3 — AI tahlil natijasi:** AI tavsiya matni va mos startaplar (`EduPay`, `FinTravel`).

### 3. Startuper Boshqaruv Paneli (Asoschi ekrani)
- **Asosiy (Home):** Startap kartochkasi (`EduPay`), bosqich slayderi (`G'oya` - `MVP` - `Prototip`), mavjud jamoa a'zolari (`Bahodir Yo'lchiyev` - CEO, `Baxtiyor E.` - Backend).
- **Qidirish:** Nomzodlar qidiruvi va filtr chipslari (`Barchasi`, `UX dizayner`, `Mobil dasturchi`, `Frontend`, `Backend`).
- **Kandidat Sahifasi:** `Sardor Ergashev` — `Product designer • 5+ yil`, ko'nikmalar, rezyume yuklab olish (`Aziz_Eshmatov_CV.pdf`) va `Murojaat qilish` tugmasi.

### 4. Candidate Paneli (Mutaxassis ekrani)
- **Vakansiyalar qidiruvi:** EduPay, FinTravel va boshqa ochiq o'rinlar (Kategoriya: `Barchasi`, `FinTech`, `EdTech`, `Health`), bo'sh bo'lganda `E'lonlar topilmadi` holati.
- **Vakansiya Sahifasi:** Muammo va Yechim bayoni, mavjud jamoa a'zolari, teglar va `Ariza yuborish` tugmasi.
- **✨ AI matnini kiritish:** Ariza topshirishda motivatsion xatni avtomatik shakllantiruvchi AI generatori.

### 5. Saqlanganlar (Bookmarks Ribbon)
- Nomzodlar va startap vakansiyalarini bitta tugma bilan saqlab qo'yish (`Bookmark toggle`).

### 6. Muloqot va Xabarlar (Chat & Messaging)
- **Kanallar:** `Jamoa` (guruh va jamoa chatlari) va `Takliflar` (shaxsiy takliflar va shartnomalar).
- **Guruh chati:** `EduPay guruhi` — a'zolar ro'yxati, tizim xabarlari, biriktirilgan fayllar (`Portfolio.pdf`), AI Assistant botning deadline eslatmalari.
- **📹 Videochat:** Har bir kanal uchun real vaqtda video-konferensiya xonasi havolasini generatsiya qilish.

### 7. Raqamli Smart Shartnomalar (Contracts)
- **Startap — Shartnoma to'ldirish ekrani:**
  - Tomonlar (Startap asoschisi va mutaxassis kandidat).
  - Vazifa va ish tartibi (Lavozim, Mas'uliyatlar, Masofaviy, Haftalik 20 soat, Boshlanish sanasi).
  - To'lov shartlari (Oylik miqdori `3 000 000 so'm`, Loyihadan ulush `12%`, Har oy 5-kuni to'lov).
- **✨ AI to'ldirish:** Lavozim va startap nomiga ko'ra shartnoma bandlarini avtomatik to'ldirish.
- **Tasdiqlash va Rad etish:** Mutaxassis shartnomani qabul qilganda (`ACCEPTED`), asoschiga avtomatik bildirishnoma yuboriladi.

### 8. Loyiha Resurslari va Fayllar (📁 Resurslar bo'limi)
- Toifalar bo'yicha filter: `Barchasi`, `Hujjat`, `Code`, `Figma fayllar`.
- Fayl yuklash va yuklab olish: `Portfolio.pdf`, `image1.jpg`, `ui-design.fig`.

### 9. Bildirgi va Xabarnomalar (Notifications — Yangilangan)
- `EduPay arizani qabul qildi!` (`↗` havola va ko'k faol nuqta `●`).
- `GamePlay shartnoma yubordi.` (`↗` havola va ko'k faol nuqta `●`).
- `Ro'yxatdan o'tganingiz bilan tabriklaymiz!` (o'qilgan holat).
- O'qilganlik holatini boshqarish (`PATCH /notifications/{id}/read`, `POST /notifications/mark-all-read`).

### 10. Profil va Sozlamalar (Profile & Settings)
- **Profil sahifasi:** Initsiallar avatari (`SE`), Ism: `Sardor Ergashev`, Kasb: `Frontend dasturchi • 1+ yil`.
- **Ko'nikmalar chipslari:** `No-code`, `HTML`, `SQLite`, `NextJS`, `ReactJS`, `Bun`, `npm`.
- **Tavsif (Bio):** 1 yildan ortiq tajriba, zamonaviy veb-ilovalar, UI/UX va Clean code tavsifi.
- **Rezyume:** Rezyumeni yuklab olish (`↓ Rezyume`).
- **Sozlamalar menyusi:**
  - 👤 `Shaxsiy ma'lumotlar` (Ism, Familiya, Kasbingiz, Tavsif, Tajriba chipslari, Ish shakli, `Saqlash ✔`).
  - 🖼️ `Avatar boshqaruvi` (`Yuklash` va `O'chirish`).
  - ❓ `FAQ` (Savol-javoblar).
  - 🚪 `Chiqish` (Logout).
  - 🗑️ `Hisobni o'chirish` (Delete account).

### 11. AI Yordamchi va Suhbatlar Tarixi (AI Companion & History)
- **Interaktiv AI Dialogi:** *"Salom! Men loyihangiz bo'yicha yordam beraman: jamoa tarkibi, launch muddati, match tahlili yoki statuslar izohini so'rang."*
- **Kunlik so'rovlar limiti:** Qolgan so'rovlar soni ko'rsatkichi (`5` ta bepul so'rov).
- **Tezkor taklif chipslari:** `Ko'nikmalarni tahlil qilish`, `Mos startaplar`, `Portfolio yaxshilash haqida tavsiyalar ketma-ketligi`.
- **Tarix (History):** Sanalar bo'yicha guruhlangan suhbatlar:
  - `Bugun`: *EduPay haqidagi nimadir*, *Portfolio yaxshilanishi*, *Ish topishga maslahat*.
  - `1-oktyabr`: *Boshqa noma'lum mavzu*, *Rivojlanish haqidagi suhbat bilan boshlash*.
  - `28-sentyabr`: *Rivojlanish haqidagi suhbat bilan boshlash*, *Boshqa noma'lum mavzu*.

### 12. Blog va Maqolalar (Blog & Articles)
- **Maqolalar tasmasi:**
  - Muallif: `Dr. Elena Rodriguez` (`Chief of Cardiology`), sana: `12.03.2026`.
  - Sarlavha: *Advancements in Minimally Invasive Cardiac Surgery and Patient Outcomes*.
  - Tavsif va texnologik illyustratsiya (kardiogramma).
- **Kontekst menyu amallari:**
  - 🔗 `Share` — Maqola havolasini ulashish.
  - ✏️ `Edit` — Maqolani tahrirlash.

### 13. Tizim, Aloqa Kontaktlari va FAQ
- Kontaktlar: `startupbridge@gmail.com`, `+998 91 234 56 78`.
- Ilovani yuklab olish havolalari (Google Play & App Store).
- Maxfiylik siyosati matni.
- 6 ta FAQ savollari va Ko'rgazmali jamoa.

---

## 🗂 Loyiha Tuzilmasi

```
devstart-bridge/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── endpoints/
│   │       │   ├── auth.py          # 🔑 Email/Parol, Telefon SMS OTP va Chiqish (Logout)
│   │       │   ├── onboarding.py    # 🧭 Startap & Mutaxassis Onboarding (Step 1, 2, 3)
│   │       │   ├── projects.py      # 🏢 Startaplar boshqaruvi, Home dashboard, Slayder
│   │       │   ├── vacancies.py     # 💼 Nomzodlar uchun vakansiyalar lentasi va ariza
│   │       │   ├── specialists.py   # 👥 Asoschi uchun nomzodlar qidiruvi va kandidat sahifasi
│   │       │   ├── bookmarks.py     # 🔖 Saqlanganlar (Bookmarks ribbon)
│   │       │   ├── chat.py          # 💬 Muloqot, Guruh chati, Biriktirilgan fayllar, Videochat
│   │       │   ├── contracts.py     # 📝 Raqamli shartnomalar #324123, ✨ AI to'ldirish, Tasdiqlash/Rad
│   │       │   ├── resources.py     # 📁 Loyiha resurslari (Hujjat, Code, Figma)
│   │       │   ├── notifications.py # 🔔 Bildirgi ekrani (EduPay, GamePlay, ko'k status bilan)
│   │       │   ├── profile.py       # 👤 Profil, initsiallar (SE), ko'nikmalar, Sozlamalar
│   │       │   ├── ai_assistant.py  # 🤖 AI Yordamchi dialogi, kunlik 5 ta limit, Tarix (Bugun, 1-okt)
│   │       │   ├── blog.py          # 📰 Blog maqolalari (Dr. Elena Rodriguez), Share va Edit
│   │       │   ├── ai_analysis.py   # ✨ AI matn kiritish, 10 ballik tahlil, ko'nikmalar tavsiyasi
│   │       │   ├── invitations.py   # ⚡ Tez taklif (Quick invite) va murojaatlar
│   │       │   ├── system.py        # ℹ️ Kontaktlar, ilovani yuklab olish, FAQ, statistika
│   │       │   └── users.py         # 👤 Foydalanuvchilar
│   │       └── api.py
│   ├── models/                      # SQLAlchemy modellari
│   │   ├── user.py                  # User & SpecialistProfile
│   │   ├── project.py               # Project & ProjectRole (Muammo/Yechim bilan)
│   │   ├── chat.py                  # ChatChannel & ChatMessage
│   │   ├── contract.py              # DigitalContract (#324123)
│   │   ├── resource.py              # ProjectResource
│   │   ├── notification.py          # Notification (subtitle va has_action bilan)
│   │   ├── ai_assistant.py          # AIAssistantSession & AIAssistantMessage
│   │   ├── blog.py                  # BlogPost
│   │   ├── bookmark.py              # Saqlanganlar (Bookmark)
│   │   ├── sms.py                   # SMS OTP kodlari
│   │   ├── evaluation.py            # AI 10 ballik tahlil
│   │   ├── invitation.py            # Takliflar va arizalar
│   │   ├── team.py                  # Showcase jamoa
│   │   └── faq.py                   # FAQ savollari
│   ├── schemas/                     # Pydantic v2 sxemalari
│   ├── services/                    # AI, SMS, Moslik va Xavfsizlik xizmatlari
│   ├── config.py
│   ├── database.py
│   └── main.py                      # FastAPI asosiy dasturi (62 ta endpoint)
├── web/                             # 🌐 Zamonaviy Landing Page (Web-sayt)
│   ├── index.html                   # HTML sahifa (Barcha bloklar, Slayder, Modallar)
│   ├── style.css                    # CSS dizayn va cheksiz animatsiyalar
│   └── app.js                       # Slayder, FAQ Accordion va Backend API integratsiyasi
├── seed_data.py                     # Skrinshotdagi barcha ma'lumotlarni bazaga kiritish
├── test_full_suite.py               # 🚀 Yagona tizimning barcha 17 ta to'liq avtotesti
├── run.py                           # Serverni ishga tushirish
├── requirements.txt
└── README.md
```

---

## 🚀 Ishga Tushirish (Venv orqali noldan ishga tushirish)

Loyiha arxivdan (zip) chiqarilganda yoki boshqa kompyuterga o'tkazilganda hech qanday qo'shimcha sozlashsiz darhol ishga tushadi:

```bash
# 1. Virtual muhit (venv) yaratish va faollashtirish:
python -m venv venv

# Windows uchun:
venv\Scripts\activate
# Mac / Linux uchun:
# source venv/bin/activate

# 2. Kerakli paketlarni o'rnatish:
pip install -r requirements.txt

# 3. Serverni ishga tushirish (Baza va jadvallar avtomatik yaratiladi):
python run.py
```

- **🌐 Interaktiv Veb-Sayt:** 👉 [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
- **⚙️ Admin Boshqaruv Paneli:** 👉 [http://127.0.0.1:8000/admin](http://127.0.0.1:8000/admin)
- **📖 Yagona Swagger UI Hujjatlari:** 👉 [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **📚 ReDoc Hujjatlari:** 👉 [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

### Avtomatlashgan To'liq Testlarni Tekshirish:
```bash
python test_full_suite.py
```
