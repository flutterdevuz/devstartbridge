import random
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.user import User, UserRole
from app.models.project import Project
from app.models.notification import Notification
from app.services.firebase_service import FirebaseNotificationService

logger = logging.getLogger(__name__)


class AINotificationService:
    """
    Sun'iy Intellekt (AI) orqali platforma foydalanuvchilarini tahlil qilib,
    yuqori konversiyali va aniq yo'naltirilgan xabarnomalar generatsiya qiluvchi xizmat.
    """

    @classmethod
    def analyze_and_generate(
        cls,
        db: Session,
        target_audience: str = "ALL",  # ALL, FOUNDER, SPECIALIST, MENTOR, INACTIVE
        prompt: Optional[str] = None,
        project_id: Optional[int] = None,
        sender_role: str = "ADMIN"      # ADMIN yoki MENTOR
    ) -> Dict[str, Any]:
        """
        Platforma ma'lumotlarini tahlil qilib, xabarnoma sarlavhasi, matni va havolasini shakllantiradi.
        """
        # 1. Platforma kontekstini yig'ish
        total_users = db.query(User).filter(User.is_active == True).count()
        total_projects = db.query(Project).count()
        founders_count = db.query(User).filter(User.role == UserRole.FOUNDER, User.is_active == True).count()
        specialists_count = db.query(User).filter(User.role == UserRole.SPECIALIST, User.is_active == True).count()

        # Agar loyiha ko'rsatilgan bo'lsa
        project = None
        if project_id:
            project = db.query(Project).filter(Project.id == project_id).first()

        clean_prompt = (prompt or "").strip().lower()

        # 2. Mavzu va auditoriyaga mos AI tahlil va matn generatsiyasi
        if sender_role.upper() == "MENTOR":
            # Mentor xabarnomalari
            if project:
                proj_title = getattr(project, "title", "Loyihangiz")
                raw_stage = getattr(project, "stage", "MVP")
                proj_stage = raw_stage.value if hasattr(raw_stage, "value") else str(raw_stage)
                title = f"💡 Mentor Tavsiyasi: {proj_title}"
                subtitle = "Mentor Tahliliy Eslatmasi"
                message = (
                    f"Hurmatli asoschi! {proj_title} loyihangiz hozirda {proj_stage} bosqichida. "
                    "Keyingi investorlar uchrashuviga qadar mijozlar retention ko'rsatkichlari va "
                    "loyiha taqdimotini (Pitch Deck) yangilashni tavsiya qilaman. Yangi o'zgarishlarni tekshirishga tayyorman!"
                )
                action_url = f"/projects/{project.id}"
                reasoning = f"Loyiha ({proj_title}) ning {proj_stage} bosqichidagi asosiy zaif nuqtalarini yopish va menti faolligini oshirishga yo'naltirilgan."
            elif "shartnoma" in clean_prompt or "investitsiya" in clean_prompt:
                title = "💼 Mentor Maslahati: Shartnomalar va Ulushlar"
                subtitle = "Yuridik & Moliyaviy Yo'riqnoma"
                message = (
                    "Jamoangizga yangi mutaxassis jalb qilishda shartnoma shartlari va KPI mezonlarini aniq belgilang. "
                    "Platformadagi shartnomalar bo'limi orqali xavfsiz kelishuv tuzishingiz mumkin."
                )
                action_url = "/contracts"
                reasoning = "Startap asoschilariga jamoa bilan ulush yoki oylik bo'yicha to'g'ri huquqiy kelishuv tuzishni eslatadi."
            else:
                title = "🚀 Mentor Ekotizimi: Haftalik Strategik Rivojlanish"
                subtitle = "Haftalik Tracker Tavsiyasi"
                message = (
                    "Ushbu haftada asosiy e'tiboringizni mahsulotingizning Unit-iqtisodiyotiga va "
                    "bozordagi dastlabki sinov natijalariga qarating. Savollaringiz bo'lsa mentorlik sessiyasi buyurtma qilishingiz mumkin."
                )
                action_url = "/mentor"
                reasoning = "Barcha startap asoschilarini faol mentorlik bilan qamrab olish va natijadorlikni oshirish uchun tuzildi."

        else:
            # Admin xabarnomalari
            if target_audience.upper() == "FOUNDER":
                if "investor" in clean_prompt or "pitch" in clean_prompt:
                    title = "🔥 Investorlar Nigohida: Pitch Deckingizni Yangilang!"
                    subtitle = "DevStartBridge AI Tahlil"
                    message = (
                        "Platformamizdagi venchur investorlar yangi istiqbolli startaplarni ko'rib chiqmoqda. "
                        "Pitch Deck taqdimotingizni to'liq eksport qiling va loyihangizni birinchi o'ringa olib chiqing!"
                    )
                    action_url = "/pitch-deck"
                    reasoning = "Startapperlarni investorlar uchun taqdimot tayyorlashga undaydi va platforma konversiyasini oshiradi."
                elif "vakansiya" in clean_prompt or "ishchi" in clean_prompt or "mutaxassis" in clean_prompt:
                    title = "🤝 Loyihangizga Kuchli Mutaxassislar Kerakmi?"
                    subtitle = "Jamoa shakllantirish"
                    message = (
                        f"Platformada ayni paytda {specialists_count} dan ortiq faol dasturchi va dizaynerlar mavjud. "
                        "Yangi vakansiya e'lon qiling yoki mutaxassislar bazasidan to'g'ridan-to'g'ri taklif yuboring!"
                    )
                    action_url = "/specialists"
                    reasoning = "Asoschilarni yangi vakansiya ochishga va platformadagi mutaxassislarni ishga jalb qilishga undaydi."
                else:
                    title = "📈 Loyihangiz Ko'rsatkichlarini Yangilang!"
                    subtitle = "Startap Ekotizimi"
                    message = (
                        "Yangi haftada loyihangizning rivojlanish bosqichi, muammo va yechim tavsiflarini yangilang. "
                        "To'liq to'ldirilgan startaplar qidiruvda 3 barobar ko'proq ko'rinadi!"
                    )
                    action_url = "/projects"
                    reasoning = "Startap profillarini to'liq to'ldirish va tizimdagi loyihalar sifatini oshirishga yo'naltirilgan."

            elif target_audience.upper() == "SPECIALIST":
                title = "💼 Sizning Ko'nikmalaringizga Mos Yangi Loyihalar!"
                subtitle = "Vakansiyalar & Hamkorlik"
                message = (
                    f"DevStartBridge ekotizimida {total_projects} ta startap o'z jamoasiga iqtidorli mutaxassislarni qidirmoqda. "
                    "Profilingizni to'ldiring va loyihalarga birinchi bo'lib ariza topshiring!"
                )
                action_url = "/vacancies"
                reasoning = "Mutaxassislarni faol rezyume to'ldirishga va ochiq startap rollariga ariza yuborishga undaydi."

            elif target_audience.upper() == "INACTIVE":
                title = "👋 Sizni Platformada Kutmoqdamiz!"
                subtitle = "Yangi Imkoniyatlar"
                message = (
                    "Platformada yangi AI tahlillari, mentorlik dasturlari va investitsiya imkoniyatlari ishga tushirildi. "
                    "Profilingizga kiring va o'zingizga mos eng yangi yangiliklar bilan tanishing!"
                )
                action_url = "/"
                reasoning = "Uzoq vaqt kirmagan nofaol foydalanuvchilarning qayta kirish (retention) foizini oshiradi."

            else:
                # ALL / Barcha foydalanuvchilar
                if clean_prompt:
                    title = f"📢 Yangilik: {clean_prompt.capitalize()}"
                    subtitle = "DevStartBridge Rasmiy Xabari"
                    message = (
                        f"Hurmatli DevStartBridge foydalanuvchilari! {clean_prompt.capitalize()} bo'yicha platformamizda yangi imkoniyatlar yaratildi. "
                        "Batafsil ma'lumot olish uchun ilovadagi yangiliklar bilan tanishing."
                    )
                    action_url = "/"
                    reasoning = f"Admin tomonidan kiritilgan '{clean_prompt}' mavzusiga mos umumiy auditoriya xabari."
                else:
                    title = "⚡ DevStartBridge: Yangi Rivojlanish Bosqichi!"
                    subtitle = "Platforma E'loni"
                    message = (
                        f"Platformamizda {total_users} dan ortiq ishtirokchilar va {total_projects} ta innovatsion loyihalar birlashdi. "
                        "Bugunoq jamoangiz bilan yangi natijalarga erishing!"
                    )
                    action_url = "/"
                    reasoning = "Umumiy tarmoq effektini ko'rsatib, barcha ishtirokchilar motivatsiyasini mustahkamlaydi."

        return {
            "title": title,
            "subtitle": subtitle,
            "message": message,
            "action_url": action_url,
            "target_audience": target_audience,
            "project_id": project_id,
            "reasoning": reasoning,
            "estimated_reach": total_users if target_audience == "ALL" else (founders_count if target_audience == "FOUNDER" else specialists_count),
            "generated_at": datetime.utcnow().isoformat()
        }

    @classmethod
    def send_broadcast(
        cls,
        db: Session,
        title: str,
        message: str,
        subtitle: Optional[str] = "Xabarnoma",
        action_url: Optional[str] = "/",
        target_role: Optional[str] = "ALL",
        sender_id: Optional[int] = None,
        specific_user_ids: Optional[List[int]] = None
    ) -> Dict[str, Any]:
        """
        Xabarnomani bazaga (In-App Notification) yozadi va
        Firebase Cloud Messaging (FCM) orqali barcha qurilmalarga Push yuboradi.
        """
        # Foydalanuvchilarni aniqlash
        query = db.query(User).filter(User.is_active == True)
        if specific_user_ids:
            query = query.filter(User.id.in_(specific_user_ids))
        elif target_role and target_role.upper() != "ALL":
            try:
                role_enum = UserRole(target_role.upper())
                query = query.filter(User.role == role_enum)
            except ValueError:
                pass

        target_users = query.all()
        if not target_users:
            return {
                "success": False,
                "sent_count": 0,
                "message": "Belgilangan guruhda faol foydalanuvchilar topilmadi."
            }

        # 1. In-App Notifications (Bazaga saqlash)
        now = datetime.utcnow()
        db_notifications = []
        fcm_tokens = []

        for u in target_users:
            db_notifications.append(
                Notification(
                    user_id=u.id,
                    title=title.strip(),
                    subtitle=subtitle or "DevStart Xabarnoma",
                    message=message.strip(),
                    action_url=action_url or "/",
                    has_action=True,
                    is_read=False,
                    created_at=now
                )
            )
            if u.fcm_token:
                fcm_tokens.append(u.fcm_token)

        db.add_all(db_notifications)
        db.commit()

        # 2. Firebase Push Notifications yuborish
        fcm_result = {"success_count": 0, "failure_count": 0}
        if fcm_tokens:
            fcm_result = FirebaseNotificationService.send_multicast(
                tokens=fcm_tokens,
                title=title,
                body=message,
                data={
                    "action_url": action_url or "/",
                    "type": "broadcast",
                    "title": title
                }
            )
        else:
            # Agar individual tokenlar bo'lmasa, topic ga yuborish
            topic = "devstart_all" if target_role == "ALL" else f"devstart_{target_role.lower()}"
            FirebaseNotificationService.send_to_topic(
                topic=topic,
                title=title,
                body=message,
                data={"action_url": action_url or "/"}
            )
            fcm_result["topic_sent"] = topic

        return {
            "success": True,
            "sent_count": len(target_users),
            "db_saved_count": len(db_notifications),
            "fcm_push_stats": fcm_result,
            "message": f"Muvaffaqiyatli! {len(target_users)} ta foydalanuvchiga bildirishnoma yuborildi."
        }
