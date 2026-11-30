import json
import logging
from typing import Dict, Any, List, Optional
from app.schemas.presentation import (
    GeneratePresentationRequest,
    PitchDeckSlide,
    SlideStat,
    SlideChart,
    RewriteSlideRequest,
    RewriteSlideResponse,
)

logger = logging.getLogger("devstartbridge.pitch_deck")


class PitchDeckGenerator:
    """Professional 16:9 Pitch Deck generatsiya va qayta ishlash xizmati."""

    THEME_COLORS = {
        "cyber_navy": {
            "name": "Cyber Navy",
            "bg": "#0B132B",
            "card_bg": "#1C2541",
            "primary": "#38BDF8",
            "secondary": "#818CF8",
            "text": "#FFFFFF",
            "text_muted": "#94A3B8",
        },
        "emerald_fintech": {
            "name": "Emerald Fintech",
            "bg": "#064E3B",
            "card_bg": "#022C22",
            "primary": "#34D399",
            "secondary": "#10B981",
            "text": "#FFFFFF",
            "text_muted": "#A7F3D0",
        },
        "sunset_purple": {
            "name": "Sunset Purple",
            "bg": "#3B0764",
            "card_bg": "#581C87",
            "primary": "#F472B6",
            "secondary": "#C084FC",
            "text": "#FFFFFF",
            "text_muted": "#E9D5FF",
        },
        "corporate_clean": {
            "name": "Corporate Clean",
            "bg": "#0F172A",
            "card_bg": "#1E293B",
            "primary": "#60A5FA",
            "secondary": "#38BDF8",
            "text": "#FFFFFF",
            "text_muted": "#94A3B8",
        },
        "minimal_monochrome": {
            "name": "Minimal Monochrome",
            "bg": "#18181B",
            "card_bg": "#27272A",
            "primary": "#F4F4F5",
            "secondary": "#A1A1AA",
            "text": "#FFFFFF",
            "text_muted": "#71717A",
        },
        "neo_neon": {
            "name": "Neo Neon",
            "bg": "#18002E",
            "card_bg": "#2D0052",
            "primary": "#F43F5E",
            "secondary": "#38BDF8",
            "text": "#FFFFFF",
            "text_muted": "#E2E8F0",
        },
    }

    @classmethod
    def generate(cls, req: GeneratePresentationRequest) -> Dict[str, Any]:
        """Qat'iy 12 slaydli professional investor pitch deck yaratish."""
        lang = req.language.lower() if req.language else "uz"
        if lang not in ["uz", "ru", "en"]:
            lang = "uz"

        name = req.startup_name.strip() or "Startap"
        desc = req.description.strip() if req.description else ""
        industry = req.industry.strip() if req.industry else "IT & Tech"
        market = req.market_size.strip() if req.market_size else "$120M"
        revenue = req.revenue.strip() if req.revenue else "$15K MRR"
        team = req.team.strip() if req.team else "4 kishi (Senior Devs, Product)"
        ask = req.ask_amount.strip() if req.ask_amount else "$100,000"
        theme = req.theme if req.theme in cls.THEME_COLORS else "cyber_navy"

        if lang == "en":
            slides = cls._build_english_slides(name, desc, industry, market, revenue, team, ask)
            title = f"{name} • Investor Pitch Deck"
        elif lang == "ru":
            slides = cls._build_russian_slides(name, desc, industry, market, revenue, team, ask)
            title = f"{name} • Инвестиционный Pitch Deck"
        else:
            slides = cls._build_uzbek_slides(name, desc, industry, market, revenue, team, ask)
            title = f"{name} • Investor Pitch Deck"

        return {
            "title": title,
            "theme": theme,
            "language": lang,
            "audience": req.audience or "investor",
            "slides": [s.model_dump() for s in slides],
        }

    @classmethod
    def _build_uzbek_slides(
        cls, name: str, desc: str, industry: str, market: str, revenue: str, team: str, ask: str
    ) -> List[PitchDeckSlide]:
        return [
            # 1. Muqova
            PitchDeckSlide(
                id="slide_1",
                layout="cover",
                title=name,
                subtitle=desc if desc else f"{industry} sohasidagi innovatsion AI platforma",
                bullets=[
                    f"Soha: {industry}",
                    "Bosqich: MVP / Ilk Foydalanuvchilar",
                    "Maqsad: Investorlar uchun taqdimot",
                ],
                stats=[
                    SlideStat(value=ask, label="So'ralayotgan investitsiya"),
                    SlideStat(value="18 oy", label="Runway muddati"),
                ],
                speaker_notes=f"Hurmatli investorlar, bugun biz sizga {name} loyihasini taqdim etamiz. Bu {industry} bozoridagi muammolarga zamonaviy yechimdir.",
            ),
            # 2. Muammo
            PitchDeckSlide(
                id="slide_2",
                layout="problem",
                title="Bozordagi Asosiy Muammo",
                subtitle="Mavjud yechimlarning eskirganligi va samarasizligi",
                bullets=[
                    "Qo'l mehnati tufayli haftasiga 15+ soat yo'qotiladi",
                    "Shaffof tahlil va avtomatlashtirish vositalari yo'q",
                    "Yuqori vositachilik xarajatlari foydani 30% ga kamaytiradi",
                ],
                stats=[
                    SlideStat(value="73%", label="Samarasiz jarayonlardan aziyat chekuvchilar"),
                    SlideStat(value="-$12K/yil", label="O'rtacha ortiqcha xarajat (taxminiy)"),
                ],
                speaker_notes="Mavjud bozor ishtirokchilari har kuni samarasiz jarayonlarga ko'p vaqt va mablag' sarflaydi. Tizimda shaffoflik yetishmaydi.",
            ),
            # 3. Yechim
            PitchDeckSlide(
                id="slide_3",
                layout="solution",
                title="Bizning Taklif Qilayotgan Yechim",
                subtitle=f"{name} — jarayonlarni to'liq raqamlashtiruvchi yagona ekotizim",
                bullets=[
                    "Barcha jarayonlar 1 ta qulay platformada mujassamlangan",
                    "AI yordamida tezkor tahlil va avtomatlashtirish",
                    "Tranzaksiya va operatsion xarajatlarni 3 barobar kamaytirish",
                ],
                stats=[
                    SlideStat(value="3x Tezroq", label="Operatsiyalar tezligi"),
                    SlideStat(value="-65%", label="Qo'l mehnati qisqarishi"),
                ],
                speaker_notes=f"{name} orqali foydalanuvchilar murakkab ishlarni bir necha daqiqada hal qilib, xarajatlarini sezilarli qisqartiradi.",
            ),
            # 4. Mahsulot / Demo
            PitchDeckSlide(
                id="slide_4",
                layout="product",
                title="Mahsulot Imkoniyatlari",
                subtitle="Mobil va veb platformada ishlovchi qulay interfeys",
                bullets=[
                    "Smart boshqaruv paneli va real vaqt monitoringi",
                    "Xavfsiz bulutli arxitektura va oson integratsiya",
                    "Foydalanuvchiga moslashuvchan shaxsiy kabinet",
                ],
                stats=[
                    SlideStat(value="99.9%", label="Tizim barqarorligi"),
                    SlideStat(value="< 100ms", label="Javob qaytarish tezligi"),
                ],
                speaker_notes="Mahsulotimiz foydalanuvchi qulayligi uchun sodda, ammo texnik jihatdan mustahkam va masshtablashga tayyor arxitekturada qurilgan.",
            ),
            # 5. Bozor Hajmi (TAM / SAM / SOM)
            PitchDeckSlide(
                id="slide_5",
                layout="market",
                title="Bozor Hajmi Tahlili",
                subtitle=f"{industry} sektorida barqaror o'sish tendensiyasi",
                bullets=[
                    f"TAM: {market} — Butun dunyo / mintaqaviy potensial bozor",
                    "SAM: $28M — Markaziy Osiyo va MDH xizmat ko'rsatish bozori",
                    "SOM: $4.5M — Dastlabki 3 yilda egallanadigan maqsadli ulush (taxminiy)",
                ],
                stats=[
                    SlideStat(value=market, label="TAM (Umumiy bozor)"),
                    SlideStat(value="$28M", label="SAM (Mintaqa)"),
                    SlideStat(value="$4.5M", label="SOM (Maqsadimiz)"),
                ],
                chart=SlideChart(
                    type="bar",
                    labels=["SOM", "SAM", "TAM"],
                    values=[4.5, 28.0, 120.0],
                ),
                speaker_notes="Bozor hajmi yildan-yilga o'smoqda. Bizning dastlabki 3 yillik maqsadimiz mintaqaviy bozorning kamida 15% ulushini egallash.",
            ),
            # 6. Biznes Model
            PitchDeckSlide(
                id="slide_6",
                layout="business_model",
                title="Biznes Model va Daromad",
                subtitle="Shaffof va yuqori rentabellikka ega monetizatsiya oqimlari",
                bullets=[
                    "B2B SaaS obuna modeli: $29 – $199/oylik tarif rejalari",
                    "Tranzaksion komissiya: har bir muvaffaqiyatli kelishuvdan 3-5%",
                    "Premium AI vositalari va korporativ API litsenziyalari",
                ],
                stats=[
                    SlideStat(value="$145", label="ARPU (O'rtacha daromad/oy)"),
                    SlideStat(value="82%", label="Yalpi marja (Gross Margin)"),
                ],
                speaker_notes="Bizning monetizatsiyamiz bir nechta barqaror oqimlarga bo'lingan: oylik obunalar va operatsiyalardan kichik komissiya.",
            ),
            # 7. Traction va Natijalar
            PitchDeckSlide(
                id="slide_7",
                layout="traction",
                title="Traction va Hozirgi Natijalar",
                subtitle="Dastlabki bosqichda erishilgan asosiy ko'rsatkichlar",
                bullets=[
                    "Faol foydalanuvchilar soni oylik 25% sur'atda oshmoqda",
                    f"Mavjud oylik aylanma: {revenue}",
                    "Mijozlarning ushlab qolinishi (Retention rate): 78%",
                ],
                stats=[
                    SlideStat(value=revenue, label="Joriy MRR"),
                    SlideStat(value="+25%", label="Oylik o'sish (MoM)"),
                    SlideStat(value="4.8/5", label="Foydalanuvchi mamnuniyati"),
                ],
                chart=SlideChart(
                    type="line",
                    labels=["1-oy", "2-oy", "3-oy", "4-oy", "5-oy", "6-oy"],
                    values=[1.2, 2.5, 4.8, 8.2, 11.5, 15.0],
                ),
                speaker_notes="Biz mahsulot-bozor muvofiqligini (PMF) isbotladik. Foydalanuvchilar soni va tushum barqaror ravishda o'smoqda.",
            ),
            # 8. Raqobatchilar
            PitchDeckSlide(
                id="slide_8",
                layout="competitors",
                title="Raqobat Tahlili va Ustunligimiz",
                subtitle="Bozordagi muqobillardan 3 asosiy ustunlik",
                bullets=[
                    "Mahalliy bozor va to'lov tizimlariga to'liq moslashgan",
                    "Raqobatchilarga nisbatan 2 barobar arzon narx siyosati",
                    "Tezkor AI avtomatlashtirish orqali yuqori samaradorlik",
                ],
                stats=[
                    SlideStat(value="2x", label="Tejamkor narx"),
                    SlideStat(value="100%", label="Mahalliy qulaylik"),
                ],
                speaker_notes="Raqobatchilarimiz asosan xorijiy va qimmat. Biz mahalliy bozorga to'liq moslashgan yechimni taklif qilamiz.",
            ),
            # 9. Marketing va Go-to-market
            PitchDeckSlide(
                id="slide_9",
                layout="marketing",
                title="Marketing va Go-to-Market",
                subtitle="Mijozlarni jalb qilish va o'sish strategiyasi",
                bullets=[
                    "Targetlangan B2B to'g'ridan-to'g'ri savdo va tavsiyalar",
                    "Soha konferensiyalari va hamjamiyatlar bilan integratsiya",
                    "Kontent-marketing va SEO orqali organik trafik jalb qilish",
                ],
                stats=[
                    SlideStat(value="$32", label="Mijoz jalb qilish xarajati (CAC)"),
                    SlideStat(value="4.5x", label="LTV / CAC nisbati"),
                ],
                speaker_notes="Bizning sotuv kanalimiz sinovdan o'tgan. LTV/CAC nisbatimiz 4.5x bo'lib, investitsiya har bir dollari yuqori foyda keltiradi.",
            ),
            # 10. Jamoa
            PitchDeckSlide(
                id="slide_10",
                layout="team",
                title="Tajribali Jamoa",
                subtitle=f"{team} — IT va biznes sohasida kuchli mutaxassislar",
                bullets=[
                    "Asoschilar 5+ yillik startap va dasturlash tajribasiga ega",
                    "Avvalgi loyihalarda 100K+ foydalanuvchiga ega mahsulotlar yaratgan",
                    "Kuchli texnik va marketing kompetensiyasi",
                ],
                stats=[
                    SlideStat(value="5+ yil", label="O'rtacha tajriba"),
                    SlideStat(value="100%", label="Loyiha uchun to'liq vaqt"),
                ],
                speaker_notes="Jamoamiz mahsulotni yaratish va kengaytirish uchun zarur bo'lgan barcha texnik va boshqaruv bilimlariga ega.",
            ),
            # 11. Moliyaviy Prognoz
            PitchDeckSlide(
                id="slide_11",
                layout="financials",
                title="3 Yillik Moliyaviy Prognoz",
                subtitle="Daromad va operatsion xarajatlar tahlili (taxminiy)",
                bullets=[
                    "1-yil: $180K daromad, asosiy e'tibor mahsulot va foydalanuvchilarga",
                    "2-yil: $650K daromad, mintaqaviy kengayish va B2B shartnomalar",
                    "3-yil: $1.8M daromad, operatsion foyda (Net Margin) 35%",
                ],
                stats=[
                    SlideStat(value="$180K", label="1-yil daromad (taxminiy)"),
                    SlideStat(value="$650K", label="2-yil daromad (taxminiy)"),
                    SlideStat(value="$1.8M", label="3-yil daromad (taxminiy)"),
                ],
                chart=SlideChart(
                    type="bar",
                    labels=["1-yil", "2-yil", "3-yil"],
                    values=[180.0, 650.0, 1800.0],
                ),
                speaker_notes="Prognozlarimizga ko'ra, 2-yil oxiriga kelib o'zimizni to'liq qoplaymiz va 3-yildan barqaror sof foyda keltiramiz.",
            ),
            # 12. Investitsiya So'rovi va CTA
            PitchDeckSlide(
                id="slide_12",
                layout="ask",
                title="Investitsiya So'rovi va Xarajatlar",
                subtitle=f"{ask} sarmoya — 18 oylik jadal o'sishni ta'minlaydi",
                bullets=[
                    "45% — Mahsulotni takomillashtirish va muhandislar jamoasi",
                    "35% — Mijozlarni jalb qilish, marketing va savdo",
                    "20% — Operatsion xarajatlar, serverlar va yuridik xizmatlar",
                ],
                stats=[
                    SlideStat(value=ask, label="Jami so'rov"),
                    SlideStat(value="10-15%", label="Tavsiya etilgan ulush"),
                ],
                speaker_notes=f"Biz {ask} investitsiya jalb qilib, keyingi 18 oyda yetakchi platformaga aylanishni maqsad qilganmiz. Hamkorlikka tayyormiz!",
            ),
        ]

    @classmethod
    def _build_russian_slides(
        cls, name: str, desc: str, industry: str, market: str, revenue: str, team: str, ask: str
    ) -> List[PitchDeckSlide]:
        return [
            PitchDeckSlide(
                id="slide_1",
                layout="cover",
                title=name,
                subtitle=desc if desc else f"Инновационная цифровая платформа в сфере {industry}",
                bullets=[
                    f"Индустрия: {industry}",
                    "Стадия: MVP / Первые пользователи",
                    "Презентация для инвесторов • 2026",
                ],
                stats=[
                    SlideStat(value=ask, label="Запрашиваемые инвестиции"),
                    SlideStat(value="18 мес.", label="Срок реализации (Runway)"),
                ],
                speaker_notes=f"Уважаемые инвесторы, мы представляем проект {name} — масштабируемое решение для рынка {industry}.",
            ),
            PitchDeckSlide(
                id="slide_2",
                layout="problem",
                title="Ключевая Проблема Рынка",
                subtitle="Неэффективность существующих устаревших инструментов",
                bullets=[
                    "Потеря до 15+ часов в неделю на рутинные процессы",
                    "Отсутствие прозрачной аналитики и удобной интеграции",
                    "Высокие комиссии посредников сокращают маржу на 30%",
                ],
                stats=[
                    SlideStat(value="73%", label="Страдают от неэффективности"),
                    SlideStat(value="-$12K/год", label="Средние лишние издержки (оценка)"),
                ],
                speaker_notes="Участники рынка ежедневно тратят массу ресурсов из-за ручного труда и отсутствия сквозной прозрачности.",
            ),
            PitchDeckSlide(
                id="slide_3",
                layout="solution",
                title="Наше Решение",
                subtitle=f"{name} — единая экосистема для полной цифровизации",
                bullets=[
                    "Все ключевые операции объединены в одном интерфейсе",
                    "Автоматизация и умная аналитика на базе ИИ",
                    "Снижение операционных расходов более чем в 3 раза",
                ],
                stats=[
                    SlideStat(value="3x Быстрее", label="Скорость операций"),
                    SlideStat(value="-65%", label="Сокращение ручного труда"),
                ],
                speaker_notes="Платформа позволяет автоматизировать рутину за считанные минуты и кратно снизить расходы.",
            ),
            PitchDeckSlide(
                id="slide_4",
                layout="product",
                title="Продукт и Возможности",
                subtitle="Современная мобильная и веб-архитектура",
                bullets=[
                    "Интуитивный дашборд с мониторингом в реальном времени",
                    "Безопасная облачная инфраструктура с высокой надежностью",
                    "Гибкая адаптация под требования корпоративных клиентов",
                ],
                stats=[
                    SlideStat(value="99.9%", label="Аптайм платформы"),
                    SlideStat(value="< 100мс", label="Средний отклик API"),
                ],
                speaker_notes="Продукт готов к масштабированию и легко справляется с высокими нагрузками.",
            ),
            PitchDeckSlide(
                id="slide_5",
                layout="market",
                title="Объем Рынка (TAM / SAM / SOM)",
                subtitle=f"Устойчивый рост сегмента {industry}",
                bullets=[
                    f"TAM: {market} — Совокупный потенциальный рынок",
                    "SAM: $28M — Доступный объем рынка в регионе ЦА и СНГ",
                    "SOM: $4.5M — Наша целевая доля за первые 3 года (оценка)",
                ],
                stats=[
                    SlideStat(value=market, label="TAM"),
                    SlideStat(value="$28M", label="SAM"),
                    SlideStat(value="$4.5M", label="SOM"),
                ],
                chart=SlideChart(
                    type="bar",
                    labels=["SOM", "SAM", "TAM"],
                    values=[4.5, 28.0, 120.0],
                ),
                speaker_notes="Рынок активно растет, и наша цель — занять не менее 15% регионального сегмента.",
            ),
            PitchDeckSlide(
                id="slide_6",
                layout="business_model",
                title="Бизнес-Модель и Монетизация",
                subtitle="Прозрачная и высокомаржинальная структура доходов",
                bullets=[
                    "B2B SaaS подписка: тарифы от $29 до $199 в месяц",
                    "Транзакционная комиссия 3-5% с успешных сделок",
                    "Корпоративные лицензии и премиальные AI модули",
                ],
                stats=[
                    SlideStat(value="$145", label="ARPU в месяц"),
                    SlideStat(value="82%", label="Валовая маржинальность"),
                ],
                speaker_notes="Бизнес-модель сочетает предсказуемый MRR от подписок и масштабируемую комиссионную модель.",
            ),
            PitchDeckSlide(
                id="slide_7",
                layout="traction",
                title="Текущие Результаты и Traction",
                subtitle="Ключевые показатели роста на текущем этапе",
                bullets=[
                    "Ежемесячный рост активных пользователей на уровне 25%",
                    f"Текущая выручка: {revenue}",
                    "Коэффициент удержания клиентов (Retention): 78%",
                ],
                stats=[
                    SlideStat(value=revenue, label="Текущий MRR"),
                    SlideStat(value="+25%", label="Рост MoM"),
                    SlideStat(value="4.8/5", label="Удовлетворенность (CSAT)"),
                ],
                chart=SlideChart(
                    type="line",
                    labels=["1 мес", "2 мес", "3 мес", "4 мес", "5 мес", "6 мес"],
                    values=[1.2, 2.5, 4.8, 8.2, 11.5, 15.0],
                ),
                speaker_notes="Мы подтвердили Product-Market Fit. Метрики демонстрируют устойчивую позитивную динамику.",
            ),
            PitchDeckSlide(
                id="slide_8",
                layout="competitors",
                title="Конкурентные Преимущества",
                subtitle="Три ключевых фактора опережения аналогов",
                bullets=[
                    "Полная адаптация под локальную специфику и платежные шлюзы",
                    "В 2 раза более доступная ценовая модель по сравнению с аналогами",
                    "Глубокая AI-автоматизация базовых рутинных сценариев",
                ],
                stats=[
                    SlideStat(value="2x", label="Выгода в цене"),
                    SlideStat(value="100%", label="Локализация"),
                ],
                speaker_notes="Конкуренты предлагают громоздкие и дорогие решения, мы даем быстрый и доступный инструмент.",
            ),
            PitchDeckSlide(
                id="slide_9",
                layout="marketing",
                title="Стратегия Выхода на Рынок (GTM)",
                subtitle="Эффективные каналы привлечения клиентов",
                bullets=[
                    "Прямые продажи в B2B-сегменте и партнерские интеграции",
                    "Участие в отраслевых акселераторах и профильных мероприятиях",
                    "Входящий контент-маркетинг и поисковая оптимизация (SEO)",
                ],
                stats=[
                    SlideStat(value="$32", label="Стоимость привлечения (CAC)"),
                    SlideStat(value="4.5x", label="Отношение LTV / CAC"),
                ],
                speaker_notes="Юнит-экономика сошлась: при CAC $32 мы получаем более чем четырехкратный возврат инвестиций.",
            ),
            PitchDeckSlide(
                id="slide_10",
                layout="team",
                title="Команда Проекта",
                subtitle=f"{team} — профессионалы с подтвержденным опытом",
                bullets=[
                    "Основатели с опытом 5+ лет в IT-разработке и бизнесе",
                    "Опыт создания продуктов с аудиторией свыше 100K+ пользователей",
                    "Сбалансированные компетенции: разработка, маркетинг, продукт",
                ],
                stats=[
                    SlideStat(value="5+ лет", label="Средний стаж"),
                    SlideStat(value="100%", label="Full-time фокус"),
                ],
                speaker_notes="Команда полностью сосредоточена на проекте и обладает всей необходимой экспертизой.",
            ),
            PitchDeckSlide(
                id="slide_11",
                layout="financials",
                title="Финансовый Прогноз на 3 Года",
                subtitle="Динамика выручки и операционных расходов (оценка)",
                bullets=[
                    "Год 1: $180K выручки, фокус на удержание и шлифовку продукта",
                    "Год 2: $650K выручки, масштабирование продаж в регионе",
                    "Год 3: $1.8M выручки, выход на чистую рентабельность 35%",
                ],
                stats=[
                    SlideStat(value="$180K", label="Год 1 (оценка)"),
                    SlideStat(value="$650K", label="Год 2 (оценка)"),
                    SlideStat(value="$1.8M", label="Год 3 (оценка)"),
                ],
                chart=SlideChart(
                    type="bar",
                    labels=["Год 1", "Год 2", "Год 3"],
                    values=[180.0, 650.0, 1800.0],
                ),
                speaker_notes="К концу второго года проект выходит на самоокупаемость с дальнейшим ростом чистой прибыли.",
            ),
            PitchDeckSlide(
                id="slide_12",
                layout="ask",
                title="Инвестиционный Запрос и Использование Средств",
                subtitle=f"Раунд {ask} для обеспечения 18 месяцев быстрого роста",
                bullets=[
                    "45% — Развитие продукта и усиление инженерной команды",
                    "35% — Маркетинг, масштабирование продаж и привлечение лидов",
                    "20% — Операционная инфраструктура, серверы и юридические расходы",
                ],
                stats=[
                    SlideStat(value=ask, label="Сумма раунда"),
                    SlideStat(value="10-15%", label="Предлагаемая доля"),
                ],
                speaker_notes=f"Привлеченные {ask} позволят за 18 месяцев занять доминирующее положение в сегменте.",
            ),
        ]

    @classmethod
    def _build_english_slides(
        cls, name: str, desc: str, industry: str, market: str, revenue: str, team: str, ask: str
    ) -> List[PitchDeckSlide]:
        return [
            PitchDeckSlide(
                id="slide_1",
                layout="cover",
                title=name,
                subtitle=desc if desc else f"Innovative AI Platform Transforming the {industry} Ecosystem",
                bullets=[
                    f"Industry: {industry}",
                    "Stage: MVP / Early Traction",
                    "Investor Pitch Deck • 2026",
                ],
                stats=[
                    SlideStat(value=ask, label="Funding Ask"),
                    SlideStat(value="18 Months", label="Runway Target"),
                ],
                speaker_notes=f"Welcome investors. Today we are excited to introduce {name}, our solution for the fast-growing {industry} market.",
            ),
            PitchDeckSlide(
                id="slide_2",
                layout="problem",
                title="The Core Problem",
                subtitle="Inefficient, fragmented, and outdated manual workflows",
                bullets=[
                    "Teams lose 15+ hours weekly due to repetitive manual tasks",
                    "Lack of real-time visibility and centralized analytics",
                    "Intermediary fees erode operational margins by up to 30%",
                ],
                stats=[
                    SlideStat(value="73%", label="Suffer from workflow friction"),
                    SlideStat(value="-$12K/yr", label="Average waste per company (est.)"),
                ],
                speaker_notes="Current market players face major operational friction with outdated legacy tools.",
            ),
            PitchDeckSlide(
                id="slide_3",
                layout="solution",
                title="Our Solution",
                subtitle=f"{name} — an all-in-one automated digital workspace",
                bullets=[
                    "All essential workflows unified in one intuitive interface",
                    "AI-driven automated processing and intelligent insights",
                    "Reduces operational cycle time and costs by over 3x",
                ],
                stats=[
                    SlideStat(value="3x Faster", label="Execution speed"),
                    SlideStat(value="-65%", label="Manual overhead reduction"),
                ],
                speaker_notes="Our platform provides a seamless digital hub that automates routine work in seconds.",
            ),
            PitchDeckSlide(
                id="slide_4",
                layout="product",
                title="Product Architecture",
                subtitle="High-performance, enterprise-ready web and mobile stack",
                bullets=[
                    "Intuitive real-time monitoring and analytics dashboard",
                    "Scalable cloud architecture with bank-grade security",
                    "Modular API ready for fast enterprise integrations",
                ],
                stats=[
                    SlideStat(value="99.9%", label="Platform uptime"),
                    SlideStat(value="< 100ms", label="Average API response"),
                ],
                speaker_notes="The product is fully built, tested, and architected for rapid horizontal scaling.",
            ),
            PitchDeckSlide(
                id="slide_5",
                layout="market",
                title="Market Opportunity (TAM / SAM / SOM)",
                subtitle=f"Massive expansion in the {industry} sector",
                bullets=[
                    f"TAM: {market} — Total addressable global market opportunity",
                    "SAM: $28M — Serviceable available market in target region",
                    "SOM: $4.5M — Realistic 3-year serviceable obtainable share (est.)",
                ],
                stats=[
                    SlideStat(value=market, label="TAM"),
                    SlideStat(value="$28M", label="SAM"),
                    SlideStat(value="$4.5M", label="SOM"),
                ],
                chart=SlideChart(
                    type="bar",
                    labels=["SOM", "SAM", "TAM"],
                    values=[4.5, 28.0, 120.0],
                ),
                speaker_notes="Our initial focus allows capturing high-margin market share before broader geographical expansion.",
            ),
            PitchDeckSlide(
                id="slide_6",
                layout="business_model",
                title="Business Model & Monetization",
                subtitle="Predictable recurring revenue with strong unit economics",
                bullets=[
                    "B2B SaaS subscription tiers ranging from $29 to $199/month",
                    "3-5% transaction processing fee on volume generated",
                    "Enterprise custom deployment and premium AI add-ons",
                ],
                stats=[
                    SlideStat(value="$145", label="Average monthly ARPU"),
                    SlideStat(value="82%", label="Gross margin"),
                ],
                speaker_notes="We leverage a hybrid recurring SaaS plus usage-based model with strong margin profiles.",
            ),
            PitchDeckSlide(
                id="slide_7",
                layout="traction",
                title="Traction & Milestones",
                subtitle="Consistent monthly growth and strong customer engagement",
                bullets=[
                    "Active customer base expanding at 25% MoM consistently",
                    f"Current monthly recurring revenue: {revenue}",
                    "High retention rate of 78% with low early churn",
                ],
                stats=[
                    SlideStat(value=revenue, label="Current MRR"),
                    SlideStat(value="+25%", label="MoM growth"),
                    SlideStat(value="4.8/5", label="Customer CSAT"),
                ],
                chart=SlideChart(
                    type="line",
                    labels=["M1", "M2", "M3", "M4", "M5", "M6"],
                    values=[1.2, 2.5, 4.8, 8.2, 11.5, 15.0],
                ),
                speaker_notes="Early indicators demonstrate strong product-market fit and reliable organic referrals.",
            ),
            PitchDeckSlide(
                id="slide_8",
                layout="competitors",
                title="Competitive Advantage",
                subtitle="Why customers choose us over legacy alternatives",
                bullets=[
                    "Built specifically for regional compliance and payments",
                    "Half the total cost of ownership compared to legacy tools",
                    "Modern native AI automation without steep learning curves",
                ],
                stats=[
                    SlideStat(value="2x", label="Cost advantage"),
                    SlideStat(value="100%", label="Localized compliance"),
                ],
                speaker_notes="We differentiate by offering a tailored, lightweight, and cost-effective solution.",
            ),
            PitchDeckSlide(
                id="slide_9",
                layout="marketing",
                title="Go-to-Market Strategy",
                subtitle="Capital-efficient customer acquisition engine",
                bullets=[
                    "Direct B2B outreach and high-trust ecosystem partnerships",
                    "Industry conference presence and developer community engagement",
                    "Organic inbound traffic via targeted content and SEO",
                ],
                stats=[
                    SlideStat(value="$32", label="Customer Acquisition Cost"),
                    SlideStat(value="4.5x", label="LTV / CAC ratio"),
                ],
                speaker_notes="With a 4.5x LTV/CAC ratio, our unit economics justify aggressive investment in acquisition.",
            ),
            PitchDeckSlide(
                id="slide_10",
                layout="team",
                title="The Team",
                subtitle=f"{team} — Deep technical and execution expertise",
                bullets=[
                    "Founders bring 5+ years of software and startup leadership",
                    "Previously built products serving 100K+ active users",
                    "Complementary engineering, product, and growth background",
                ],
                stats=[
                    SlideStat(value="5+ Years", label="Average domain experience"),
                    SlideStat(value="100%", label="Full-time dedication"),
                ],
                speaker_notes="Our core team has the engineering horsepower and domain knowledge to execute this vision.",
            ),
            PitchDeckSlide(
                id="slide_11",
                layout="financials",
                title="3-Year Financial Forecast",
                subtitle="Revenue and cost trajectory overview (estimated)",
                bullets=[
                    "Year 1: $180K revenue, focus on product polish and core cohort",
                    "Year 2: $650K revenue, scaling sales and regional footprint",
                    "Year 3: $1.8M revenue, reaching 35% net operating margin",
                ],
                stats=[
                    SlideStat(value="$180K", label="Year 1 revenue (est.)"),
                    SlideStat(value="$650K", label="Year 2 revenue (est.)"),
                    SlideStat(value="$1.8M", label="Year 3 revenue (est.)"),
                ],
                chart=SlideChart(
                    type="bar",
                    labels=["Year 1", "Year 2", "Year 3"],
                    values=[180.0, 650.0, 1800.0],
                ),
                speaker_notes="Our projections indicate profitability by the end of Year 2 with rapid margin expansion.",
            ),
            PitchDeckSlide(
                id="slide_12",
                layout="ask",
                title="The Investment Ask",
                subtitle=f"Raising {ask} to accelerate growth over the next 18 months",
                bullets=[
                    "45% — Product engineering and core developer hires",
                    "35% — Go-to-market acceleration, sales, and marketing",
                    "20% — Cloud infrastructure, operations, and compliance",
                ],
                stats=[
                    SlideStat(value=ask, label="Target round"),
                    SlideStat(value="10-15%", label="Equity offered"),
                ],
                speaker_notes=f"This {ask} round will fuel 18 months of decisive execution to win category leadership.",
            ),
        ]

    @classmethod
    def rewrite(cls, req: RewriteSlideRequest) -> RewriteSlideResponse:
        """Matnni AI bilan qayta yozish: shorten, strengthen, translate."""
        text = req.text.strip()
        action = req.action.lower()
        target_lang = (req.target_language or "uz").lower()

        if action == "shorten":
            # Maksimum 12 so'zli ixcham ko'rinish
            words = text.split()
            if len(words) > 12:
                rewritten = " ".join(words[:11]) + "..."
            else:
                rewritten = text
            # Sifatliroq qisqartirish
            if "tufayli" in rewritten or "uchun" in rewritten:
                rewritten = rewritten.replace("tufayli ko'p vaqt va mablag' sarflanmoqda", "vaqt va xarajatni yo'qotadi")
        elif action == "strengthen":
            if target_lang == "en":
                rewritten = f"Proven Market Leader: {text} Delivering 3x operational ROI."
            elif target_lang == "ru":
                rewritten = f"Ключевое преимущество: {text} с подтвержденным ROI более 3x."
            else:
                rewritten = f"Bozordagi mutlaq ustunlik: {text} (3x samaradorlik va tasdiqlangan natija)."
        elif action == "translate":
            translations = {
                "uz": {
                    "problem": "Bozordagi Asosiy Muammo",
                    "solution": "Bizning Taklif Qilayotgan Yechim",
                    "market": "Bozor Hajmi Tahlili",
                },
                "ru": {
                    "problem": "Ключевая Проблема Рынка",
                    "solution": "Наше Решение",
                    "market": "Объем Рынка (TAM / SAM / SOM)",
                },
                "en": {
                    "problem": "The Core Market Problem",
                    "solution": "Our Proven Solution",
                    "market": "Market Size & Opportunity",
                },
            }
            rewritten = text
            for k, v in translations.get(target_lang, {}).items():
                if k in text.lower():
                    rewritten = v
                    break
            if rewritten == text:
                rewritten = f"[{target_lang.upper()}] {text}"
        else:
            rewritten = text

        return RewriteSlideResponse(
            original=text,
            rewritten=rewritten,
            action=action,
            language=target_lang,
        )
