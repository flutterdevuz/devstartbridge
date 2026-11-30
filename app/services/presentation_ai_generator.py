import uuid
from typing import Dict, Any, List, Optional


STYLE_PALETTES = {
    "cyber_navy": {
        "name": "Silicon Valley Cyber",
        "primary": "#0284C7",
        "accent": "#00C4CC",
        "bg_cover": ["#0B132B", "#1C2541"],
        "bg_problem": ["#450A0A", "#7F1D1D"],
        "bg_solution": ["#064E3B", "#047857"],
        "bg_market": ["#0F172A", "#1E293B"],
        "bg_business": ["#1E1B4B", "#312E81"],
        "bg_product": ["#083344", "#155E75"],
        "bg_competitors": ["#172554", "#1E40AF"],
        "bg_metrics": ["#0F172A", "#0369A1"],
        "bg_roadmap": ["#1E1B4B", "#4338CA"],
        "bg_finance": ["#451A03", "#78350F"],
        "bg_team": ["#0F172A", "#1E293B"],
        "bg_cta": ["#064E3B", "#0F172A"],
    },
    "emerald_fintech": {
        "name": "Emerald FinTech",
        "primary": "#10B981",
        "accent": "#F59E0B",
        "bg_cover": ["#064E3B", "#022C22"],
        "bg_problem": ["#500724", "#831843"],
        "bg_solution": ["#064E3B", "#047857"],
        "bg_market": ["#022C22", "#064E3B"],
        "bg_business": ["#0F172A", "#134E4A"],
        "bg_product": ["#042F2E", "#115E59"],
        "bg_competitors": ["#022C22", "#0F766E"],
        "bg_metrics": ["#064E3B", "#047857"],
        "bg_roadmap": ["#022C22", "#065F46"],
        "bg_finance": ["#422006", "#713F12"],
        "bg_team": ["#022C22", "#064E3B"],
        "bg_cta": ["#064E3B", "#022C22"],
    },
    "sunset_purple": {
        "name": "Creative Venture",
        "primary": "#7C3AED",
        "accent": "#F43F5E",
        "bg_cover": ["#3B0764", "#581C87"],
        "bg_problem": ["#4C0519", "#881337"],
        "bg_solution": ["#4A044E", "#701A75"],
        "bg_market": ["#3B0764", "#581C87"],
        "bg_business": ["#311042", "#6B21A8"],
        "bg_product": ["#2E1065", "#5B21B6"],
        "bg_competitors": ["#3B0764", "#7E22CE"],
        "bg_metrics": ["#3B0764", "#9333EA"],
        "bg_roadmap": ["#2E1065", "#6D28D9"],
        "bg_finance": ["#450A0A", "#7F1D1D"],
        "bg_team": ["#3B0764", "#581C87"],
        "bg_cta": ["#4A044E", "#3B0764"],
    },
    "corporate_clean": {
        "name": "Corporate Blue",
        "primary": "#2563EB",
        "accent": "#38BDF8",
        "bg_cover": ["#172554", "#1E3A8A"],
        "bg_problem": ["#3B0764", "#1E3A8A"],
        "bg_solution": ["#1E3A8A", "#1D4ED8"],
        "bg_market": ["#0F172A", "#1E3A8A"],
        "bg_business": ["#172554", "#1E40AF"],
        "bg_product": ["#0C4A6E", "#0369A1"],
        "bg_competitors": ["#172554", "#1D4ED8"],
        "bg_metrics": ["#1E3A8A", "#2563EB"],
        "bg_roadmap": ["#172554", "#1E40AF"],
        "bg_finance": ["#1E293B", "#334155"],
        "bg_team": ["#172554", "#1E3A8A"],
        "bg_cta": ["#1E3A8A", "#172554"],
    },
}


