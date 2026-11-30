# Devstart Bridge — Xavfsizlik Siyosati va Hodisalarni Boshqarish Rejasi (SECURITY.md)

Ushbu hujjat "Devstart Bridge" platformasining axborot xavfsizligi, ma'lumotlar maxfiyligi (Confidentiality), intellektual mulk himoyasi hamda xavfsizlik hodisalariga tezkor javob qaytarish (Incident Response) siyosatini belgilaydi.

---

## 1. Zaifliklar Haqida Xabar Berish (Vulnerability Disclosure Policy)

Agar platformada (vebsayt, mobil ilova yoki API serverda) xavfsizlik zaifligi yoki xatolik aniqlasangiz, iltimos uni ommaga oshkor qilmasdan (Responsible Disclosure printsipiga amal qilib) bizning xavfsizlik jamoamizga xabar bering:

- **Xavfsizlik bo'yicha mas'ul email**: `security@devstartbridge.uz` (yoki `startupbridge@gmail.com`)
- **Telegram Shoshilinch Aloqa**: `@devstart_security`
- **Javob berish vaqti (SLA)**: 12 soat ichida birinchi javob, 24 soat ichida bartaraf etish rejasini taqdim etish.

---

## 2. OWASP Top 10 Himoya Matritsasi

| OWASP Xavf Turi | Devstart Bridge Himoya Mexanizmi |
| :--- | :--- |
| **A01: Broken Access Control** | FastAPI `Depends(get_current_user)` orqali RBAC tekshiruvi. Har bir foydalanuvchi faqat o'ziga tegishli loyiha va shartnomalarni tahrirlay oladi (IDOR himoyasi). Admin panel uchun alohida rol tekshiruvi. |
| **A02: Cryptographic Failures** | Tranzitdagi barcha ma'lumotlar majburiy TLS 1.3 / HTTPS orqali uzatiladi. Parollar `Argon2id` / `bcrypt` (12 raund) bilan xeshlanadi. Shartnomalar va nozik ma'lumotlar saqlashda AES-256 bilan shifrlanadi. |
| **A03: Injection (SQL / NoSQL / Command)** | Barcha ma'lumotlar bazasi so'rovlari SQLAlchemy ORM parametrlashtirilgan so'rovlari orqali amalga oshiriladi. Hech qanday xom (raw) string konkatenatsiyasi qo'llanilmaydi. Pydantic v2 orqali barcha kirishlar qat'iy tekshiriladi. |
| **A04: Insecure Design** | Loyiha pasporti va shartnoma holatlari o'zgartirib bo'lmas holat mashinasi (State Machine) asosida ishlaydi. 2FA (TOTP) bilan himoyalangan admin boshqaruvi. |
| **A05: Security Misconfiguration** | Production rejimida barcha stack-trace'lar yashirilgan. Xavfsiz HTTP headerlari majburiy: `X-Frame-Options: SAMEORIGIN`, `X-Content-Type-Options: nosniff`, `Strict-Transport-Security (HSTS)`, `Referrer-Policy: strict-origin-when-cross-origin`. |
| **A06: Vulnerable Components** | Barcha Python kutubxonalari minimal versiyalar bilan cheklangan (`pip-audit` va `safety` doimiy skan qilinadi). Keraksiz paketlar o'chirilgan. |
| **A07: Identification and Auth Failures** | Qisqa muddatli JWT Access token (15 min) + aylanuvchi Refresh Token (7 kun). Brute-force hujumlariga qarshi 4 xonali SMS kodlar uchun cheklov (Rate Limiting: daqiqasiga 3 ta urinish). |
| **A08: Software and Data Integrity Failures** | Yuklanadigan barcha fayllar MIME-turi va hajmi bo'yicha qat'iy filtrlanadi (PDF, JPG, PNG). Ruxsat berilmagan skriptlar (`.php`, `.exe`, `.sh`) bloklanadi. |
| **A09: Security Logging and Monitoring** | `audit_logs` jadvali orqali har bir muhim amal (Login, Shartnoma imzolash, Rol o'zgartirish, Hisobni o'chirish) foydalanuvchi ID, IP-manzil va vaqt bilan o'chirilmas shaklda yoziladi. |
| **A10: Server-Side Request Forgery (SSRF)** | Tashqi URL so'rovlari (masalan, veb-sayt skaneri) faqat oq ro'yxatdagi domenlarga yo'naltiriladi; ichki `127.0.0.1`, `169.254.169.254` (cloud metadata) kabi IP'lar to'liq bloklangan. |

