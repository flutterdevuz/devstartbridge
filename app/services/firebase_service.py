import os
import logging
from typing import List, Dict, Any, Optional

import firebase_admin
from firebase_admin import credentials, messaging

logger = logging.getLogger(__name__)

SERVICE_ACCOUNT_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "firebase_service_account.json"
)

# Agar backend papkasida bo'lmasa, Downloads papkasidan qidirish
FALLBACK_SERVICE_ACCOUNT_PATH = r"c:\Users\mobil\Downloads\devstartbridge-firebase-adminsdk-fbsvc-9b2d3c38b7.json"


class FirebaseNotificationService:
    _initialized = False

    @classmethod
    def initialize(cls) -> bool:
        if cls._initialized:
            return True

        key_path = None
        if os.path.exists(SERVICE_ACCOUNT_PATH):
            key_path = SERVICE_ACCOUNT_PATH
        elif os.path.exists(FALLBACK_SERVICE_ACCOUNT_PATH):
            key_path = FALLBACK_SERVICE_ACCOUNT_PATH

        if not key_path:
            logger.warning("Firebase service account fayli topilmadi. Push bildirishnomalar simulyatsiya qilinadi.")
            return False

        try:
            if not firebase_admin._apps:
                cred = credentials.Certificate(key_path)
                firebase_admin.initialize_app(cred)
                logger.info("Firebase Admin SDK muvaffaqiyatli ishga tushirildi (devstartbridge).")
            cls._initialized = True
            return True
        except Exception as e:
            logger.error(f"Firebase Admin SDK ni ishga tushirishda xatolik: {e}")
            return False

    @classmethod
    def is_available(cls) -> bool:
        if not cls._initialized:
            return cls.initialize()
        return True

    @classmethod
    def send_to_token(
        cls,
        token: str,
        title: str,
        body: str,
        data: Optional[Dict[str, str]] = None
    ) -> bool:
        """Alohida bir qurilma (FCM token) ga push bildirishnoma yuborish."""
        if not token:
            return False

        if not cls.is_available():
            logger.info(f"[Firebase Simulyatsiya] Push to {token[:12]}...: '{title}' - '{body}'")
            return True

        try:
            safe_data = {str(k): str(v) for k, v in (data or {}).items()}
            message = messaging.Message(
                notification=messaging.Notification(
                    title=title,
                    body=body,
                ),
                data=safe_data,
                token=token,
            )
            response = messaging.send(message)
            logger.info(f"Firebase push muvaffaqiyatli yuborildi: {response}")
            return True
        except Exception as e:
            logger.error(f"Firebase push yuborishda xatolik (token: {token[:10]}...): {e}")
            return False

    @classmethod
    def send_multicast(
        cls,
        tokens: List[str],
        title: str,
        body: str,
        data: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Bir nechta qurilma (FCM tokens) ga guruhli push bildirishnoma yuborish."""
        valid_tokens = [t for t in tokens if t and isinstance(t, str)]
        if not valid_tokens:
            return {"success_count": 0, "failure_count": 0, "message": "Tokens mavjud emas"}

        if not cls.is_available():
            logger.info(f"[Firebase Simulyatsiya] Multicast push to {len(valid_tokens)} users: '{title}'")
            return {"success_count": len(valid_tokens), "failure_count": 0, "simulated": True}

        try:
            safe_data = {str(k): str(v) for k, v in (data or {}).items()}
            # Firebase MulticastMessage 500 tagacha token qabul qiladi
            chunk_size = 500
            total_success = 0
            total_failure = 0

            for i in range(0, len(valid_tokens), chunk_size):
                batch_tokens = valid_tokens[i:i + chunk_size]
                message = messaging.MulticastMessage(
                    notification=messaging.Notification(
                        title=title,
                        body=body,
                    ),
                    data=safe_data,
                    tokens=batch_tokens,
                )
                response = messaging.send_each_for_multicast(message)
                total_success += response.success_count
                total_failure += response.failure_count

            return {
                "success_count": total_success,
                "failure_count": total_failure,
                "total": len(valid_tokens)
            }
        except Exception as e:
            logger.error(f"Firebase multicast push yuborishda xatolik: {e}")
            return {"success_count": 0, "failure_count": len(valid_tokens), "error": str(e)}

    @classmethod
    def send_to_topic(
        cls,
        topic: str,
        title: str,
        body: str,
        data: Optional[Dict[str, str]] = None
    ) -> bool:
        """Mavzu (Topic) bo'yicha obuna bo'lgan barcha qurilmalarga yuborish."""
        if not cls.is_available():
            logger.info(f"[Firebase Simulyatsiya] Topic '{topic}' push: '{title}' - '{body}'")
            return True

        try:
            safe_data = {str(k): str(v) for k, v in (data or {}).items()}
            message = messaging.Message(
                notification=messaging.Notification(
                    title=title,
                    body=body,
                ),
                data=safe_data,
                topic=topic,
            )
            response = messaging.send(message)
            logger.info(f"Firebase topic push ({topic}) yuborildi: {response}")
            return True
        except Exception as e:
            logger.error(f"Firebase topic push ({topic}) da xatolik: {e}")
            return False