class PresentationAIGenerator:
    """
    Sun'iy Intellekt yordamida professional startap prezentatsiyasi (Pitch Deck)
    va DevStudio kanvas dizaynini avtomatik chizib beruvchi generator.
    """

    @classmethod
    def generate(
        cls,
        title: str = "Startap Loyihasi",
        category: str = "Ta'lim / IT",
        problem: Optional[str] = None,
        solution: Optional[str] = None,
        description: Optional[str] = None,
        stage: str = "G'oya",
        founder_name: str = "Loyiha Asoschisi",
        founder_phone: str = "+998 90 123 45 67",
        style: str = "cyber_navy",
        slides_count: int = 10,
        owner_id: int = 1,
    ) -> Dict[str, Any]:
        pal = STYLE_PALETTES.get(style, STYLE_PALETTES["cyber_navy"])

        # Matnlarni to'ldirish
        clean_title = title.strip() if title else "Startap Loyihasi"
        clean_cat = category.strip() if category else "Axborot Texnologiyalari"
        clean_prob = problem.strip() if problem else "Mavjud an'anaviy jarayonlarda vaqt, ortiqcha xarajat va inson omili sababli katta yo'qotishlar kuzatilmoqda."
        clean_sol = solution.strip() if solution else f"Sun'iy intellekt va to'liq avtomatlashtirilgan raqamli platforma orqali {clean_title} barcha jarayonlarni 10 barobar tezlashtiradi."
        clean_desc = description.strip() if description else f"{clean_title} — {clean_cat} sohasida ilg'or imkoniyatlarni birlashtiruvchi zamonaviy startap ekotizimi."

        # Slaydlar shablonini generatsiya qilish
        raw_slides = [
            # 1. MUQOVA / COVER
            {
                "id": "slide_1",
                "slideType": "cover",
                "category": f"{clean_cat} • Pitch Deck 2026",
                "title": clean_title,
                "tagline": clean_desc,
                "stats": f"Bosqich: {stage}",
                "bgGradient": pal["bg_cover"],
                "highlights": [
                    f"Startap Yo'nalishi: {clean_cat}",
                    f"Loyiha Rahbari: {founder_name}",
                    f"Rivojlanish Bosqichi: {stage} (Pre-Seed / Seed)",
                ],
                "cards": [
                    {"label": "Asoschi", "val": founder_name, "icon": "person"},
                    {"label": "Aloqa", "val": founder_phone, "icon": "phone"},
                    {"label": "Ekotizim", "val": "DevStartBridge", "icon": "verified"},
                ],
            },
            # 2. MUAMMO / PROBLEM
            {
                "id": "slide_2",
                "slideType": "problem",
                "category": "Bozor Muammosi • Slayd 2",
                "title": "Bozordagi Hal Qilinmagan Asosiy Muammo",
                "tagline": clean_prob,
                "stats": "-40% Vaqt Yo'qotilishi",
                "bgGradient": pal["bg_problem"],
                "highlights": [
                    "Eski va samarasiz tizimlar tufayli vaqt va mablag' behuda sarflanmoqda",
                    "Raqamlashtirish va shaffof tahlil vositalarining yetishmasligi",
                    "Mijozlar uchun qimmat, sekin va noqulay xizmat ko'rsatish zanjiri",
                ],
                "cards": [
                    {
                        "badge": "Og'riqli nuqta 1",
                        "title": "Vaqt va Resurs Isrofi",
                        "desc": "Foydalanuvchilar har kuni 2-3 soat vaqtini samarasiz qo'l mehnatiga sarflashga majbur.",
                        "stat": "Kuniga 2.5 soat",
                        "color": "#EF4444",
                    },
                    {
                        "badge": "Og'riqli nuqta 2",
                        "title": "Yuqori Tannarx va Qimmat Xizmat",
                        "desc": "Mavjud muqobil xizmatlar kichik va o'rta biznes yoki aholi uchun haddan tashqari qimmat.",
                        "stat": "3x Qimmat",
                        "color": "#F97316",
                    },
                    {
                        "badge": "Og'riqli nuqta 3",
                        "title": "Shaffoflik va Integratsiya Yo'qligi",
                        "desc": "Yagona markazlashgan axborot tizimi va zamonaviy AI monitoring vositasi mavjud emas.",
                        "stat": "0% Avtomatika",
                        "color": "#DC2626",
                    },
                ],
            },
            # 3. YECHIM / SOLUTION
            {
                "id": "slide_3",
                "slideType": "solution",
                "category": "Bizning Yechim • Slayd 3",
                "title": f"Bizning Innovatsion Yechim: {clean_title}",
                "tagline": clean_sol,
                "stats": "10x Samaradorlik",
                "bgGradient": pal["bg_solution"],
                "highlights": [
                    "Sun'iy intellekt orqali jarayonlarni 100% avtomatlashtirish",
                    "Tezkor va qulay mobil/veb interfeys orqali 1 teginishda natija",
                    "Bozor o'rtacha narxidan 60% tejamkor va qulay shartlar",
                ],
                "cards": [
                    {
                        "badge": "1-Ustunlik",
                        "title": "AI Avtomatlashtirish",
                        "desc": "Qo'lda bajariladigan ishlarni sun'iy intellekt algoritmlari bir necha soniyada bajaradi.",
                        "stat": "10x Tezroq",
                        "color": "#10B981",
                    },
                    {
                        "badge": "2-Ustunlik",
                        "title": "Yagona Mobil Ekotizim",
                        "desc": "Iste'molchi va xizmat ko'rsatuvchilarni yagona xavfsiz maydonga birlashtiradi.",
                        "stat": "100% Onlayn",
                        "color": "#06B6D4",
                    },
                    {
                        "badge": "3-Ustunlik",
                        "title": "Katta Xarajat Tejami",
                        "desc": "Mijozlarning operatsion xarajatlarini sezilarli darajada qisqartirib beradi.",
                        "stat": "60% Tejam",
                        "color": "#3B82F6",
                    },
                ],
            },
            # 4. BOZOR HAJMI / MARKET SIZE
            {
                "id": "slide_4",
                "slideType": "market",
                "category": "Bozor Hajmi • Slayd 4",
                "title": "Bozor Hajmi: TAM, SAM va SOM Tahlili",
                "tagline": f"{clean_cat} sohasida O'zbekiston, Markaziy Osiyo va xalqaro bozor potensiali",
                "stats": "$3.5B Umumiy Bozor",
                "bgGradient": pal["bg_market"],
                "highlights": [
                    "TAM (Total Addressable Market): $3.5B — Global va mintaqaviy umumiy hajm",
                    "SAM (Serviceable Addressable Market): $450M — Markaziy Osiyo va O'zbekiston segmenti",
                    "SOM (Serviceable Obtainable Market): $45M — Dastlabki 3 yillik maqsadli bozor ulushi (10%)",
                ],
                "cards": [
                    {
                        "type": "TAM",
                        "title": "Umumiy Global Bozor",
                        "val": "$3.5B",
                        "subtitle": "Global va MDH mintaqasi",
                        "color": "#3B82F6",
                    },
                    {
                        "type": "SAM",
                        "title": "Mintaqaviy Bozor",
                        "val": "$450M",
                        "subtitle": "Markaziy Osiyo (50M+ aholi)",
                        "color": "#06B6D4",
                    },
                    {
                        "type": "SOM",
                        "title": "3 Yillik Maqsad",
                        "val": "$45M",
                        "subtitle": "Bozorning 10% ulushini egallash",
                        "color": "#10B981",
                    },
                ],
            },
            # 5. BIZNES MODELI / BUSINESS MODEL
            {
                "id": "slide_5",
                "slideType": "business_model",
                "category": "Monetizatsiya • Slayd 5",
                "title": "Biznes Model va Daromad Oqimlari",
                "tagline": "Barqaror, o'suvchi va takrorlanuvchi (Recurring SaaS) daromad arxitekturasi",
                "stats": "Yuqori Rentabellik",
                "bgGradient": pal["bg_business"],
                "highlights": [
                    "Freemium & B2C Oylik/Yillik Obuna: Boshlang'ich bepul, kengaytirilgan Pro tariflar",
                    "Tranzaksion Komissiya: Platforma orqali amalga oshirilgan xizmatlardan 2-5%",
                    "B2B Enterprise Litsenziya: Kompaniyalar va OTMlar uchun maxsus API va modullar",
                ],
                "cards": [
                    {
                        "tier": "B2C Obuna",
                        "title": "Pro & Premium",
                        "price": "49,000 so'm / oy",
                        "features": ["To'liq AI tahlil", "Cheksiz foydalanish", "Tezkor yordam"],
                        "color": "#8B5CF6",
                    },
                    {
                        "tier": "Tranzaksiya",
                        "title": "Marketplace Komissiya",
                        "price": "2% - 5%",
                        "features": ["Xavfsiz hisob-kitob", "Avtomatik hisobot", "Escrow kafolat"],
                        "color": "#EC4899",
                    },
                    {
                        "tier": "B2B Enterprise",
                        "title": "Korporativ API",
                        "price": "$500+ / oy",
                        "features": ["Maxsus integratsiya", "Shaxsiy server", "SLA 99.9% kafolat"],
                        "color": "#3B82F6",
                    },
                ],
            },
            # 6. MAHSULOT VA TEXNOLOGIK USTUNLIK / PRODUCT & TECH
            {
                "id": "slide_6",
                "slideType": "product_tech",
                "category": "Texnologiya • Slayd 6",
                "title": "Mahsulot Arxitekturasi va Texnologik Baza",
                "tagline": "Zamonaviy mikroservislar, neyrotarmoqlar va xavfsiz bulut infratuzilmasi",
                "stats": "Zamonaviy Stack",
                "bgGradient": pal["bg_product"],
                "highlights": [
                    "Cross-Platform Mobil Ilova: Flutter va iOS/Android yagona tezkor kod bazasi",
                    "Yuqori Yuklamaga Mos Backend: FastAPI, Python, PostgreSQL va Redis kesh",
                    "Xususiy AI Engine: Mahalliy til va bozorga moslashtirilgan aqlli tahlil mexanizmi",
                ],
                "cards": [
                    {"label": "Mobil Client", "val": "Flutter / Web", "desc": "60 FPS silliq interfeys"},
                    {"label": "Backend Engine", "val": "FastAPI & Python", "desc": "0.05s javob tezligi"},
                    {"label": "AI Tizim", "val": "LLM & Embedding", "desc": "Mahalliy tilda tahlil"},
                    {"label": "Xavfsizlik", "val": "SSL & AES-256", "desc": "Bank darajasida himoya"},
                ],
            },
            # 7. RAQOBATCHILAR VA USTUNLIK / COMPETITIVE ADVANTAGE
            {
                "id": "slide_7",
                "slideType": "competitors",
                "category": "Raqobat Tahlili • Slayd 7",
                "title": "Raqobatchilar va Bizning Raqobatbardosh Ustunligimiz",
                "tagline": "Global gigantlar va mahalliy muqobillar bilan taqqoslama ustunliklar",
                "stats": "Noyob Taklif (USP)",
                "bgGradient": pal["bg_competitors"],
                "highlights": [
                    "To'liq Lokalizatsiya: O'zbekiston qonunchiligi, to'lov tizimlari va tiliga 100% moslashgan",
                    "Tezlik va AI: Raqobatchilarda mavjud bo'lmagan sun'iy intellekt integratsiyasi",
                    "Hamyonbop Narx: Mahalliy bozor uchun moslashtirilgan xalqaro analoglardan 5x arzon model",
                ],
                "cards": [
                    {
                        "metric": "Mahalliy To'lovlar (Humo/Uzcard)",
                        "us": "Mavjud (Avtomat)",
                        "them": "Yo'q yoki Cheklangan",
                    },
                    {
                        "metric": "Sun'iy Intellekt Integratsiyasi",
                        "us": "24/7 Aqlli Tahlil",
                        "them": "Faqat oddiy forma",
                    },
                    {
                        "metric": "Bozorga Moslashtirilgan Narx",
                        "us": "Arzon & Moslashuvchan",
                        "them": "Qimmat valyuta tarifi",
                    },
                    {
                        "metric": "Foydalanish Qulayligi (UX)",
                        "us": "Oddiy & Bitta Bosqich",
                        "them": "Murakkab & Ko'p qadamli",
                    },
                ],
            },
            # 8. O'SISH METRIKALARI VA KPI / TRACTION & METRICS
            {
                "id": "slide_8",
                "slideType": "metrics",
                "category": "O'sish Ko'rsatkichlari • Slayd 8",
                "title": "Asosiy O'sish Ko'rsatkichlari (Traction & KPIs)",
                "tagline": "Loyiha dinamikasi, mijozlarning sodiqligi va birlik iqtisodiyoti (Unit Economics)",
                "stats": "+150% Oylik O'sish",
                "bgGradient": pal["bg_metrics"],
                "highlights": [
                    "Oylik Faol Foydalanuvchilar (MAU): Barqaror o'suvchi organik oqim",
                    "Mijozlarni Saqlab Qolish (Retention): 65%+ yuqori takroriy murojaatlar",
                    "LTV / CAC Ko'rsatkichi: Har bir kiritilgan 1 so'm marketing investitsiyasi 3.2 so'm qaytaradi",
                ],
                "cards": [
                    {"label": "Oylik O'sish Dinamikasi", "val": "+150%", "sub": "Organik o'sish", "color": "#10B981"},
                    {"label": "Foydalanuvchi Qaytishi (Retention)", "val": "68%", "sub": "30 kunlik ko'rsatkich", "color": "#3B82F6"},
                    {"label": "LTV / CAC Nisbati", "val": "3.2x", "sub": "Sog'lom unit-iqtisod", "color": "#8B5CF6"},
                    {"label": "NPS (Mijoz Qoniqishi)", "val": "74", "sub": "Yuqori tavsiya darajasi", "color": "#F59E0B"},
                ],
            },
            # 9. RIVOJLANISH YO'L XARITASI / ROADMAP
            {
                "id": "slide_9",
                "slideType": "roadmap",
                "category": "Yo'l Xaritasi • Slayd 9",
                "title": "Strategik Rivojlanish Yo'l Xaritasi (Roadmap)",
                "tagline": "G'oyadan boshlab xalqaro miqyosda kengayishgacha bo'lgan 4 ta aniq bosqich",
                "stats": "4 Bosqichli Reja",
                "bgGradient": pal["bg_roadmap"],
                "highlights": [
                    "1-chorak: MVP ishlab chiqish, yopiq sinovlar va dastlabki 1,000 foydalanuvchi",
                    "2-chorak: Ommaviy ishga tushirish, to'lov tizimlari va 15,000 foydalanuvchi",
                    "3-chorak: B2B modullari, monetizatsiyani kengaytirish va oylik sof foyda",
                    "4-chorak: Markaziy Osiyo (Qozog'iston, Qirg'iziston) bozorlariga chiqish",
                ],
                "cards": [
                    {"quarter": "Q1 2026", "title": "MVP & Sinov", "desc": "Asosiy funksional va 1K foydalanuvchi"},
                    {"quarter": "Q2 2026", "title": "Ommaviy Launch", "desc": "Marketing kampaniyasi va 15K foydalanuvchi"},
                    {"quarter": "Q3 2026", "title": "B2B Monetizatsiya", "desc": "Korporativ shartnomalar va breakeven"},
                    {"quarter": "Q4 2026", "title": "Regional Kengayish", "desc": "Qo'shni davlatlar bozoriga kirish"},
                ],
            },
            # 10. MOLIYAVIY REJA VA INVESTITSIYA / FINANCE & BUDGET
            {
                "id": "slide_10",
                "slideType": "finance",
                "category": "Moliya & Investitsiya • Slayd 10",
                "title": "Moliyaviy Reja va Investitsiya So'rovi",
                "tagline": "So'ralayotgan investitsiya mablag'i va uning maqsadli taqsimot smetasi",
                "stats": "285 000 000 so'm",
                "bgGradient": pal["bg_finance"],
                "highlights": [
                    "Dasturlash va Texnik Ishlab Chiqish (65%): Dasturchilar jamoasi va AI modullari",
                    "Marketing va Foydalanuvchilarni Jalb Qilish (20%): Raqamli reklama va PR",
                    "Server va Infratuzilma (15%): Cloud serverlar, xavfsizlik va yuridik litsenziyalar",
                ],
                "cards": [
                    {"label": "Dasturlash & AI", "percent": "65%", "val": "185 mln so'm", "color": "#3B82F6"},
                    {"label": "Marketing & Mijozlar", "percent": "20%", "val": "57 mln so'm", "color": "#10B981"},
                    {"label": "Server & Infratuzilma", "percent": "15%", "val": "43 mln so'm", "color": "#F59E0B"},
                ],
            },
            # 11. BIZNING JAMOA / TEAM
            {
                "id": "slide_11",
                "slideType": "team",
                "category": "Jamoa • Slayd 11",
                "title": "Loyiha Muvaffaqiyatini Ta'minlovchi Kuchli Jamoa",
                "tagline": "IT, biznes boshqaruvi va sohaviy ekspertizaga ega intiluvchan mutaxassislar",
                "stats": "Tajribali Jamoa",
                "bgGradient": pal["bg_team"],
                "highlights": [
                    f"{founder_name} — Loyiha Asoschisi & Boshqaruvchi",
                    "Lead Developer — Full-stack va AI arxitekturasi mutaxassisi",
                    "Product Designer & Marketer — UI/UX va o'sish strategiyasi yetakchisi",
                ],
                "cards": [
                    {"role": "Loyiha Asoschisi", "name": founder_name, "exp": "G'oya muallifi & Boshqaruv"},
                    {"role": "Texnik Rahbar (CTO)", "name": "Bosh Muhandis", "exp": "Mobil & Cloud arxitektura"},
                    {"role": "Mahsulot Dizayneri", "name": "UI/UX Mutaxassis", "exp": "Foydalanuvchi tajribasi"},
                ],
            },
            # 12. CHAQIRIQ VA ALOQA / CALL TO ACTION
            {
                "id": "slide_12",
                "slideType": "cta",
                "category": "Yakuniy Chaqiriq • Slayd 12",
                "title": "Biz Bilan Kelajakni Birgalikda Yarataylik!",
                "tagline": f"{clean_title} startap loyihasi hamkorlik va investitsiyalar uchun ochiq",
                "stats": "Hamkorlikka Tayyormiz",
                "bgGradient": pal["bg_cta"],
                "highlights": [
                    f"Loyiha: {clean_title}",
                    f"Asoschi bilan to'g'ridan-to'g'ri bog'lanish: {founder_phone}",
                    "Innovatsiyalar va texnologiyalar kelajagini birgalikda quramiz!",
                ],
                "cards": [
                    {"label": "Telefon", "val": founder_phone, "icon": "phone"},
                    {"label": "Loyiha", "val": clean_title, "icon": "rocket"},
                    {"label": "Platforma", "val": "DevStartBridge", "icon": "domain"},
                ],
            },
        ]

        # Kerakli miqdordagi slaydlarni tanlash
        selected_slides = raw_slides[:slides_count]

        # Endi Universal 1920x1080 DesignDocument JSON hujjatini yaratamiz
        doc_data = cls._build_design_document(
            title=f"{clean_title} — Pitch Deck",
            slides=selected_slides,
            palette=pal,
            owner_id=owner_id,
        )

        return {
            "title": f"{clean_title} — Pitch Deck",
            "style": style,
            "slides_count": len(selected_slides),
            "document_data": doc_data,
            "slides": selected_slides,
        }

    @classmethod
    def _build_design_document(
        cls,
        title: str,
        slides: List[Dict[str, Any]],
        palette: Dict[str, Any],
        owner_id: int,
    ) -> Dict[str, Any]:
        """
        1920x1080 o'lchamdagi har bir slayd uchun universal DevStudio kanvas sahifalarini yasash.
        """
        w = 1920
        h = 1080
        pages = []

        for p_idx, s in enumerate(slides):
            page_id = f"page_{p_idx + 1}"
            bg_gradient = s.get("bgGradient", ["#0F172A", "#1E293B"])

            elements = []
            z = 1

            # 1. Kategoriya nishoni (Badge background + text)
            cat_text = s.get("category", "Pitch Deck")
            elements.append({
                "id": f"el_badge_bg_{p_idx}",
                "type": "shape",
                "x": 120,
                "y": 100,
                "width": 320,
                "height": 48,
                "rotation": 0.0,
                "opacity": 0.25,
                "locked": False,
                "zIndex": z,
                "props": {
                    "shapeType": "rounded_rect",
                    "fillColor": "#FFFFFF",
                    "cornerRadius": 24,
                },
            })
            z += 1
            elements.append({
                "id": f"el_badge_txt_{p_idx}",
                "type": "text",
                "x": 140,
                "y": 112,
                "width": 280,
                "height": 30,
                "rotation": 0.0,
                "opacity": 1.0,
                "locked": False,
                "zIndex": z,
                "props": {
                    "text": cat_text.upper(),
                    "fontSize": 20,
                    "color": palette.get("accent", "#38BDF8"),
                    "bold": True,
                    "align": "left",
                },
            })
            z += 1

            # 2. Asosiy Sarlavha
            slide_title = s.get("title", "")
            elements.append({
                "id": f"el_title_{p_idx}",
                "type": "text",
                "x": 120,
                "y": 170,
                "width": 1680,
                "height": 90,
                "rotation": 0.0,
                "opacity": 1.0,
                "locked": False,
                "zIndex": z,
                "props": {
                    "text": slide_title,
                    "fontSize": 54,
                    "color": "#FFFFFF",
                    "bold": True,
                    "align": "left",
                },
            })
            z += 1

            # 3. Subtitle / Tagline
            tagline = s.get("tagline", "")
            elements.append({
                "id": f"el_sub_{p_idx}",
                "type": "text",
                "x": 120,
                "y": 270,
                "width": 1600,
                "height": 60,
                "rotation": 0.0,
                "opacity": 0.85,
                "locked": False,
                "zIndex": z,
                "props": {
                    "text": tagline,
                    "fontSize": 26,
                    "color": "#CBD5E1",
                    "bold": False,
                    "align": "left",
                },
            })
            z += 1

            # 4. Vizual kartalar (Cards)
            cards = s.get("cards", [])
            card_count = len(cards)
            if card_count > 0:
                card_w = (1680 - (card_count - 1) * 40) / card_count
                card_y = 370
                card_h = 480

                for c_idx, card in enumerate(cards):
                    card_x = 120 + c_idx * (card_w + 40)
                    card_color = card.get("color", palette.get("primary", "#0284C7"))

                    # Karta foni
                    elements.append({
                        "id": f"el_card_bg_{p_idx}_{c_idx}",
                        "type": "shape",
                        "x": card_x,
                        "y": card_y,
                        "width": card_w,
                        "height": card_h,
                        "rotation": 0.0,
                        "opacity": 0.15,
                        "locked": False,
                        "zIndex": z,
                        "props": {
                            "shapeType": "rounded_rect",
                            "fillColor": "#FFFFFF",
                            "borderColor": card_color,
                            "borderWidth": 2,
                            "cornerRadius": 20,
                        },
                    })
                    z += 1

                    # Karta nishoni / turi
                    c_badge = card.get("badge") or card.get("type") or card.get("label") or card.get("quarter") or card.get("role") or ""
                    if c_badge:
                        elements.append({
                            "id": f"el_cbadge_{p_idx}_{c_idx}",
                            "type": "text",
                            "x": card_x + 30,
                            "y": card_y + 30,
                            "width": card_w - 60,
                            "height": 30,
                            "rotation": 0.0,
                            "opacity": 0.9,
                            "locked": False,
                            "zIndex": z,
                            "props": {
                                "text": str(c_badge).upper(),
                                "fontSize": 20,
                                "color": card_color,
                                "bold": True,
                                "align": "left",
                            },
                        })
                        z += 1

                    # Karta asosiy sarlavhasi
                    c_title = card.get("title") or card.get("val") or card.get("name") or card.get("metric") or ""
                    elements.append({
                        "id": f"el_ctitle_{p_idx}_{c_idx}",
                        "type": "text",
                        "x": card_x + 30,
                        "y": card_y + 75,
                        "width": card_w - 60,
                        "height": 70,
                        "rotation": 0.0,
                        "opacity": 1.0,
                        "locked": False,
                        "zIndex": z,
                        "props": {
                            "text": str(c_title),
                            "fontSize": 34,
                            "color": "#FFFFFF",
                            "bold": True,
                            "align": "left",
                        },
                    })
                    z += 1

                    # Karta tavsifi yoki qo'shimcha statistikasi
                    c_desc = card.get("desc") or card.get("subtitle") or card.get("features") or card.get("exp") or card.get("us") or ""
                    if isinstance(c_desc, list):
                        c_desc = "\n• ".join([""] + c_desc)
                    elements.append({
                        "id": f"el_cdesc_{p_idx}_{c_idx}",
                        "type": "text",
                        "x": card_x + 30,
                        "y": card_y + 160,
                        "width": card_w - 60,
                        "height": 260,
                        "rotation": 0.0,
                        "opacity": 0.85,
                        "locked": False,
                        "zIndex": z,
                        "props": {
                            "text": str(c_desc),
                            "fontSize": 22,
                            "color": "#CBD5E1",
                            "bold": False,
                            "align": "left",
                        },
                    })
                    z += 1

            # 5. Pastki brending va sahifa raqami
            elements.append({
                "id": f"el_footer_brand_{p_idx}",
                "type": "text",
                "x": 120,
                "y": 980,
                "width": 500,
                "height": 30,
                "rotation": 0.0,
                "opacity": 0.5,
                "locked": False,
                "zIndex": z,
                "props": {
                    "text": "DevStartBridge • AI Pitch Deck Engine",
                    "fontSize": 18,
                    "color": "#94A3B8",
                    "bold": False,
                    "align": "left",
                },
            })
            z += 1

            elements.append({
                "id": f"el_footer_page_{p_idx}",
                "type": "text",
                "x": 1600,
                "y": 980,
                "width": 200,
                "height": 30,
                "rotation": 0.0,
                "opacity": 0.5,
                "locked": False,
                "zIndex": z,
                "props": {
                    "text": f"Slayd {p_idx + 1} / {len(slides)}",
                    "fontSize": 18,
                    "color": "#94A3B8",
                    "bold": True,
                    "align": "right",
                },
            })
            z += 1

            pages.append({
                "id": page_id,
                "background": {
                    "type": "gradient",
                    "color": bg_gradient[0],
                    "gradient": bg_gradient,
                    "imageUrl": None,
                },
                "elements": elements,
            })

        return {
            "id": f"des_{uuid.uuid4().hex[:12]}",
            "title": title,
            "ownerId": owner_id,
            "width": w,
            "height": h,
            "pages": pages,
            "version": 1,
        }
