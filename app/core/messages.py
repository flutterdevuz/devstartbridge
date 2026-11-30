from typing import Dict


MESSAGES: Dict[str, Dict[str, str]] = {
    # 1. Muvaffaqiyat xabarlari
    "success": {
        "uz": "Muvaffaqiyatli bajarildi",
        "uz_cyrl": "Муваффақиятли бажарилди",
        "ru": "Успешно выполнено",
        "en": "Successfully completed"
    },
    "saved": {
        "uz": "Ma'lumotlar muvaffaqiyatli saqlandi",
        "uz_cyrl": "Маълумотлар муваффақиятли сақланди",
        "ru": "Данные успешно сохранены",
        "en": "Data successfully saved"
    },
    "deleted": {
        "uz": "Muvaffaqiyatli o'chirildi",
        "uz_cyrl": "Муваффақиятли ўчирилди",
        "ru": "Успешно удалено",
        "en": "Successfully deleted"
    },

    # 2. Xatoliklar
    "not_found": {
        "uz": "Ma'lumot topilmadi",
        "uz_cyrl": "Маълумот топилмади",
        "ru": "Данные не найдены",
        "en": "Resource not found"
    },
    "user_not_found": {
        "uz": "Foydalanuvchi topilmadi",
        "uz_cyrl": "Фойдаланувчи топилмади",
        "ru": "Пользователь не найден",
        "en": "User not found"
    },
    "project_not_found": {
        "uz": "Loyiha topilmadi",
        "uz_cyrl": "Лойиҳа топилмади",
        "ru": "Проект не найден",
        "en": "Project not found"
    },
    "unauthorized": {
        "uz": "Tizimga kirish talab etiladi",
        "uz_cyrl": "Тизимга кириш талаб этилади",
        "ru": "Требуется авторизация",
        "en": "Authorization required"
    },
    "forbidden": {
        "uz": "Ushbu amalni bajarish uchun ruxsat yo'q",
        "uz_cyrl": "Ушбу амални бажариш учун рухсат йўқ",
        "ru": "Доступ запрещен",
        "en": "Access forbidden"
    },
    "invalid_credentials": {
        "uz": "Telefon raqami yoki parol noto'g'ri",
        "uz_cyrl": "Телефон рақами ёки парол нотўғри",
        "ru": "Неверный номер телефона или пароль",
        "en": "Invalid phone number or password"
    },
    "invalid_code": {
        "uz": "Tasdiqlash kodi noto'g'ri yoki muddati o'tgan",
        "uz_cyrl": "Тасдиқлаш коди нотўғри ёки муддати ўтган",
        "ru": "Неверный код подтверждения или срок действия истек",
        "en": "Invalid or expired verification code"
    },
    "validation_error": {
        "uz": "Kiritilgan ma'lumotlarda xatolik mavjud",
        "uz_cyrl": "Киритилган маълумотларда хатолик мавжуд",
        "ru": "Ошибка валидации входных данных",
        "en": "Input data validation error"
    },
    "phone_exists": {
        "uz": "Ushbu telefon raqami allaqachon ro'yxatdan o'tgan",
        "uz_cyrl": "Ушбу телефон рақами аллақачон рўйхатдан ўтган",
        "ru": "Этот номер телефона уже зарегистрирован",
        "en": "This phone number is already registered"
    },

    # 3. Tarjima xabarlari
    "translation_in_progress": {
        "uz": "Tarjima fonda davom etmoqda",
        "uz_cyrl": "Таржима фонда давом этмоқда",
        "ru": "Перевод выполняется в фоновом режиме",
        "en": "Translation is in progress in the background"
    },
    "translation_done": {
        "uz": "Tarjima muvaffaqiyatli yakunlandi",
        "uz_cyrl": "Таржима муваффақиятли якунланди",
        "ru": "Перевод успешно завершен",
        "en": "Translation successfully completed"
    }
}


def get_message(key: str, lang: str = "uz") -> str:
    """Xabar kalitiga ko'ra so'ralgan tildagi matnni qaytaradi."""
    lang = lang.lower() if lang else "uz"
    if lang not in ("uz", "uz_cyrl", "ru", "en"):
        lang = "uz"

    group = MESSAGES.get(key)
    if not group:
        return key

    return group.get(lang) or group.get("uz") or group.get("en") or key