---

## 3. OWASP Mobile Top 10 & Google Play Siyosati

1. **M1: Insecure Data Storage**:
   - Tokenlar va maxfiy ma'lumotlar Flutter ilovasida oddiy faylda emas, Android `EncryptedSharedPreferences` (Keystore) va iOS `Keychain`da saqlanadi.
2. **M2: Insecure Communication**:
   - Barcha API so'rovlari `https://` protokoli orqali amalga oshiriladi. `android:usesCleartextTraffic="false"` (faqat xavfsiz kanallar).
3. **M3: Insecure Authentication**:
   - Biometrik autentifikatsiya va qisqa sessiya muddatlari.
4. **M4: Insufficient Input/Output Validation**:
   - Barcha inputlar mobil ilova darajasida ham, serverda ham ikki tomonlama validatsiyadan o'tadi.
5. **Google Play UGC Policy**:
   - Har bir nomzod profili va chat oynasida "Shikoyat qilish" (Report) va "Foydalanuvchini bloklash" (Block) imkoniyati mavjud.
6. **Google Play Data Safety (Account Deletion)**:
   - Ilovadagi `Sozlamalar -> Hisobni o'chirish` tugmasi orqali foydalanuvchi barcha ma'lumotlarini serverdan butunlay o'chirishi mumkin.

---

## 4. G'oya va Biznes Maxfiyligini Himoyalash (Anti-Theft Architecture)

- **Landing va Public API**:
  - Ommaviy ko'rinishdagi API faqat umumlashtirilgan ma'lumotlarni qaytaradi.
  - Startapning maxfiy texnik arxitekturasi va AI algoritmlari faqat server tomonida saqlanadi, mijozga (frontend/mobile) chiqarilmaydi.
- **Anti-Scraping & Bot Detection**:
  - Har bir IP manzil uchun so'rovlar chegaralangan (Rate Limiting).
  - Shubhali botlar avtomatik `429 Too Many Requests` bilan to'xtatiladi.
- **Maxfiy Shartnomalar**:
  - Loyiha asoschisi va mutaxassis o'rtasida tuziladigan shartnoma bandlari (NDA - Non-Disclosure Agreement) avtomatik tarzda raqamli kelishuv matniga kiritiladi.

---

## 5. Hodisalarni Boshqarish Rejasi (Incident Response Protocol)

Agar tizimga ruxsatsiz kirish yoki ma'lumotlar sizishi (Data Breach) aniqlansa, quyidagi ketma-ketlik amalga oshiriladi:

```mermaid
flowchart TD
    Step1[1. Hodisani Aniqlash & Izolyatsiya Qilish] --> Step2[2. Ta'sirlangan Server yoki Sessiyalarni To'xtatish]
    Step2 --> Step3[3. Barcha Maxfiy Kalitlarni Rotatsiya Qilish]
    Step3 --> Step4[4. Audit Loglarni Tahlil Qilish & Zaiflikni Yopish]
    Step4 --> Step5[5. Foydalanuvchilarni Ogohlantirish & Qayta Ishga Tushirish]
```

1. **Izolyatsiya**:
   - Hujum ostidagi server yoki konteyner tarmoq darajasida uziladi.
   - Barcha faol JWT sessiyalari bekor qilinadi (`SECRET_KEY` darhol yangilanadi).
2. **Kalitlarni yangilash**:
   - `JWT_SECRET_KEY`, ma'lumotlar bazasi parollari va tashqi API kalitlari darhol yangisiga almashtiriladi.
3. **Audit Tekshiruvi**:
   - `audit_logs` jadvali orqali buzib kiruvchining IP manzili, foydalanilgan endpoint va ta'sirlangan foydalanuvchilar aniqlanadi.
4. **Xabardor qilish**:
   - Agar shaxsiy ma'lumotlar daxlsizligiga xavf tug'ilgan bo'lsa, qonunchilik talablariga muvofiq ta'sirlangan foydalanuvchilarga rasmiy xat yuboriladi.

---

## 6. Maxfiy Kalitlar Siyosati (.env.example)

Hech qachon haqiqiy parollar va maxfiy kalitlar repozitoriyaga joylashtirilmaydi. Faqat `.env.example` namunaviy fayli beriladi.
Haqiqiy kalitlar faqat ishlab chiqarish (production) muhitining muhit o'zgaruvchilarida (Environment Variables) saqlanadi.
