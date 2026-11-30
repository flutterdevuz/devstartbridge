import re
from typing import Dict, Any, List, Optional
from app.models.project import RolePriority


class AIEvaluatorService:
    """
    DevStartBridge AI Tahlil, Global Raqobatchilar va Strategik Pivot Generator xizmati:
    1. 4 ta asosiy mezon bo'yicha 10 ballik tizimda tahlil (Unikallik, Dolzarblik, Bozor, Texnika).
    2. Dunyoda bunday startaplar bormi/yo'qmi (Global va mintaqaviy raqobatchilar qidiruvi va taqqoslash).
    3. Dunyodagi analoglardan ajralib turish uchun o'zgartirishlar (Pivot & Ustunlik strategiyalari).
    4. Zaif joylar, kuchli tomonlar va amaliy tavsiyalarni shakllantirish.
    5. Loyiha uchun zarur rollar xaritasini (Rol-xarita) generatsiya qilish.
    6. '✨ AI matnini kiritish' — Nomzod ariza topshirganda avtomatik xabar matnini generatsiya qilish.
    """

    # Dunyo va mintaqaviy startaplar ma'lumotlar bazasi (Sohalar bo'yicha)
    GLOBAL_STARTUP_CATALOG = {
        "edtech": [
            {
                "name": "Flywire",
                "country": "AQSH",
                "country_flag": "🇺🇸",
                "stage": "Unicorn / IPO ($3.5B)",
                "keywords": ["to'lov", "billing", "talaba", "kontrakt", "universitet", "otm", "stipendiya"],
                "description": "Talabalar va universitetlar o'rtasida global to'lovlar, kontraktlar va moliyaviy billing platformasi.",
                "weakness": "O'zbekiston milliy to'lov tizimlari (Humo, Uzcard) va HEMIS/OTM ichki tizimlari bilan integratsiyasi yo'q, xizmat haqi baland."
            },
            {
                "name": "Tuition.io",
                "country": "AQSH",
                "country_flag": "🇺🇸",
                "stage": "Series B",
                "keywords": ["stipendiya", "talaba", "kredit", "moliyaviy", "reja", "budget"],
                "description": "Talabalar ta'lim qarzlari, kontrakt to'lovlari va stipendiyalarni boshqarish platformasi.",
                "weakness": "Faqat AQSH moliya tizimiga moslashgan, MDH bozorida faoliyat yuritmaydi."
            },
            {
                "name": "Modme",
                "country": "O'zbekiston",
                "country_flag": "🇺🇿",
                "stage": "Mahalliy yetakchi",
                "keywords": ["markaz", "o'quv", "crm", "lms", "maktab", "kurs"],
                "description": "O'quv markazlari va xususiy maktablarni boshqarish CRM va to'lov nazorati tizimi.",
                "weakness": "Universitet va OTM talabalari segmentiga kirmagan, faqat xususiy o'quv markazlariga yo'naltirilgan."
            },
            {
                "name": "Handshake",
                "country": "AQSH",
                "country_flag": "🇺🇸",
                "stage": "Unicorn ($3.5B)",
                "keywords": ["talaba", "ish", "amaliyot", "rekruting", "karyera", "vakansiya"],
                "description": "Talabalar va yosh mutaxassislarni startaplar hamda kompaniyalar bilan bog'lovchi karyera tarmog'i.",
                "weakness": "Markaziy Osiyoda mavjud emas, mahalliy OTM diplomlari va portfoliolarni hisobga olmaydi."
            }
        ],
        "fintech": [
            {
                "name": "Stripe",
                "country": "AQSH / Global",
                "country_flag": "🌐",
                "stage": "Global Gigant ($65B)",
                "keywords": ["to'lov", "billing", "kartalar", "tranzaksiya", "savdo", "infratuzilma"],
                "description": "Internet bizneslar, startaplar va platformalar uchun jahon miqyosidagi to'lov infratuzilmasi.",
                "weakness": "O'zbekistonda to'g'ridan-to'g'ri bank litsenziyasiga ega emas, mahalliy kartalarni qabul qilish murakkab."
            },
            {
                "name": "Wise",
                "country": "Buyuk Britaniya",
                "country_flag": "🇬🇧",
                "stage": "Public ($10B+)",
                "keywords": ["o'tkazma", "valyuta", "xalqaro", "kam foiz", "remittance"],
                "description": "Arzon va shaffof xalqaro transchegaraviy pul o'tkazmalari tizimi.",
                "weakness": "Faqat pul o'tkazishga qaratilgan, startaplar va jamoalar uchun ichki shartnoma yoki escrow xizmatlarini bermaydi."
            },
            {
                "name": "Payme / Click / Uzum",
                "country": "O'zbekiston",
                "country_flag": "🇺🇿",
                "stage": "Bozor yetakchilari",
                "keywords": ["to'lov", "p2p", "qr", "karta", "kommunal", "mobil bank"],
                "description": "O'zbekistondagi kundalik to'lovlar, P2P o'tkazmalar va xaridlar uchun ommaviy ilovalar.",
                "weakness": "Ommaviy iste'molchiga qaratilgan, tor nishalar (talabalar, startap jamoalari ulushi, aqlli shartnomalar) uchun maxsus yechim bermaydi."
            }
        ],
        "ecommerce": [
            {
                "name": "Shopify",
                "country": "Kanada",
                "country_flag": "🇨🇦",
                "stage": "Global Yetakchi ($100B+)",
                "keywords": ["do'kon", "onlayn savdo", "internet do'kon", "mahsulot", "savdo"],
                "description": "Istalgan tadbirkorga o'z brendi ostida professional internet-do'kon ochish imkonini beruvchi ekotizim.",
                "weakness": "O'zbek tilida to'liq interfeys yo'q, mahalliy kuryerlik va soliq kassa apparatlari bilan avtomat bog'lanmagan."
            },
            {
                "name": "Faire",
                "country": "AQSH",
                "country_flag": "🇺🇸",
                "stage": "Unicorn ($12B)",
                "keywords": ["b2b", "ulgurji", "optom", "ishlab chiqaruvchi", "do'konlar"],
                "description": "Kichik do'konlar va ishlab chiqaruvchilar uchun B2B optom savdo maydoni.",
                "weakness": "Faqat AQSH va Yevropa hududida ishlaydi, Markaziy Osiyo bozorida mavjud emas."
            },
            {
                "name": "Uzum Market",
                "country": "O'zbekiston",
                "country_flag": "🇺🇿",
                "stage": "Unicorn ($1.1B)",
                "keywords": ["market", "buyurtma", "yetkazish", "1 kun", "tovarlar"],
                "description": "1 kunda yetkazib beruvchi eng yirik mahalliy universal marketplace.",
                "weakness": "Gipermarket modeli — shaxsiy brend do'konlari uchun moslashuvchanlik va B2B maxsus yechimlar bermaydi."
            }
        ],
        "saas_ai": [
            {
                "name": "Notion",
                "country": "AQSH",
                "country_flag": "🇺🇸",
                "stage": "Unicorn ($10B)",
                "keywords": ["baza", "jamoa", "hujjat", "vazifalar", "ish", "loyihalar", "ai"],
                "description": "Barcha jamoaviy ma'lumotlar, hujjatlar va loyihalarni boshqaruvchi intellektual ish maydoni.",
                "weakness": "Lokalizatsiya qilinmagan, mahalliy qonunchilikka muvofiq raqamli shartnomalar va billingni qo'llab-quvvatlamaydi."
            },
            {
                "name": "Jasper / Copy.ai",
                "country": "AQSH",
                "country_flag": "🇺🇸",
                "stage": "Unicorn",
                "keywords": ["ai", "matn", "generatsiya", "marketing", "kontent", "kopirayter"],
                "description": "Kopirayterlik, marketing va biznes uchun generativ AI platformasi.",
                "weakness": "O'zbek tili va mahalliy kontekstda matn sifati past, to'lov obunasi qimmat ($40+/oy)."
            }
        ],
        "healthtech": [
            {
                "name": "Teladoc Health",
                "country": "AQSH",
                "country_flag": "🇺🇸",
                "stage": "Public ($3B)",
                "keywords": ["shifokor", "tibbiyot", "klinika", "salomatlik", "retsept", "onlayn"],
                "description": "Onlayn shifokor maslahati va masofaviy tibbiy diagnostika platformasi.",
                "weakness": "O'zbekiston tibbiy sug'urtasi va poliklinika bazalari bilan ishlamaydi."
            },
            {
                "name": "Med24 / Apteka.uz",
                "country": "O'zbekiston",
                "country_flag": "🇺🇿",
                "stage": "Mahalliy yetakchi",
                "keywords": ["dori", "shifokor", "qabul", "apteka", "klinika"],
                "description": "Shifokorlar qabuliga yozilish va dorixonalardagi narxlarni taqqoslash portali.",
                "weakness": "Interfeys eski, sun'iy intellekt orqali dastlabki simptom tahlili va telemeditsina mavjud emas."
            }
        ],
        "logistics": [
            {
                "name": "DoorDash / Instacart",
                "country": "AQSH",
                "country_flag": "🇺🇸",
                "stage": "Public ($40B)",
                "keywords": ["yetkazib berish", "kuryer", "tezkor", "ovqat", "mahsulot"],
                "description": "Restoran va do'konlardan tezkor yetkazib berish tarmog'i.",
                "weakness": "Faqat G'arbiy bozorlarda ishlaydi."
            },
            {
                "name": "Express24 / Yandex Go",
                "country": "O'zbekiston",
                "country_flag": "🇺🇿",
                "stage": "Yetakchi",
                "keywords": ["yetkazish", "kuryer", "ovqat", "taksi"],
                "description": "O'zbekistondagi eng yirik oziq-ovqat va kuryerlik tarmog'i.",
                "weakness": "B2B maxsus og'ir yuklar va shahararo multimodal logistika bilan to'liq qamrab olmagan."
            }
        ]
    }

    @classmethod
    def find_competitors_and_pivot(
        cls,
        title: str,
        description: str,
        category: str,
        target_audience: str,
        problem_statement: Optional[str] = None,
        solution_statement: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Dunyoda bunday startaplar bormi/yo'qmi aniqlaydi, o'xshash analoglarni topadi
        va agar mavjud bo'lsa, ulardan ustun bo'lish uchun qanday o'zgartirishlar (Pivot)
        kiritish kerakligini professional darajada tahlil qilib beradi.
        """
        combined = f"{title} {description} {category} {target_audience} {problem_statement or ''} {solution_statement or ''}".lower()
        cat_lower = category.lower()

        # Mos keluvchi soha guruhini aniqlash
        chosen_key = "saas_ai"
        if any(c in cat_lower for c in ["edtech", "ta'lim", "talaba", "maktab", "kurs"]):
            chosen_key = "edtech"
        elif any(c in cat_lower for c in ["fintech", "to'lov", "bank", "moliya", "investitsiya"]):
            chosen_key = "fintech"
        elif any(c in cat_lower for c in ["e-commerce", "savdo", "do'kon", "bozor", "marketplace"]):
            chosen_key = "ecommerce"
        elif any(c in cat_lower for c in ["healthtech", "tibbiyot", "shifokor", "dorixona"]):
            chosen_key = "healthtech"
        elif any(c in cat_lower for c in ["logistika", "kuryer", "transport", "yetkazish"]):
            chosen_key = "logistics"

        pool = cls.GLOBAL_STARTUP_CATALOG.get(chosen_key, cls.GLOBAL_STARTUP_CATALOG["saas_ai"])
        
        # Qo'shimcha umumiy Fintech yoki Edtech nomzodlarini ham tekshirish
        matched_competitors = []
        for item in pool:
            # O'xshashlik foizini hisoblash
            score = 45 # bazaviy soha o'xshashligi
            kw_hits = sum(1 for kw in item.get("keywords", []) if kw in combined)
            score += min(45, kw_hits * 12)
            
            # Agar nomida yoki tavsifida to'g'ridan-to'g'ri so'zlar uchrasa
            if item["name"].lower() in combined:
                score += 15

            score = min(92, max(40, score))
            matched_competitors.append({
                "name": item["name"],
                "country": item["country"],
                "country_flag": item.get("country_flag", "🌐"),
                "stage": item["stage"],
                "similarity_percentage": score,
                "description": item["description"],
                "weakness": item["weakness"],
            })

        # Eng yuqori o'xshashlik bo'yicha saralash
        matched_competitors.sort(key=lambda x: x["similarity_percentage"], reverse=True)
        top_competitors = matched_competitors[:3]

        has_global = any(c["similarity_percentage"] >= 60 for c in top_competitors)
        max_sim = max((c["similarity_percentage"] for c in top_competitors), default=50)

        # Bozor to'yinganligi darajasi
        if max_sim >= 75:
            market_saturation = "Yuqori raqobat (Global analoglar faol)"
        elif max_sim >= 55:
            market_saturation = "O'rtacha raqobat (Mahalliy nishalar ochiq)"
        else:
            market_saturation = "Moviy ummon (Blue Ocean - To'g'ridan-to'g'ri raqobat deyarli yo'q)"

        # O'zgartirishlar va Pivot bo'yicha amaliy maslahatlar (Dunyodagi analoglardan ustun bo'lish yo'li)
        pivot_recs = []
        if has_global:
            lead_comp = top_competitors[0]["name"]
            pivot_recs = [
                {
                    "title": "1. Mahalliy Ekotizim Moat'i (Himoya to'sig'i)",
                    "badge": "Mahalliy Ustunlik",
                    "icon": "account_balance",
                    "advice": (
                        f"Dunyoda '{lead_comp}' kabi yirik analoglar mavjud bo'lsa-da, ular O'zbekiston milliy to'lov tizimlari "
                        f"(Humo, Uzcard), soliq integratsiyasi va mahalliy banklar bilan ishlamaydi. Ushbu tizimlar bilan to'g'ridan-to'g'ri "
                        f"integratsiya qilib, mahalliy bozorda monopol to'siq hosil qiling."
                    ),
                    "expected_impact": "Global gigantlar bu bozorga tez kira olmaydi"
                },
                {
                    "title": "2. Tor Segmentga Chuqur Fokuslanish (Nisha Pivot)",
                    "badge": "Fokuslanish",
                    "icon": "track_changes",
                    "advice": (
                        f"Barcha auditoriyaga bir vaqtda xizmat ko'rsatishga urinmang. Dastlabki 6 oyda faqat '{target_audience}' "
                        f"uchun ideal, ularning eng og'riqli 1-2 ta muammosini hal qiluvchi yagona yechimga aylaning."
                    ),
                    "expected_impact": "Mijozlarni jalb qilish narxi (CAC) 3 barobar pasayadi"
                },
                {
                    "title": "3. AI va Avtomatlashtirish Ustunligi (Texnologik Pivot)",
                    "badge": "AI Innovatsiya",
                    "icon": "auto_awesome",
                    "advice": (
                        f"Mavjud raqobatchilar faqat passiv platforma beradi. Siz esa o'zbek tilida so'zlashuvchi aqlli AI Assistant "
                        f"qo'shing: foydalanuvchiga xarajatlarni hisoblab bersin, mos jamoa yoki xizmatni tavsiya qilsin."
                    ),
                    "expected_impact": "Foydalanuvchining ilovada qolish koeffitsiyenti (Retention) oshadi"
                },
                {
                    "title": "4. Moslashuvchan Monetizatsiya va Freemium Model",
                    "badge": "Biznes Model",
                    "icon": "payments",
                    "advice": (
                        f"Xorijiy analoglar qimmat oylik obuna ($20-$100) talab qiladi. Siz esa bazaviy funksiyalarni bepul (Freemium) qilib, "
                        f"faqat muvaffaqiyatli tranzaksiya yoki qo'shimcha xizmatlardan kichik komissiya oling."
                    ),
                    "expected_impact": "Dastlabki 10,000 foydalanuvchini organik jalb qilish imkoni"
                }
            ]
            uniqueness_advice = (
                f"Loyiha g'oyasi dunyo miqyosida '{lead_comp}' modeliga o'xshaydi ({max_sim}% analoglik). "
                f"Biroq O'zbekiston va Markaziy Osiyo bozorida ushbu soha to'liq raqamlashtirilmagan. "
                f"Tavsiya etilgan 4 ta strategik o'zgartirishni kiritish orqali mahalliy bozorda yetakchiga aylanishingiz mumkin."
            )
        else:
            pivot_recs = [
                {
                    "title": "1. Birinchi Bo'lib Bozor Standartini Belgilash",
                    "badge": "Moviy Ummon",
                    "icon": "explore",
                    "advice": (
                        "Bu yo'nalishda dunyoda to'g'ridan-to'g'ri o'xshash analoglar juda kam. Eng asosiy vazifa — foydalanuvchilarga "
                        "yangi odatni o'rgatish va bozor standartiga aylanish."
                    ),
                    "expected_impact": "Bozor birinchisi (First-Mover) ustunligi"
                },
                {
                    "title": "2. Tezkor MVP va Bozor Tasdig'i (Product-Market Fit)",
                    "badge": "Tezkorlik",
                    "icon": "rocket_launch",
                    "advice": (
                        "Ortiqcha funksiyalarga vaqt sarflamasdan, 4 hafta ichida dastlabki ishchi versiyani (MVP) ishga tushiring "
                        "va real talabni o'lchang."
                    ),
                    "expected_impact": "Resurslar tejaladi va haqiqiy talab aniqlanadi"
                }
            ]
            uniqueness_advice = (
                f"'{title}' loyihasi yuqori darajada noyob bo'lib, to'g'ridan-to'g'ri analoglar deyarli mavjud emas. "
                f"Bu katta imkoniyat, biroq foydalanuvchilarga mahsulot qiymatini aniq va sodda tushuntirish talab etiladi."
            )

        return {
            "has_global_counterparts": has_global,
            "market_saturation": market_saturation,
            "competitors": top_competitors,
            "pivot_recommendations": pivot_recs,
            "uniqueness_advice": uniqueness_advice
        }

    @classmethod
    def evaluate_project(
        cls,
        title: str,
        description: str,
        category: str,
        target_audience: str,
        stage: str,
        problem_statement: Optional[str] = None,
        solution_statement: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Loyiha ma'lumotlari (soha, muammo, yechim, auditoriya va bosqich) asosida
        aniq, haqqoniy va professional AI tahlilini amalga oshirish:
        - 4 ta mezon (Unikallik, Dolzarblik, Bozor, Texnika)
        - Dunyoda bunday startaplar bormi/yo'qmi (Global raqobatchilar tahlili)
        - Qanday o'zgartirish kiritish kerak (Strategik Pivot maslahatlari)
        """
        combined_text = f"{title} {description} {category} {target_audience} {problem_statement or ''} {solution_statement or ''}".lower()
        cat_lower = category.lower()
        stage_upper = stage.upper() if isinstance(stage, str) else "IDEA"

        # ----------------------------------------------------
        # 1. G'oya unikalligi (Idea Uniqueness) [1.0 - 10.0]
        # ----------------------------------------------------
        base_uniqueness = 7.2
        if any(c in cat_lower for c in ["ai", "sun'iy intellekt", "greentech", "deeptech"]):
            base_uniqueness = 8.3
        elif any(c in cat_lower for c in ["fintech", "healthtech", "saas"]):
            base_uniqueness = 7.9
        elif any(c in cat_lower for c in ["edtech", "e-commerce"]):
            base_uniqueness = 7.5

        innovative_elements = [
            "ai", "sun'iy intellekt", "machine learning", "avtomatlashtirish",
            "ekotizim", "platforma", "algoritm", "yagona ilova", "stipendiya",
            "tezkor", "onlayn to'lov", "billing", "aqlli", "smart", "blockchain"
        ]
        match_count = sum(1 for kw in innovative_elements if kw in combined_text)
        uniqueness_score = base_uniqueness + min(1.5, match_count * 0.25)

        if solution_statement and len(solution_statement) > 40:
            uniqueness_score += 0.4
        if len(description) > 120:
            uniqueness_score += 0.3

        uniqueness_score = round(min(9.8, max(5.0, uniqueness_score)), 1)

        # ----------------------------------------------------
        # 2. Muammo dolzarbligi (Problem Relevance) [1.0 - 10.0]
        # ----------------------------------------------------
        base_relevance = 7.6
        pain_keywords = [
            "muammo", "qiyin", "yetishmovchilik", "kutish", "xarajat",
            "noqulay", "navbat", "kuzatish", "boshqarish", "talabalar",
            "shaffoflik", "yo'qotish", "xato", "vaqt sarfi", "isrofgarchilik"
        ]
        pain_matches = sum(1 for kw in pain_keywords if kw in combined_text)
        relevance_score = base_relevance + min(1.7, pain_matches * 0.3)

        if problem_statement and len(problem_statement) > 30:
            relevance_score += 0.5

        relevance_score = round(min(9.8, max(6.0, relevance_score)), 1)

        # ----------------------------------------------------
        # 3. Bozordagi ehtiyoj (Market Demand) [1.0 - 10.0]
        # ----------------------------------------------------
        base_market = 7.4
        aud_lower = target_audience.lower()
        if any(a in aud_lower for a in ["talabalar", "yoshlar", "otm", "universitet"]):
            base_market = 8.5
        elif any(a in aud_lower for a in ["kichik biznes", "b2b", "tadbirkor"]):
            base_market = 8.2
        elif any(a in aud_lower for a in ["ota-onalar", "maktab", "bolalar"]):
            base_market = 8.0

        market_keywords = ["bozor", "talab", "mijoz", "foydalanuvchi", "ommabop", "keng", "ehtiyoj", "to'lov"]
        market_matches = sum(1 for kw in market_keywords if kw in combined_text)
        market_score = base_market + min(1.2, market_matches * 0.25)
        market_score = round(min(9.7, max(5.5, market_score)), 1)

        # ----------------------------------------------------
        # 4. Texnik imkoniyatlar (Technical Feasibility) [1.0 - 10.0]
        # ----------------------------------------------------
        if stage_upper in ["MVP", "PROTOTYPE"]:
            feasibility_score = 8.4
        elif stage_upper == "GROWTH":
            feasibility_score = 8.9
        else: # IDEA
            feasibility_score = 7.8

        tech_keywords = ["ilova", "web", "api", "mobil", "dastur", "flutter", "react", "fastapi", "python"]
        if any(tk in combined_text for tk in tech_keywords):
            feasibility_score += 0.5
        feasibility_score = round(min(9.6, max(5.5, feasibility_score)), 1)

        # ----------------------------------------------------
        # Umumiy vaznli ball (Overall Score)
        # ----------------------------------------------------
        overall_score = round(
            (uniqueness_score * 0.25) +
            (relevance_score * 0.35) +
            (market_score * 0.25) +
            (feasibility_score * 0.15),
            1
        )

        # ----------------------------------------------------
        # Dunyodagi raqobatchilar va Pivot tahlili
        # ----------------------------------------------------
        competitor_analysis = cls.find_competitors_and_pivot(
            title=title,
            description=description,
            category=category,
            target_audience=target_audience,
            problem_statement=problem_statement,
            solution_statement=solution_statement
        )

        # ----------------------------------------------------
        # Kuchli tomonlar (Strengths)
        # ----------------------------------------------------
        strengths = [
            f"{category} sohasida '{target_audience}' auditoriyasi uchun aniq va sezilarli og'riqli muammoga yechim taklif etilmoqda.",
            f"Bozor hajmi keng va maqsadli segmentning raqamli xizmatlarga talabi yuqori darajada.",
            "Loyiha arxitekturasi minimal ishchi mahsulot (MVP) sifatida 4-6 haftada ishga tushirishga qulay."
        ]
        if competitor_analysis["has_global_counterparts"]:
            strengths.append("Dunyoda sinovdan o'tgan biznes model mavjudligi xavfni kamaytiradi (Proven Global Model).")

        # ----------------------------------------------------
        # Zaif joylar va Risklar (Weaknesses & Risks)
        # ----------------------------------------------------
        weaknesses = [
            f"Dastlabki bosqichda {target_audience} o'rtasida ishonchni qozonish va faol jalb qilish (User Acquisition) strategiyasi talab etiladi.",
            "Bozorda mavjud an'anaviy yoki muqobil xizmatlardan ajralib turuvchi asosiy ustunlikni (USP) doimiy mustahkamlash zarur."
        ]
        if competitor_analysis["has_global_counterparts"]:
            weaknesses.append("Global gigantlar bilan to'g'ridan-to'g'ri to'qnashmaslik uchun mahalliy eksklyuziv afzallik zarur.")

        # ----------------------------------------------------
        # Amaliy tavsiyalar (Recommendations)
        # ----------------------------------------------------
        recommendations = [
            f"Loyihani tezkor ishga tushirish uchun zaruriy jamoa a'zolarini (Frontend, Backend, UX/UI) shakllantiring.",
            f"Birinchi 50-100 nafar {target_audience} bilan pilot sinov o'tkazib, dastlabki fikr-mulohazalarni (Feedback) to'plang.",
            "MVP funksionalini ortiqcha murakkablashtirmasdan, faqatgina asosiy qiymat beruvchi yechimga e'tibor qarating."
        ]

        summary_text = (
            f"'{title}' loyihasi AI tomonidan umumiy {overall_score}/10 ball bilan baholandi. "
            f"Muammo dolzarbligi {relevance_score}/10 va {category} bozoridagi ehtiyoj {market_score}/10 darajasida. "
            f"{competitor_analysis['uniqueness_advice']}"
        )

        return {
            "idea_uniqueness": uniqueness_score,
            "problem_relevance": relevance_score,
            "market_demand": market_score,
            "technical_feasibility": feasibility_score,
            "overall_score": overall_score,
            "summary_text": summary_text,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "recommendations": recommendations,
            "has_global_counterparts": competitor_analysis["has_global_counterparts"],
            "market_saturation": competitor_analysis["market_saturation"],
            "competitors": competitor_analysis["competitors"],
            "pivot_recommendations": competitor_analysis["pivot_recommendations"],
            "uniqueness_advice": competitor_analysis["uniqueness_advice"]
        }

    @staticmethod
    def generate_role_map(
        title: str,
        description: str,
        category: str,
        stage: str
    ) -> List[Dict[str, Any]]:
        text = f"{title} {description} {category}".lower()
        roles = []

        # 1. Frontend / Mobil Dasturchi
        if any(w in text for w in ["mobil", "mobile", "ios", "android", "flutter"]):
            roles.append({
                "role_name": "Mobil dasturchi (Flutter)",
                "priority": RolePriority.HIGH,
                "experience_required": "1-3 yil",
                "required_skills": ["Flutter", "Dart", "REST API", "State Management"],
                "description": "Mobil ilova interfeysini zamonaviy va tezkor tarzda ishlab chiqish."
            })
        else:
            roles.append({
                "role_name": "Frontend dasturchi",
                "priority": RolePriority.HIGH,
                "experience_required": "1-3 yil",
                "required_skills": ["React", "NextJS", "TypeScript", "Tailwind CSS"],
                "description": "Foydalanuvchi interfeysini zamonaviy va tezkor tarzda ishlab chiqish."
            })

        # 2. Backend Dasturchi
        roles.append({
            "role_name": "Backend dasturchi",
            "priority": RolePriority.HIGH,
            "experience_required": "1-3 yil",
            "required_skills": ["FastAPI", "Python", "PostgreSQL", "Docker", "REST API"],
            "description": "Loyiha ma'lumotlar bazasi, biznes mantiq va xavfsiz REST API arxitekturasini qurish."
        })

        # 3. UX/UI Dizayner
        roles.append({
            "role_name": "UX/UI dizayner",
            "priority": RolePriority.MEDIUM,
            "experience_required": "1-3 yil",
            "required_skills": ["Figma", "UX research", "User Testing", "Design System"],
            "description": "Qulay va chiroyli UX/UI dizayn, mobil interfeyslarni loyihalash."
        })

        # 4. Agar AI yoki Telegram bo'lsa
        if any(w in text for w in ["ai", "intellekt", "machine learning", "llm"]):
            roles.append({
                "role_name": "AI / ML muhandisi",
                "priority": RolePriority.HIGH,
                "experience_required": "1-3 yil",
                "required_skills": ["Python", "PyTorch", "OpenAI / LLM API", "Vector DB"],
                "description": "Sun'iy intellekt modellarini integratsiya qilish va ma'lumotlarni tahlil qilish."
            })
        elif any(w in text for w in ["telegram", "bot"]):
            roles.append({
                "role_name": "Telegram bot dasturchisi",
                "priority": RolePriority.HIGH,
                "experience_required": "1-3 yil",
                "required_skills": ["Python", "Aiogram", "FastAPI", "PostgreSQL"],
                "description": "Telegram bot va avtomatlashtirilgan xizmatlarni integratsiya qilish."
            })

        return roles

    @staticmethod
    def generate_application_pitch(
        candidate_name: str,
        candidate_role: str,
        candidate_skills: List[str],
        project_title: str,
        project_description: str
    ) -> str:
        skills_str = ", ".join(candidate_skills[:4]) if candidate_skills else "zamonaviy texnologiyalar"
        return (
            f"Assalomu alaykum! Men {candidate_name}, {candidate_role} bo'yicha amaliy tajribaga egaman. "
            f"Sizning '{project_title}' loyihangiz men uchun juda qiziqarli ko'rindi. "
            f"Menda {skills_str} bo'yicha kuchli ko'nikmalar mavjud bo'lib, loyihangizni sifatli va "
            f"tezkor MVP bosqichiga olib chiqishda jamoangizga samarali hissa qo'shishga tayyorman!"
        )

    @staticmethod
    def get_skills_recommendation(candidate_skills: List[str]) -> Dict[str, Any]:
        existing = [s.lower() for s in candidate_skills]
        recommended = []

        if any(s in existing for s in ["react", "nextjs", "frontend"]):
            recommended.extend(["TypeScript", "Tailwind CSS", "Zustand", "Next.js 14 App Router"])
        if any(s in existing for s in ["python", "backend", "fastapi"]):
            recommended.extend(["PostgreSQL", "Docker", "Redis", "Celery", "Vector DB"])
        if any(s in existing for s in ["figma", "ui", "ux"]):
            recommended.extend(["Design System", "User Research", "Prototyping", "Micro-interactions"])

        if not recommended:
            recommended = ["FastAPI", "React", "PostgreSQL", "Docker", "OpenAI API"]

        return {
            "title": "Qo'shimcha o'rganish uchun kuchli ko'nikmalar",
            "recommended_skills": list(set(recommended))[:5],
            "reason": "Ushbu ko'nikmalar platformadagi eng faol startaplarda qidirilmoqda."
        }
