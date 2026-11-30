import json
from typing import Dict, Any
from sqlalchemy.orm import Session
from app.models.site_setting import SiteSetting

DEFAULT_SITE_SETTINGS: Dict[str, Any] = {
    # 1. Umumiy va Brending
    "general": {
        "site_name": "DevStartBridge",
        "logo_text": "DevStartBridge",
        "logo_icon_type": "svg",  # 'svg', 'image', 'preset'
        "logo_image_url": "",
        "logo_svg": '<svg class="logo-svg" width="34" height="27" viewBox="0 0 43 34" fill="none" stroke="#002236" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"><path d="M 2 11 V 3 C 2 2.5 2.5 2 3.2 2 H 16.5 C 17.2 2 17.5 2.5 17.5 3 V 7"/><path d="M 25.5 7 V 3 C 25.5 2.5 25.8 2 26.5 2 H 39.8 C 40.5 2 41 2.5 41 3 V 11"/><path d="M 0.5 21.5 L 21.5 11 L 42.5 21.5"/><path d="M 2 22.5 V 31 C 2 31.5 2.5 32 3.2 32 H 15.5 C 16.2 32 16.5 31.5 16.5 31 V 19.5"/><path d="M 26.5 19.5 V 31 C 26.5 31.5 26.8 32 27.5 32 H 39.8 C 40.5 32 41 31.5 41 31 V 22.5"/></svg>',
        "nav_btn_text": "Boshlash"
    },
    
    # 2. Hero Bo'limi & Shrift O'lchamlari
    "hero": {
        "title_line1": "G'oyangiz tayyor.",
        "title_highlight": "jamoa",
        "title_line2": "kerak",
        "subtitle": "DevStartBridge loyihangizni sun'iy intellekt bilan tahlil qiladi, yetishmayotgan rollarni aniqlaydi va sizni mos dasturchi, dizayner va mutaxassislar bilan bog'laydi.",
        "title_size": "54px",
        "subtitle_size": "16px",
        "highlight_bg": "#0084d1",
        "widget_chart_visible": True,
        "widget_stage_active": "G'oya",
        "widget_stage_inactive": "MVP",
        "widget_rec_title": "AI tavsiyasi",
        "widget_rec_name": "Aziz Eshmatov",
        "widget_cal_title": "MVP davri"
    },

    # 3. Running Ticker ("KIMLAR UCHUN")
    "ticker": {
        "top_label": "KIMLAR UCHUN",
        "roles": [
            "FRONTEND DASTURCHI",
            "GRAFIK DIZAYNER",
            "LLM MUTAXASSISI",
            "BACKEND DASTURCHI",
            "PRODUCT DESIGNER",
            "QA MUHANDIS",
            "DEVOPS ENGINEER"
        ]
    },

    # 4. Statistika Bloki & Shrift O'lchamlari
    "stats": {
        "stat1_number": "173",
        "stat1_label": "UMUMIY TASHRIFLAR",
        "stat2_number": "",
        "stat2_label": "HAMKOR KOMPANIYALAR",
        "stat3_number": "",
        "stat3_label": "JAMOADOSHLAR SONI",
        "num_size": "44px",
        "label_size": "12px"
    },

    # 5. "Siz qaysi tomondasiz?"
    "choose": {
        "title": "Siz qaysi tomondasiz?",
        "subtitle": "Rolingizni tanlang — platforma takliflar, tahlil va jamoa xaritasini aynan siz uchun moslaydi.",
        "card1_title": "G'oyam bor, menga jamoa kerak",
        "card1_desc": "AI loyihani tahlil qilib, qaysi mutaxassislar kerakligini aytadi va ularga taklif yuborishga yordam beradi.",
        "card1_btn_text": "Jamoa topish ›",
        "card1_icon_type": "users",  # users, rocket, lightbulb, code, custom_svg
        "card1_custom_icon": "",
        "card2_title": "Qiziqarli startapga qo'shilaman",
        "card2_desc": "Rolingiz va sohagingizga mos loyihalar taklif qilinadi — jamoa tarkibi va loyiha bahosini oldindan ko'rasiz.",
        "card2_btn_text": "Jamoaga qo'shilish",
        "card2_icon_type": "chart",  # chart, briefcase, star, search, custom_svg
        "card2_custom_icon": "",
        "title_size": "36px",
        "card_title_size": "18px",
        "card_desc_size": "14px",
        "icon_size": "34px"
    },

    # 6. "Uch qadam"
    "steps": {
        "tag": "QANDAY ISHLAYDI?",
        "title": "Uch qadam — va jamoangiz tayyor.",
        "subtitle": "Ma'lumot kiritish 30 soniya oladi. Qolgan ishni sun'iy intellekt bajaradi: baholaydi, rollarni aniqlaydi va mos odamlarni topadi.",
        "step1_num": "01",
        "step1_title": "Rolingizni tanlang",
        "step1_desc": "Startap egasi yoki jamoa a'zosi —<br>tanlovingiz butun tajribani moslaydi.",
        "step1_icon": "<svg viewBox=\"0 0 362 215\" width=\"100%\" height=\"100%\" fill=\"none\" style=\"display:block;\"><circle cx=\"308\" cy=\"25\" r=\"37\" fill=\"#bde4fc\"/><path d=\"M 362 60 C 320 60 286 75 286 100 C 286 120 310 135 362 135 Z\" fill=\"#bde4fc\"/></svg>",
        "step2_num": "02",
        "step2_title": "Loyihani tasvirlang",
        "step2_desc": "Nomi, tavsifi, kategoriya, auditoriya va<br>bosqich — jami 30 soniya.",
        "step2_icon": "<svg viewBox=\"0 0 362 215\" width=\"100%\" height=\"100%\" fill=\"none\" style=\"display:block;\"><path d=\"M 304 0 L 288 68 L 298 98 L 303 98 L 338 68 L 358 0 Z\" fill=\"#bde4fc\"/><path d=\"M 314 116 L 362 76 L 362 90 L 322 120 Z\" fill=\"#bde4fc\"/></svg>",
        "step3_num": "03",
        "step3_title": "AI jamoani tuzadi",
        "step3_desc": "Loyiha 4 mezon bo'yicha baholanadi,<br>zarur rollar va mos kandidatlar chiqariladi.",
        "step3_icon": "<svg viewBox=\"0 0 362 215\" width=\"100%\" height=\"100%\" fill=\"none\" style=\"display:block;\"><path d=\"M 263.5 6.2 Q 263.5 32.2 293.9 32.2 Q 263.5 32.2 263.5 58.2 Q 263.5 32.2 233.1 32.2 Q 263.5 32.2 263.5 6.2 Z\" fill=\"#bde4fc\"/><path d=\"M 326.7 6.3 Q 326.7 41.3 358.9 41.3 Q 326.7 41.3 326.7 76.3 Q 326.7 41.3 294.5 41.3 Q 326.7 41.3 326.7 6.3 Z\" fill=\"#bde4fc\"/></svg>",
        "title_size": "36px",
        "step_title_size": "19px",
        "watermark_size": "130px"
    },

    # 7. "Taxmin emas — aniq tahlil"
    "analysis": {
        "title": "Taxmin emas — aniq tahlil, ikkala tomon uchun.",
        "subtitle": "AI loyihani 4 mezon bo'yicha baholaydi va asoschiga zaif joylarni ko'rsatadi. Mutaxassisga esa unga eng mos startaplar moslik foizi bilan tavsiya qiladi.",
        "illustration_url": "scorecard-illustration.png"
    },

    # 8. "Nega aynan DevStartBridge?" (Afzalliklar)
    "features": {
        "tag": "AFZALLIKLAR",
        "title": "Nega aynan DevStartBridge?",
        "subtitle": "Biz jamoa qidirishni tasodifdan tizimga aylantiramiz: har bir qaror ma'lumotga, har bir taklif moslikka asoslanadi.",
        "item1_icon_type": "star",
        "item1_custom_icon": "",
        "item1_title": "10 BALLIK BAHO",
        "item1_desc": "Loyiha aniqligi, muammo, bozor va texnika alohida baholanadi.",
        "item2_icon_type": "map",
        "item2_custom_icon": "",
        "item2_title": "ROL-XARITA",
        "item2_desc": "Zarur mutaxassislar prioritet bo'yicha tartiblab chiqariladi.",
        "item3_icon_type": "plane",
        "item3_custom_icon": "",
        "item3_title": "TEZ TAKLIF",
        "item3_desc": "Bir tugma bilan butun jamoaga taklif yuborasiz.",
        "item4_icon_type": "lock",
        "item4_custom_icon": "",
        "item4_title": "MAXFIYLIK",
        "item4_desc": "Ma'lumotlaringiz faqat siz tanlagan doirada ko'rinadi."
    },

    # 9. CTA (Ilovani yuklab olish)
    "cta": {
        "title": "Ilovani yuklab olish",
        "subtitle": "Rolingizni tanlang — qolganini sun'iy intellekt bilan birga hal qilamiz.",
        "btn_primary_text": "Jamoa topish ›",
        "btn_secondary_text": "Jamoaga qo'shilish"
    },

    # 10. Footer va Aloqa
    "footer": {
        "copyright": "© 2026 DevStartBridge. Barcha huquqlar himoyalangan.",
        "contact_title": "Aloqa uchun:",
        "email": "startupbridge@gmail.com",
        "phone": "+998 91 234 56 78",
        "privacy_title": "Maxfiylik siyosati",
        "privacy_alert_text": "Maxfiylik siyosati: Barcha shaxsiy ma'lumotlar qat'iy shifrlangan holatda saqlanadi."
    },

    # 11. Konteyner va Layout O'lchamlari (Container Sizes & Spacing)
    "layout": {
        "container_max_width": "1180px",
        "container_padding": "24px",
        "section_spacing": "85px",
        "nav_max_width": "1040px",
        "hero_content_max_width": "820px",
        "stats_card_max_width": "980px",
        "cta_card_max_width": "1000px",
        "card_border_radius": "24px",
        "card_gap": "28px"
    }
}


