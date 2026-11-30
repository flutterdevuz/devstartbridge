import asyncio
import logging
import json
import urllib.request
import urllib.error
import urllib.parse
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.support import SupportMessage

logger = logging.getLogger("devstartbridge.telegram_bot")

BOT_TOKEN = "9266802378:AAF7YrqZ5fuFtKyy4d3xneW2Ee88gVI38oo"
BOT_USERNAME = "devstartbridgesupportbot"
API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

# Foydalanuvchi tanlagan til (chat_id -> 'uz' | 'ru' | 'en')
USER_LANGS: Dict[str, str] = {}


def get_main_keyboard(lang: str = "uz") -> Dict[str, Any]:
    """Asosiy pastki menyu (Onlayn chat, Tilni tanlash)."""
    if lang == "ru":
        return {
            "keyboard": [
                [{"text": "💬 Онлайн чат"}, {"text": "🌐 Выбор языка"}]
            ],
            "resize_keyboard": True,
            "is_persistent": True,
        }
    elif lang == "en":
        return {
            "keyboard": [
                [{"text": "💬 Online chat"}, {"text": "🌐 Choose language"}]
            ],
            "resize_keyboard": True,
            "is_persistent": True,
        }
    else:
        return {
            "keyboard": [
                [{"text": "💬 Onlayn chat"}, {"text": "🌐 Tilni tanlash"}]
            ],
            "resize_keyboard": True,
            "is_persistent": True,
        }


def get_language_keyboard(lang: str = "uz") -> Dict[str, Any]:
    """Tilni tanlash menyusi."""
    back_label = "⬅️ Orqaga" if lang == "uz" else ("⬅️ Назад" if lang == "ru" else "⬅️ Back")
    return {
        "keyboard": [
            [{"text": "🇺🇿 O'zbekcha"}, {"text": "🇷🇺 Русский"}],
            [{"text": "🇬🇧 English"}, {"text": back_label}],
        ],
        "resize_keyboard": True,
        "is_persistent": True,
    }


