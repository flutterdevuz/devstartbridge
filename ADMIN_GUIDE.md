# 🏛️ DevStartBridge: To'liq Funksional Admin Panel Yo'riqnomasi

Ushbu hujjat DevStartBridge platformasining to'liq boshqaruv paneli (Admin Panel) imkoniyatlari, ishga tushirish va test qilish yo'riqnomasini o'z ichiga oladi.

---

## 🔑 1. Boshqaruv Paneliga Kirish Ma'lumotlari

- **Admin Panel URL:** [http://127.0.0.1:8000/admin](http://127.0.0.1:8000/admin) (yoki `http://127.0.0.1:8000/admin.html`)
- **Bosh Super Admin Email:** `admin@devstart.uz`
- **Parol:** `AdminPass123!`
- **Demo Kirish:** Login modalidagi *"💡 Super Admin Demo Bilan To'ldirish"* tugmasi bitta bosishda ma'lumotlarni to'ldiradi.

---

## 🛡️ 2. Autentifikatsiya va RBAC Rollar Tizimi

Platformada 4 xil ma'muriy rol joriy etilgan:
1. **👑 Super Administrator (`SUPER_ADMIN`):** Barcha tizim modullariga cheksiz huquq (zaxira olish/tiklash, adminlarni tayinlash, CMS va bazani to'liq boshqarish).
2. **🛡️ Administrator (`ADMIN`):** Foydalanuvchilar, loyihalar, mutaxassislar va shartnomalarni boshqarish, ommaviy xabarnomalar yuborish.
3. **⚖️ Moderator (`MODERATOR`):** Kontentni tekshirish, loyihalarni tasdiqlash, foydalanuvchilar shikoyatlarini (UGC) ko'rib chiqish.
4. **🎧 Qo'llab-quvvatlash Operatori (`OPERATOR`):** Faqat ko'rish va ma'lumot qidirish (Read-only).

> **Xavfsizlik choralari:**
> - JWT Token bilan xavfsiz sessiya.
> - Parollar `bcrypt` orqali xeshlanadi.
> - **Brute-force himoyasi:** 5 marta ketma-ket xato parol kiritilsa, IP 15 daqiqaga cheklanadi.
> - Barcha amallar `audit_logs` jadvaliga (IP, foydalanuvchi, harakat, vaqt) yozib boriladi.

---

## 📊 3. Boshqaruv Bo'limlari

| Bo'lim | Tavsif & Imkoniyatlar |
|---|---|
| **📊 Boshqaruv Paneli** | Real-time KPI kartochkalari, 7 kunlik ro'yxatdan o'tish dinamikasi (interaktiv SVG bar chart), startap kategoriyalari ulushi, tezkor harakatlar (Quick Actions). |
| **👤 Foydalanuvchilar & RBAC** | Jonli qidiruv, rol va status filtrlari, sahifalash (Pagination), yangi admin qo'shish, rolni o'zgartirish, bloklash/faollashtirish, parol reset, ommaviy amallar (bulk actions). |
| **🚀 Startap Loyihalari** | Loyihalar ro'yxati, bosqichini o'zgartirish (Idea, MVP, Prototype, Scale), holatini o'zgartirish, o'chirish, CSV eksport. |
| **🧑‍💻 Mutaxassislar** | Nomzodlar kartochkasi va jadval ko'rinishi, portfolio/GitHub havolalari, ko'nikmalar, avatar yuklash, soatbay to'lov va rezyume ma'lumotlari. |
| **📜 Shartnomalar** | Tuzilgan raqamli shartnomalar, oylik maosh, ulush foizi (%) va holat indikatorlari. |
| **🤝 Hamkorlar** | IT Park, Venchur fondlar va akseleratorlar ro'yxati, tartib raqami va veb-sayt havolalari bilan CRUD. |
| **❓ FAQ Savollar** | 6 ta asosiy toifa bo'yicha savol-javoblar bazasi, tartiblash va saytda ko'rsatish/yashirish. |
| **📢 Bildirishnomalar** | Barcha foydalanuvchilarga yoki faqat ma'lum rolga (Founders/Specialists) ommaviy tizim xabarnomalarini yuborish (In-app Push). |
| **🛡️ Xavfsizlik & Audit** | Tizim xavfsizlik jurnali (Audit logs) va foydalanuvchilarning qoidabuzarliklar bo'yicha shikoyatlari (UGC Moderatsiya: Hal qilish / Rad etish). |
| **💾 Zaxira & Tizim** | Tizim holati (Baza hajmi, yozuvlar soni, server vaqti), **To'liq JSON Zaxirasini (Backup) yuklab olish** va **Qayta Tiklash (Restore)**. |
| **🎨 Saytni Tahrirlash (Live CMS)** | Asosiy veb-sayt dizaynini yonma-yon (Split-view) yoki to'liq ekranda jonli tahrirlash (matnlar, o'lchamlar, logolar, shriftlar). |

---

## 🎨 4. Qo'shimcha Qulayliklar
- **🌓 Dark / Light Mode:** Tungi va kunduzgi rejim o'rtasida bir zumda o'tish (sozlama brauzerda eslab qolinadi).
- **🌐 Ko'p tillilik (i18n):** O'zbekcha (🇺🇿), Ruscha (🇷🇺) va Inglizcha (🇬🇧) tillarga to'liq tarjima qilingan interfeys.
- **📱 Mobil Moslashuv:** Smartfon va planshetlarda to'liq ishlaydigan qulay yon menyu (Drawer).

---

## 🧪 5. Test Qilish Bo'yicha Ko'rsatmalar

1. **Brauzerda oching:** `http://127.0.0.1:8000/admin`
2. **Kirish:** Agar login oynasi chiqsa, *"💡 Super Admin Demo Bilan To'ldirish"* tugmasini bosing va *"Tizimga Kirish"*ni bosing.
3. **Foydalanuvchilar bo'limi:**
   - Qidiruv satriga biron ism yozing (masalan, `Bahodir` yoki `Sardor`).
   - `+ Yangi Foydalanuvchi` tugmasini bosib yangi moderator yoki operator yarating.
   - Har bir foydalanuvchi qatoridagi `🔑` (Parol reset) yoki `🚫` (Bloklash) tugmalarini tekshirib ko'ring.
   - Bir nechta foydalanuvchi checkboxlarini belgilab, ommaviy harakatlar (Bulk Actions) panelini sinang.
4. **Grafiklar va Tezkor Amallar:** Dashboarddagi dinamik grafiklarni va *"Zaxira Yuklash (Backup)"* tugmasini bosing — avtomatik `.json` fayli yuklab olinadi.
5. **Til va Rejim:** Yuqori o'ng burchakdagi til tanlagich (UZ/RU/EN) va `🌙/☀️` tugmasini bosib tungi/kunduzgi rejimni tekshiring.