_settings_cache: Dict[str, Any] = {}

def get_all_settings(db: Session) -> Dict[str, Any]:
    global _settings_cache
    if _settings_cache:
        return _settings_cache
    """Barcha sayt sozlamalarini DB dan olish (birlamchi qiymatlar bilan birlashtiriladi)."""
    settings_dict = {}
    # Birlamchi qiymatlardan nusxa olamiz
    for section_k, section_v in DEFAULT_SITE_SETTINGS.items():
        settings_dict[section_k] = dict(section_v) if isinstance(section_v, dict) else section_v

    try:
        rows = db.query(SiteSetting).all()
        for row in rows:
            try:
                parsed = json.loads(row.value)
                if isinstance(parsed, dict) and isinstance(settings_dict.get(row.key), dict):
                    settings_dict[row.key].update(parsed)
                else:
                    settings_dict[row.key] = parsed
            except Exception:
                pass
    except Exception as e:
        # Agar jadval hali yaratilmagan bo'lsa
        pass

    _settings_cache = settings_dict
    return settings_dict


def save_section_settings(db: Session, section_key: str, data: Any) -> None:
    """Alohida bo'lim yoki to'liq sozlamalarni DB ga saqlash."""
    record = db.query(SiteSetting).filter(SiteSetting.key == section_key).first()
    json_val = json.dumps(data, ensure_ascii=False)
    if record:
        record.value = json_val
    else:
        record = SiteSetting(key=section_key, value=json_val)
        db.add(record)
    _settings_cache.clear()
    db.commit()


def save_all_settings(db: Session, full_data: Dict[str, Any]) -> Dict[str, Any]:
    """Barcha bo'limlarni DB ga saqlash."""
    for section_key, section_val in full_data.items():
        record = db.query(SiteSetting).filter(SiteSetting.key == section_key).first()
        json_val = json.dumps(section_val, ensure_ascii=False)
        if record:
            record.value = json_val
        else:
            record = SiteSetting(key=section_key, value=json_val)
            db.add(record)
    _settings_cache.clear()
    db.commit()
    return get_all_settings(db)


def reset_to_defaults(db: Session) -> Dict[str, Any]:
    """Barcha sozlamalarni birlamchi holatga qaytarish."""
    try:
        db.query(SiteSetting).delete()
        _settings_cache.clear()
        db.commit()
    except Exception:
        db.rollback()
    return get_all_settings(db)
