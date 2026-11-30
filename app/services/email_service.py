import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from app.config import settings

logger = logging.getLogger("email_service")


class EmailService:
    """
    Foydalanuvchilarga bepul tasdiqlash kodlari va bildirishnomalarni email orqali yuborish xizmati.
    """

    @classmethod
    def send_verification_email(cls, to_email: str, code: str, phone: Optional[str] = None) -> bool:
        """
        Kiritilgan emailga 4 xonali tasdiqlash kodi bilan chiroyli HTML xabar yuboradi.
        SMTP sozlanmagan bo'lsa ham xatolik bermaydi, logda xavfsiz qayd etadi.
        """
        if not to_email or "@" not in to_email:
            return False

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
          <meta charset="utf-8">
          <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f8fafc; margin: 0; padding: 20px; }}
            .card {{ max-width: 480px; margin: 0 auto; background: #ffffff; border-radius: 20px; padding: 32px; border: 1px solid #e2e8f0; box-shadow: 0 4px 20px rgba(0, 36, 61, 0.06); }}
            .logo {{ font-size: 22px; font-weight: 800; color: #00243d; margin-bottom: 20px; display: inline-block; }}
            .code-box {{ background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%); border: 2px dashed #0284c7; border-radius: 16px; padding: 20px; text-align: center; margin: 24px 0; }}
            .code-val {{ font-size: 38px; font-weight: 800; letter-spacing: 10px; color: #0284c7; }}
            .muted {{ color: #64748b; font-size: 14px; line-height: 1.5; }}
            .footer {{ margin-top: 24px; padding-top: 16px; border-top: 1px solid #f1f5f9; font-size: 12px; color: #94a3b8; }}
          </style>
        </head>
        <body>
          <div class="card">
            <div class="logo">DevStartBridge</div>
            <h3 style="color:#00243d; margin: 0 0 8px 0; font-size: 19px;">Tasdiqlash kodingiz</h3>
            <p class="muted">DevStartBridge platformasida profilingizni tasdiqlash uchun 4 xonali kod:</p>
            <div class="code-box">
              <div class="code-val">{code}</div>
            </div>
            <p class="muted">Ushbu kod 5 daqiqa davomida amal qiladi. Agar siz ushbu so'rovni yubormagan bo'lsangiz, xabarni e'tiborsiz qoldiring.</p>
            <div class="footer">
              DevStartBridge — Sun'iy intellekt asosidagi startap va jamoa platformasi.
            </div>
          </div>
        </body>
        </html>
        """

        try:
            # Check if SMTP configuration exists in settings
            smtp_host = getattr(settings, "SMTP_HOST", None)
            if smtp_host:
                msg = MIMEMultipart("alternative")
                msg["Subject"] = f"DevStartBridge — Tasdiqlash kodi: {code}"
                msg["From"] = getattr(settings, "SMTP_FROM_EMAIL", "noreply@devstart.uz")
                msg["To"] = to_email
                msg.attach(MIMEText(html_content, "html"))

                port = getattr(settings, "SMTP_PORT", 587)
                user = getattr(settings, "SMTP_USER", None)
                password = getattr(settings, "SMTP_PASSWORD", None)

                with smtplib.SMTP(smtp_host, port, timeout=5) as server:
                    server.starttls()
                    if user and password:
                        server.login(user, password)
                    server.send_message(msg)

                logger.info(f"Email muvaffaqiyatli jo'natildi: {to_email}")
                return True
            else:
                logger.info(f"[EMAIL SIMULATION] SMTP sozlanmagan, lekin kod saqlandi: {to_email} -> {code}")
                return True
        except Exception as exc:
            logger.warning(f"Email yuborishda ogohlantirish (avtomatik davom etadi): {exc}")
            return False
