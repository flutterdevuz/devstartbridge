import asyncio
import logging
import json
import os
import re
import uuid
import urllib.request
import urllib.error
import urllib.parse
from datetime import datetime
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.payment import PaymentOrder, PaymentSettings, PaymentOrderStatus
from app.models.user import User

logger = logging.getLogger("devstartbridge.payment_bot")

BOT_TOKEN = "9134927645:AAFp-ULB8nxzZEWuCZAZt1-oeXHWr63dlBg"
BOT_USERNAME = "devstartbridgepaymentbot"
API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"
FILE_API_URL = f"https://api.telegram.org/file/bot{BOT_TOKEN}"
RECEIPTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "web", "uploads", "receipts"))


class TelegramPaymentBotService:
    """DevStartBridge Startapper Pro to'lov boti (@devstartbridgepaymentbot)."""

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
        """Foydalanuvchiga to'lov boti nomidan xabar yuborish."""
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
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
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
            logger.error(f"PaymentBot sendMessage HTTP xatosi (chat_id={chat_id}): {e}")
            raise e
        except Exception as e:
            logger.error(f"PaymentBot sendMessage xatosi (chat_id={chat_id}): {e}")
            raise e

    @classmethod
    def download_telegram_file(cls, file_id: str, original_filename: Optional[str] = None) -> Optional[str]:
        """Telegramdan kvitansiya faylini (PDF yoki rasm) yuklab olib lokal saqlash."""
        try:
            os.makedirs(RECEIPTS_DIR, exist_ok=True)
            # 1. getFile
            info_url = f"{API_URL}/getFile?file_id={file_id}"
            req = urllib.request.Request(info_url)
            with urllib.request.urlopen(req, timeout=10) as resp:
                res_data = json.loads(resp.read().decode("utf-8"))
                if not res_data.get("ok"):
                    return None
                file_path = res_data["result"]["file_path"]

            # 2. Fayl kengaytmasini aniqlash
            ext = os.path.splitext(file_path)[1]
            if not ext and original_filename:
                ext = os.path.splitext(original_filename)[1]
            if not ext:
                ext = ".pdf"

            filename = f"receipt_{uuid.uuid4().hex[:10]}{ext}"
            local_path = os.path.join(RECEIPTS_DIR, filename)

            # 3. Faylni yuklab olish
            dl_url = f"{FILE_API_URL}/{file_path}"
            dl_req = urllib.request.Request(dl_url)
            with urllib.request.urlopen(dl_req, timeout=20) as dl_resp:
                with open(local_path, "wb") as f:
                    f.write(dl_resp.read())

            return f"/web/uploads/receipts/{filename}"
        except Exception as e:
            logger.error(f"Kvitansiyani yuklab olishda xatolik (file_id={file_id}): {e}")
            return None

    @classmethod
    def process_update(cls, update: Dict[str, Any], db: Session) -> None:
        """Telegram Payment Bot xabarlarini qayta ishlash."""
        message = update.get("message")
        if not message:
            return

        chat = message.get("chat", {})
        chat_id = str(chat.get("id"))
        if not chat_id:
            return

        msg_id = message.get("message_id")
        user_info = message.get("from", {})
        telegram_user_id = str(user_info.get("id", ""))
        first_name = user_info.get("first_name") or ""
        last_name = user_info.get("last_name") or ""
        username = user_info.get("username")

        raw_text = (message.get("text") or message.get("caption") or "").strip()

        # Document (PDF, fayl) yoki Photo tekshirish
        document = message.get("document")
        photos = message.get("photo")

        # 1. Start komandasi tekshiruvi: /start yoki /start PAY_XXXX
        code_param = None
        if raw_text.startswith("/start"):
            parts = raw_text.split()
            if len(parts) > 1:
                code_param = parts[1].strip()

        # Agar foydalanuvchi to'g'ridan-to'g'ri to'lov kodini yozgan bo'lsa
        candidate_code = code_param or raw_text

        # 2. To'lov kodini qidirish (masalan: PAY-123456 yoki PAY123456 yoki 6-8 xonali raqam)
        found_order = None
        clean_search = candidate_code.upper().replace("_", "-").strip()

        if clean_search and not document and not photos:
            # Code formatini aniqlash
            found_order = db.query(PaymentOrder).filter(
                (PaymentOrder.payment_code == clean_search) |
                (PaymentOrder.payment_code == f"PAY-{clean_search}") |
                (PaymentOrder.payment_code == clean_search.replace("PAY-", ""))
            ).first()

        # Agar /start bo'lib, parametr bo'lmasa:
        if raw_text == "/start" and not found_order:
            welcome_msg = (
                "👋 <b>Assalomu alaykum!</b>\n\n"
                "<b>DevStartBridge Pro</b> rasmiy to'lov botiga xush kelibsiz.\n\n"
                "Ushbu bot faqat startap asoschilari (startapperlar) uchun xizmat ko'rsatadi.\n\n"
                "📌 <b>To'lovni amalga oshirish uchun:</b>\n"
                "Mobil ilovada ko'rsatilgan <b>1 martalik to'lov ID raqamingizni</b> (masalan: <code>PAY-123456</code>) shu yerga yozib yuboring."
            )
            cls.send_telegram_message(chat_id, welcome_msg)
            return

        # 3. Agar to'lov kodi topilgan bo'lsa:
        if found_order:
            # Agar allaqachon tasdiqlangan bo'lsa:
            if found_order.status == PaymentOrderStatus.APPROVED:
                cls.send_telegram_message(
                    chat_id,
                    f"✅ <b>Ushbu to'lov (ID: <code>{found_order.payment_code}</code>) allaqachon tasdiqlangan!</b>\n\n"
                    f"Sizning Pro obunangiz faol holatda. Mobil ilovadan foydalanishingiz mumkin 🚀"
                )
                return

            # Telegram ma'lumotlarini bog'lash
            found_order.telegram_chat_id = chat_id
            found_order.telegram_user_id = telegram_user_id
            found_order.telegram_username = username
            if found_order.status == PaymentOrderStatus.CREATED:
                found_order.status = PaymentOrderStatus.WAITING_RECEIPT
            db.commit()

            # To'lov sozlamalari (karta raqami va narx)
            settings = db.query(PaymentSettings).filter(PaymentSettings.is_active == True).first()
            if not settings:
                settings = PaymentSettings()
                db.add(settings)
                db.commit()

            card_num = settings.card_number
            card_holder = settings.card_holder
            bank_name = settings.bank_name
            amount = found_order.amount
            orig_amount = found_order.original_amount
            discount = found_order.discount_applied

            founder_name = found_order.user.full_name if found_order.user else "Startapper"
            project_title = found_order.project.title if found_order.project else "DevStartBridge Loyihasi"

            discount_line = ""
            if discount > 0:
                discount_line = f"🔥 <b>Aksiya chegirmasi:</b> -{discount:,} so'm (Asl narxi: {orig_amount:,} so'm)\n"

            invoice_msg = (
                f"🧾 <b>To'lov buyurtmasi qabul qilindi!</b>\n\n"
                f"🆔 <b>To'lov kodi:</b> <code>{found_order.payment_code}</code>\n"
                f"👤 <b>Startapper:</b> {founder_name}\n"
                f"🚀 <b>Loyiha:</b> {project_title}\n"
                f"💎 <b>Xizmat:</b> DevStartBridge Pro (1 oylik obuna / 30 kun)\n"
                f"{discount_line}"
                f"💰 <b>To'lov summasi:</b> <b>{amount:,} so'm</b>\n\n"
                f"💳 <b>To'lov uchun karta raqami:</b>\n"
                f"<code>{card_num}</code> <i>(nusxa olish uchun ustiga bosing)</i>\n"
                f"👤 <b>Karta egasi:</b> {card_holder}\n"
                f"🏦 <b>Bank:</b> {bank_name}\n\n"
                f"⚠️ <b>Muhim ko'rsatma:</b>\n"
                f"Iltimos, ilovangiz (Payme, Click, Uzum Bank) orqali to'lovni amalga oshiring va <b>pul o'tkazilganligi to'g'risidagi kvitansiyani (PDF chek yoki skrinshot)</b> ushbu botga fayl yoki rasm qilib yuboring 📄"
            )
            cls.send_telegram_message(chat_id, invoice_msg)
            return

        # 4. Agar foydalanuvchi fayl (PDF) yoki rasm (skrinshot) yuborgan bo'lsa:
        if document or photos:
            # Ushbu chat_id ga tegishli to'lov arizasini topamiz
            active_order = db.query(PaymentOrder).filter(
                PaymentOrder.telegram_chat_id == chat_id,
                PaymentOrder.status.in_([PaymentOrderStatus.WAITING_RECEIPT, PaymentOrderStatus.CREATED, PaymentOrderStatus.UNDER_REVIEW])
            ).order_by(PaymentOrder.id.desc()).first()

            if not active_order:
                cls.send_telegram_message(
                    chat_id,
                    "⚠️ <b>To'lov kvitansiyasini qaysi buyurtmaga biriktirish kerak?</b>\n\n"
                    "Iltimos, avval mobil ilovangizda berilgan <b>1 martalik to'lov ID kodingizni</b> (masalan: <code>PAY-123456</code>) botga yuboring, so'ngra to'lov kvitansiyasini yuklang."
                )
                return

            file_id = None
            orig_name = None
            if document:
                file_id = document.get("file_id")
                orig_name = document.get("file_name", "kvitansiya.pdf")
            elif photos:
                # Eng katta sifatdagi rasmni olamiz
                file_id = photos[-1].get("file_id")
                orig_name = "receipt.jpg"

            if file_id:
                cls.send_telegram_message(chat_id, "⏳ <i>Kvitansiya qabul qilinmoqda va serverga saqlanmoqda...</i>")
                saved_url = cls.download_telegram_file(file_id, orig_name)

                active_order.receipt_file_url = saved_url or f"telegram://file/{file_id}"
                active_order.receipt_file_id = file_id
                active_order.receipt_file_name = orig_name
                active_order.status = PaymentOrderStatus.UNDER_REVIEW
                db.commit()

                success_msg = (
                    "✅ <b>To'lov kvitansiyasi muvaffaqiyatli qabul qilindi!</b>\n\n"
                    f"🆔 <b>Buyurtma kodi:</b> <code>{active_order.payment_code}</code>\n"
                    f"💰 <b>Summa:</b> {active_order.amount:,} so'm\n"
                    f"📄 <b>Fayl:</b> {orig_name}\n\n"
                    "👨‍💻 <b>Holat:</b> Admin tekshiruviga yuborildi.\n"
                    "Odatda to'lov 5-15 daqiqa ichida tekshiriladi. Admin tasdiqlashi bilan Pro obunangiz avtomatik ishga tushadi va bu yerda bildirishnoma olasiz 🎉"
                )
                cls.send_telegram_message(chat_id, success_msg)
                return

        # 5. Noto'g'ri kod yoki tushunarsiz xabar yuborilganda:
        cls.send_telegram_message(
            chat_id,
            "❓ <b>Kechirasiz, buyruq tushunarsiz.</b>\n\n"
            "• To'lov qilish uchun mobil ilovada berilgan <b>1 martalik to'lov ID</b> raqamini yuboring (masalan: <code>PAY-123456</code>).\n"
            "• To'lov qilgan bo'lsangiz, chek kvitansiyasini (PDF yoki rasm) shu yerga tashlang."
        )

    @classmethod
    def notify_order_approved(cls, order: PaymentOrder) -> bool:
        """Admin to'lovni tasdiqlaganda foydalanuvchiga Telegramda xushxabar yuborish."""
        if not order.telegram_chat_id:
            return False
        text = (
            "🎉 <b>TABRIKLAYMIZ! TO'LOV TASDIQLANDI!</b>\n\n"
            f"Hurmatli <b>{order.user.full_name if order.user else 'Startapper'}</b>, sizning <b>{order.amount:,} so'm</b>lik to'lovingiz admin tomonidan muvaffaqiyatli tekshirildi va tasdiqlandi.\n\n"
            "💎 <b>DevStartBridge Pro ta'rifi 30 kunga faollashtirildi!</b>\n\n"
            "🚀 <b>Siz uchun ochilgan yangi imkoniyatlar:</b>\n"
            "• Barcha nomzodlar bilan cheksiz muloqot va shartnomalar tuzish\n"
            "• AI kengaytirilgan startap baholashi va xalqaro bozor tahlillari\n"
            "• 16:9 pitch deck taqdimot va rasmiy loyiha pasportini to'liq eksport qilish\n\n"
            "Ilovaga kiring va startapingizni yangi bosqichga olib chiqing! 🌟"
        )
        try:
            cls.send_telegram_message(order.telegram_chat_id, text)
            return True
        except Exception as e:
            logger.error(f"Tasdiqlash xabarini yuborishda xatolik: {e}")
            return False

    @classmethod
    def notify_order_rejected(cls, order: PaymentOrder, reason: str = "") -> bool:
        """Admin to'lovni rad etganda foydalanuvchiga tushuntirish yuborish."""
        if not order.telegram_chat_id:
            return False
        reason_text = reason.strip() if reason else "To'lov summasi yoki kvitansiya ma'lumotlari mos kelmadi."
        text = (
            "⚠️ <b>To'lov arizasi rad etildi</b>\n\n"
            f"🆔 <b>Buyurtma kodi:</b> <code>{order.payment_code}</code>\n\n"
            f"<b>Sababi:</b> {reason_text}\n\n"
            "Iltimos, ma'lumotlarni tekshirib qayta to'lov kvitansiyasini yuboring yoki qo'llab-quvvatlash xizmati bilan bog'laning (@devstartbridgesupportbot)."
        )
        try:
            cls.send_telegram_message(order.telegram_chat_id, text)
            return True
        except Exception as e:
            logger.error(f"Rad etish xabarini yuborishda xatolik: {e}")
            return False

    @classmethod
    async def _polling_loop(cls):
        """Telegram getUpdates orqali uzluksiz xabarlarni qabul qilib turish (Long Polling)."""
        logger.info("Telegram Payment Bot polling xizmati ishga tushdi (@devstartbridgepaymentbot)")
        cls._is_running = True

        while cls._is_running:
            try:
                url = f"{API_URL}/getUpdates?offset={cls._last_offset}&timeout=8"
                req = urllib.request.Request(url)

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
                logger.info("Telegram Payment Bot polling to'xtatildi.")
                break
            except Exception as e:
                logger.debug(f"Payment Bot polling kutish: {e}")
                await asyncio.sleep(3)

            await asyncio.sleep(0.5)

    @classmethod
    def start_polling(cls):
        """FastAPI ishga tushganda pollingni boshlash."""
        if cls._polling_task is None or cls._polling_task.done():
            cls._polling_task = asyncio.create_task(cls._polling_loop())

    @classmethod
    def stop_polling(cls):
        """FastAPI to'xtatilganda pollingni to'xtatish."""
        cls._is_running = False
        if cls._polling_task and not cls._polling_task.done():
            cls._polling_task.cancel()