class TelegramBotService:
    """DevStartBridge Telegram Support Bot integratsiyasi."""

    _polling_task: Optional[asyncio.Task] = None
    _is_running: bool = False
    _last_offset: int = 0

    @classmethod
    def send_telegram_message(
        cls,
        chat_id: str | int,
        text: str,
        reply_to_message_id: Optional[int] = None,
        reply_markup: Optional[Dict[str, Any]] = None,
        parse_mode: Optional[str] = "HTML",
    ) -> Dict[str, Any]:
        """Telegram foydalanuvchisiga bot nomidan xabar yuborish."""
        url = f"{API_URL}/sendMessage"
        payload = {
            "chat_id": str(chat_id),
            "text": text,
        }
        if parse_mode:
            payload["parse_mode"] = parse_mode
        if reply_to_message_id:
            payload["reply_to_message_id"] = reply_to_message_id
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup

        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                res_data = json.loads(resp.read().decode("utf-8"))
                return res_data
        except urllib.error.HTTPError as e:
            # Agar HTML parse error bo'lsa, oddiy matn sifatida qayta jo'natamiz
            if parse_mode and e.code == 400:
                payload.pop("parse_mode", None)
                retry_data = json.dumps(payload).encode("utf-8")
                retry_req = urllib.request.Request(
                    url,
                    data=retry_data,
                    headers={"Content-Type": "application/json"},
                )
                with urllib.request.urlopen(retry_req, timeout=10) as retry_resp:
                    return json.loads(retry_resp.read().decode("utf-8"))
            logger.error(f"Telegram sendMessage HTTP xatosi (chat_id={chat_id}): {e}")
            raise e
        except Exception as e:
            logger.error(f"Telegram sendMessage xatosi (chat_id={chat_id}): {e}")
            raise e

    @classmethod
    def process_update(cls, update: Dict[str, Any], db: Session) -> Optional[SupportMessage]:
        """Telegram update obyektini qayta ishlash va DB ga saqlash."""
        message = update.get("message")
        if not message:
            return None

        chat = message.get("chat", {})
        chat_id = str(chat.get("id"))
        if not chat_id:
            return None

        msg_id = message.get("message_id")
        user_info = message.get("from", {})
        telegram_user_id = str(user_info.get("id", ""))
        first_name = user_info.get("first_name")
        last_name = user_info.get("last_name")
        username = user_info.get("username")
        raw_text = (message.get("text") or message.get("caption") or "").strip()
        if not raw_text:
            raw_text = "[Fayl / Ovozli xabar]"

        clean_text = raw_text.strip()
        lang = USER_LANGS.get(chat_id, "uz")

        # 1. /start buyrug'i tekshiruvi
        if clean_text.startswith("/start"):
            welcome_text = (
                "👋 <b>Assalomu alaykum!</b>\n"
                "DevStartBridge rasmiy qo'llab-quvvatlash botiga xush kelibsiz.\n\n"
                "Quyidagi menyudan kerakli bo'limni tanlang:\n"
                "💬 <b>Onlayn chat</b> — Savolingizni yozing va mutaxassis bilan bog'laning\n"
                "🌐 <b>Tilni tanlash</b> — O'zingizga qulay tilni tanlang"
            )
            # /start qaydini DB ga saqlash
            supp_msg = SupportMessage(
                chat_id=chat_id,
                message_id=msg_id,
                telegram_user_id=telegram_user_id,
                sender_type="user",
                first_name=first_name,
                last_name=last_name,
                username=username,
                text="/start",
                status="new",
                is_read=True,
            )
            db.add(supp_msg)
            db.commit()
            db.refresh(supp_msg)

            try:
                cls.send_telegram_message(
                    chat_id,
                    welcome_text,
                    reply_markup=get_main_keyboard(lang),
                )
            except Exception as e:
                logger.warning(f"Avtomatik welcome yuborishda xatolik: {e}")
            return supp_msg

        # 2. "Tilni tanlash" tugmasi
        if clean_text in [
            "🌐 Tilni tanlash", "Tilni tanlash",
            "🌐 Выбор языка", "Выбор языка",
            "🌐 Choose language", "Choose language",
            "/lang", "/language",
        ]:
            prompt = (
                "🌐 <b>Iltimos, tilni tanlang / Пожалуйста, выберите язык / Please select a language:</b>"
            )
            try:
                cls.send_telegram_message(
                    chat_id,
                    prompt,
                    reply_markup=get_language_keyboard(lang),
                )
            except Exception as e:
                logger.warning(f"Til menyusi yuborishda xatolik: {e}")
            return None

        # 3. Til tanlanganda
        if clean_text in ["🇺🇿 O'zbekcha", "O'zbekcha"]:
            USER_LANGS[chat_id] = "uz"
            msg = (
                "✅ Til muvaffaqiyatli tanlandi: <b>O'zbekcha</b>\n\n"
                "Savol yoki taklifingiz bo'lsa, <b>💬 Onlayn chat</b> tugmasini bosing yoki to'g'ridan-to'g'ri yozib qoldiring."
            )
            try:
                cls.send_telegram_message(chat_id, msg, reply_markup=get_main_keyboard("uz"))
            except Exception as e:
                logger.warning(f"Til javobi yuborishda xatolik: {e}")
            return None

        if clean_text in ["🇷🇺 Русский", "Русский"]:
            USER_LANGS[chat_id] = "ru"
            msg = (
                "✅ Язык успешно изменен: <b>Русский</b>\n\n"
                "Если у вас есть вопрос или обращение, нажмите <b>💬 Онлайн чат</b> или напишите прямо сюда."
            )
            try:
                cls.send_telegram_message(chat_id, msg, reply_markup=get_main_keyboard("ru"))
            except Exception as e:
                logger.warning(f"Til javobi yuborishda xatolik: {e}")
            return None

        if clean_text in ["🇬🇧 English", "English"]:
            USER_LANGS[chat_id] = "en"
            msg = (
                "✅ Language successfully set: <b>English</b>\n\n"
                "If you have a question or inquiry, tap <b>💬 Online chat</b> or type your message here."
            )
            try:
                cls.send_telegram_message(chat_id, msg, reply_markup=get_main_keyboard("en"))
            except Exception as e:
                logger.warning(f"Til javobi yuborishda xatolik: {e}")
            return None

        if clean_text in ["⬅️ Orqaga", "⬅️ Назад", "⬅️ Back", "Orqaga", "Назад", "Back"]:
            back_msg = (
                "Asosiy menyu" if lang == "uz" else ("Главное меню" if lang == "ru" else "Main menu")
            )
            try:
                cls.send_telegram_message(chat_id, back_msg, reply_markup=get_main_keyboard(lang))
            except Exception as e:
                logger.warning(f"Orqaga qaytishda xatolik: {e}")
            return None

        # 4. "Onlayn chat" tugmasi
        if clean_text in [
            "💬 Onlayn chat", "Onlayn chat",
            "💬 Онлайн чат", "Онлайн чат",
            "💬 Online chat", "Online chat",
        ]:
            if lang == "ru":
                chat_info = (
                    "💬 <b>Онлайн чат активирован!</b>\n\n"
                    "Напишите ваш вопрос, обращение или предложение по стартапу.\n"
                    "Наши операторы и менеджеры ответят вам прямо в этом чате ✍️"
                )
            elif lang == "en":
                chat_info = (
                    "💬 <b>Online chat activated!</b>\n\n"
                    "Please write your question, inquiry, or startup proposal.\n"
                    "Our support operators and managers will reply to you right here ✍️"
                )
            else:
                chat_info = (
                    "💬 <b>Onlayn chat faollashtirildi!</b>\n\n"
                    "Savolingiz, murojaatingiz yoki startap loyihangiz bo'yicha taklifingizni batafsil yozib qoldiring.\n"
                    "Operatorlarimiz va mutaxassislarimiz xabaringizni ko'rib chiqib, tez orada shu yerda javob yozishadi ✍️"
                )
            try:
                cls.send_telegram_message(chat_id, chat_info, reply_markup=get_main_keyboard(lang))
            except Exception as e:
                logger.warning(f"Onlayn chat yo'riqnomasi yuborishda xatolik: {e}")
            return None

        # 5. Foydalanuvchining haqiqiy savoli yoki murojaati kelganda:
        # Xabarni DB ga yozish (admin panelda aks etishi uchun)
        supp_msg = SupportMessage(
            chat_id=chat_id,
            message_id=msg_id,
            telegram_user_id=telegram_user_id,
            sender_type="user",
            first_name=first_name,
            last_name=last_name,
            username=username,
            text=raw_text,
            status="new",
            is_read=False,
        )
        db.add(supp_msg)
        db.commit()
        db.refresh(supp_msg)

        # Foydalanuvchiga qabul qilinganligi haqida kvitansiya
        if lang == "ru":
            receipt = (
                "✅ <b>Ваше сообщение принято!</b>\n\n"
                "Наш оператор получил обращение и скоро ответит вам."
            )
        elif lang == "en":
            receipt = (
                "✅ <b>Your inquiry has been received!</b>\n\n"
                "Our support operator has received your message and will reply shortly."
            )
        else:
            receipt = (
                "✅ <b>Murojaatingiz qabul qilindi!</b>\n\n"
                "Operatorimiz xabaringizni qabul qildi va tez orada sizga javob yozadi."
            )
        try:
            cls.send_telegram_message(chat_id, receipt, reply_markup=get_main_keyboard(lang))
        except Exception as e:
            logger.warning(f"Kvitansiya yuborishda xatolik: {e}")

        return supp_msg

    @classmethod
    async def _polling_loop(cls):
        """Telegram getUpdates orqali uzluksiz xabarlarni qabul qilib turish (Long Polling)."""
        logger.info("Telegram Support Bot polling xizmati ishga tushdi (@devstartbridgesupportbot)")
        cls._is_running = True

        while cls._is_running:
            try:
                # getUpdates so'rovi (non-blocking thread pool or async)
                url = f"{API_URL}/getUpdates?offset={cls._last_offset}&timeout=8"
                req = urllib.request.Request(url)
                
                # Asinxron ravishda HTTP chaqirish
                loop = asyncio.get_event_loop()
                def fetch_updates():
                    with urllib.request.urlopen(req, timeout=12) as resp:
                        return json.loads(resp.read().decode("utf-8"))

                resp_data = await loop.run_in_executor(None, fetch_updates)

                if resp_data.get("ok"):
                    updates = resp_data.get("result", [])
                    if updates:
                        db: Session = SessionLocal()
                        try:
                            for upd in updates:
                                update_id = upd.get("update_id", 0)
                                cls._last_offset = max(cls._last_offset, update_id + 1)
                                cls.process_update(upd, db)
                        finally:
                            db.close()

            except asyncio.CancelledError:
                logger.info("Telegram polling xizmati to'xtatildi.")
                break
            except Exception as e:
                # Aloqa uzilishi yoki internet uzilishida kutib qayta urinish
                logger.debug(f"Telegram polling kutish jarayoni: {e}")
                await asyncio.sleep(3)

            await asyncio.sleep(0.5)

    @classmethod
    def start_polling(cls):
        """FastAPI ishga tushganda polling fon jarayonini boshlash."""
        if cls._polling_task is None or cls._polling_task.done():
            cls._polling_task = asyncio.create_task(cls._polling_loop())

    @classmethod
    def stop_polling(cls):
        """FastAPI to'xtatilganda pollingni to'xtatish."""
        cls._is_running = False
        if cls._polling_task and not cls._polling_task.done():
            cls._polling_task.cancel()
