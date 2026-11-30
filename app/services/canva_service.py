import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
import httpx
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.config import settings
from app.models.canva import CanvaIntegration
from app.models.user import User
from app.services.canva_crypto import encrypt_token, decrypt_token

logger = logging.getLogger("devstartbridge.canva")


class CanvaService:
    def __init__(self):
        self.client_id = settings.CANVA_CLIENT_ID
        self.client_secret = settings.CANVA_CLIENT_SECRET
        self.redirect_uri = settings.CANVA_REDIRECT_URI
        self.scopes = settings.CANVA_SCOPES
        self.token_url = settings.CANVA_TOKEN_URL
        self.auth_url = settings.CANVA_AUTH_URL
        self.revoke_url = settings.CANVA_REVOKE_URL
        self.api_base = settings.CANVA_API_BASE

    def build_authorize_url(self, code_challenge: str, state: str) -> str:
        """Canva OAuth 2.0 PKCE ruxsat so'rash URL manzilini shakllantirish."""
        params = {
            "response_type": "code",
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "scope": self.scopes,
            "code_challenge": code_challenge,
            "code_challenge_method": "S256",
            "state": state,
        }
        query_string = "&".join(f"{k}={httpx.URL('', params={k: v}).query.decode('utf-8')}" for k, v in params.items())
        return f"{self.auth_url}?{query_string}"

    async def exchange_code_for_tokens(self, code: str, code_verifier: str, redirect_uri: Optional[str] = None) -> Dict[str, Any]:
        """
        Authorization Code va code_verifier'ni Canva token endpointiga yuborib,
        access_token va refresh_token olish.
        """
        target_redirect = redirect_uri or self.redirect_uri
        payload = {
            "grant_type": "authorization_code",
            "code_verifier": code_verifier,
            "code": code,
            "redirect_uri": target_redirect,
        }

        # Agar haqiqiy bo'lmagan test/demo client_id bo'lsa, client_secret kiritilmagan bo'lsa yoki kod test uchun bo'lsa
        if code.startswith("demo_code_") or not self.client_secret or self.client_id == "oc_devstartbridge_app":
            logger.info("Canva Sandbox/Simulyatsiya rejimida token generatsiya qilinmoqda...")
            return {
                "access_token": f"canva_at_demo_{datetime.utcnow().timestamp()}",
                "refresh_token": f"canva_rt_demo_{datetime.utcnow().timestamp()}",
                "token_type": "Bearer",
                "expires_in": 14400,
                "scope": self.scopes,
                "user": {"id": "canva_usr_demo_1", "display_name": "Canva Foydalanuvchisi"}
            }

        async with httpx.AsyncClient(timeout=15.0) as client:
            try:
                response = await client.post(
                    self.token_url,
                    auth=(self.client_id, self.client_secret),
                    headers={"Content-Type": "application/x-www-form-urlencoded"},
                    data=payload,
                )
                if response.status_code != 200:
                    logger.error(f"Canva token exchange failed: {response.status_code} - {response.text}")
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Canva token almashishda xatolik yuz berdi: {response.text}",
                    )
                return response.json()
            except httpx.RequestError as exc:
                logger.error(f"Canva token network error: {exc}")
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail="Canva serverlariga ulanishda tarmoq xatosi yuz berdi.",
                )

    async def refresh_access_token(self, db: Session, integration: CanvaIntegration) -> str:
        """Refresh token yordamida access tokenni avtomatik yangilash."""
        plain_refresh = decrypt_token(integration.encrypted_refresh_token)
        if not plain_refresh:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Canva refresh tokeni topilmadi. Qayta ulaning.",
            )

        # Demo rejim
        if plain_refresh.startswith("canva_rt_demo_"):
            new_access = f"canva_at_demo_{datetime.utcnow().timestamp()}"
            integration.encrypted_access_token = encrypt_token(new_access)
            integration.expires_at = datetime.utcnow() + timedelta(seconds=14400)
            db.commit()
            return new_access

        payload = {
            "grant_type": "refresh_token",
            "refresh_token": plain_refresh,
        }

        async with httpx.AsyncClient(timeout=15.0) as client:
            try:
                response = await client.post(
                    self.token_url,
                    auth=(self.client_id, self.client_secret),
                    headers={"Content-Type": "application/x-www-form-urlencoded"},
                    data=payload,
                )
                if response.status_code != 200:
                    logger.warning(f"Canva refresh failed ({response.status_code}): {response.text}")
                    integration.is_active = False
                    db.commit()
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Canva token muddati tugagan va yangilab bo'lmadi. Iltimos, Canva akkauntini qayta ulang.",
                    )
                data = response.json()
                new_access_token = data["access_token"]
                integration.encrypted_access_token = encrypt_token(new_access_token)
                if "refresh_token" in data:
                    integration.encrypted_refresh_token = encrypt_token(data["refresh_token"])
                expires_in = data.get("expires_in", 14400)
                integration.expires_at = datetime.utcnow() + timedelta(seconds=expires_in)
                db.commit()
                return new_access_token
            except httpx.RequestError as exc:
                logger.error(f"Canva refresh token network error: {exc}")
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail="Canva bilan bog'lanishda tarmoq xatosi yuz berdi.",
                )

    async def get_valid_access_token(self, db: Session, user_id: int) -> str:
        """
        Foydalanuvchining faol Canva access tokenini qaytaradi.
        Agar token muddati tugashiga 5 daqiqadan kam qolgan bo'lsa,
        avtomatik refresh qilinadi.
        """
        integration = db.query(CanvaIntegration).filter(
            CanvaIntegration.user_id == user_id,
            CanvaIntegration.is_active == True,
        ).first()

        if not integration:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ushbu foydalanuvchi uchun ulangan Canva akkaunti topilmadi. Avval Canva orqali tizimga kiring.",
            )

        # Token muddatini tekshirish (5 daqiqa bufer bilan)
        now = datetime.utcnow()
        if integration.expires_at and (integration.expires_at - timedelta(minutes=5)) <= now:
            logger.info(f"User {user_id} Canva token muddati tugamoqda. Avtomatik yangilanmoqda...")
            return await self.refresh_access_token(db, integration)

        plain_token = decrypt_token(integration.encrypted_access_token)
        if not plain_token:
            return await self.refresh_access_token(db, integration)
        return plain_token

    async def revoke_tokens(self, db: Session, user_id: int) -> bool:
        """Foydalanuvchi Canva tokenini bekor qilish va integratsiyani o'chirish."""
        integration = db.query(CanvaIntegration).filter(CanvaIntegration.user_id == user_id).first()
        if not integration:
            return True

        plain_access = decrypt_token(integration.encrypted_access_token)
        plain_refresh = decrypt_token(integration.encrypted_refresh_token)

        async with httpx.AsyncClient(timeout=10.0) as client:
            try:
                if plain_refresh and not plain_refresh.startswith("canva_rt_demo_"):
                    await client.post(
                        self.revoke_url,
                        auth=(self.client_id, self.client_secret),
                        headers={"Content-Type": "application/x-www-form-urlencoded"},
                        data={"token": plain_refresh},
                    )
                elif plain_access and not plain_access.startswith("canva_at_demo_"):
                    await client.post(
                        self.revoke_url,
                        auth=(self.client_id, self.client_secret),
                        headers={"Content-Type": "application/x-www-form-urlencoded"},
                        data={"token": plain_access},
                    )
            except Exception as e:
                logger.warning(f"Canva revoke API call error (proceeding to remove locally): {e}")

        db.delete(integration)
        db.commit()
        return True

    # ==================== CANVA PROXY ENDPOINTS ====================

    async def create_design(self, access_token: str, title: str, design_type: str = "presentation") -> Dict[str, Any]:
        """Canva Designs API orqali yangi dizayn yaratish."""
        if access_token.startswith("canva_at_demo_"):
            # Sandbox / Demo dizayn javobi
            design_id = f"DAFdemo_{int(datetime.utcnow().timestamp())}"
            return {
                "design": {
                    "id": design_id,
                    "title": title,
                    "urls": {
                        "edit_url": f"https://www.canva.com/design/{design_id}/edit",
                        "view_url": f"https://www.canva.com/design/{design_id}/view",
                    },
                    "thumbnail": {
                        "width": 1920,
                        "height": 1080,
                        "url": "https://picsum.photos/1920/1080"
                    },
                    "created_at": int(datetime.utcnow().timestamp()),
                    "updated_at": int(datetime.utcnow().timestamp())
                }
            }

        url = f"{self.api_base}/designs"
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        }
        body = {
            "design_type": {
                "type": "preset",
                "name": design_type or "presentation",
            },
            "title": title,
        }

        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.post(url, headers=headers, json=body)
            if resp.status_code not in [200, 201]:
                logger.error(f"Canva create design error ({resp.status_code}): {resp.text}")
                raise HTTPException(
                    status_code=resp.status_code,
                    detail=f"Canva dizayn yaratishda xatolik: {resp.text}",
                )
            return resp.json()

    async def list_designs(self, access_token: str, continuation: Optional[str] = None) -> Dict[str, Any]:
        """Foydalanuvchining Canva dizaynlarini olish."""
        if access_token.startswith("canva_at_demo_"):
            now_ts = int(datetime.utcnow().timestamp())
            return {
                "items": [
                    {
                        "id": "DAF_demo_pitch_deck",
                        "title": "Startap Pitch Deck Taqdimoti (Canva)",
                        "urls": {
                            "edit_url": "https://www.canva.com/design/DAF_demo_pitch_deck/edit",
                            "view_url": "https://www.canva.com/design/DAF_demo_pitch_deck/view",
                        },
                        "thumbnail": {
                            "width": 800,
                            "height": 450,
                            "url": "https://images.unsplash.com/photo-1557804506-669a67965ba0?w=800&auto=format&fit=crop&q=60"
                        },
                        "created_at": now_ts - 86400,
                        "updated_at": now_ts - 3600
                    },
                    {
                        "id": "DAF_demo_passport",
                        "title": "Loyiha Pasporti va Reja Slaydlari",
                        "urls": {
                            "edit_url": "https://www.canva.com/design/DAF_demo_passport/edit",
                            "view_url": "https://www.canva.com/design/DAF_demo_passport/view",
                        },
                        "thumbnail": {
                            "width": 800,
                            "height": 450,
                            "url": "https://images.unsplash.com/photo-1542744094-3a31f272c490?w=800&auto=format&fit=crop&q=60"
                        },
                        "created_at": now_ts - 172800,
                        "updated_at": now_ts - 7200
                    }
                ],
                "continuation": None
            }

        url = f"{self.api_base}/designs"
        params = {}
        if continuation:
            params["continuation"] = continuation

        headers = {"Authorization": f"Bearer {access_token}"}
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.get(url, headers=headers, params=params)
            if resp.status_code != 200:
                logger.error(f"Canva list designs error ({resp.status_code}): {resp.text}")
                raise HTTPException(
                    status_code=resp.status_code,
                    detail=f"Canva dizaynlarni yuklashda xatolik: {resp.text}",
                )
            return resp.json()

    async def get_design(self, access_token: str, design_id: str) -> Dict[str, Any]:
        """Aynan bitta dizayn ma'lumotini olish."""
        if access_token.startswith("canva_at_demo_"):
            return {
                "design": {
                    "id": design_id,
                    "title": "Demo Canva Slayd",
                    "urls": {
                        "edit_url": f"https://www.canva.com/design/{design_id}/edit",
                        "view_url": f"https://www.canva.com/design/{design_id}/view",
                    }
                }
            }

        url = f"{self.api_base}/designs/{design_id}"
        headers = {"Authorization": f"Bearer {access_token}"}
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.get(url, headers=headers)
            if resp.status_code != 200:
                raise HTTPException(
                    status_code=resp.status_code,
                    detail=f"Dizayn ma'lumotini olishda xatolik: {resp.text}",
                )
            return resp.json()

    async def create_export_job(self, access_token: str, design_id: str, format_type: str = "pdf") -> Dict[str, Any]:
        """Canva Exports API orqali eksport vazifasini boshlash (PDF/PNG/JPG)."""
        valid_formats = ["pdf", "png", "jpg"]
        fmt = format_type.lower()
        if fmt not in valid_formats:
            fmt = "pdf"

        if access_token.startswith("canva_at_demo_"):
            export_id = f"exp_demo_{int(datetime.utcnow().timestamp())}"
            # Test uchun to'g'ridan-to'g'ri tayyor export qaytarish
            return {
                "job": {
                    "id": export_id,
                    "status": "success",
                    "urls": [
                        f"https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf"
                    ]
                }
            }

        url = f"{self.api_base}/exports"
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        }
        body = {
            "design_id": design_id,
            "format": {
                "type": fmt
            }
        }

        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.post(url, headers=headers, json=body)
            if resp.status_code not in [200, 201]:
                logger.error(f"Canva create export error ({resp.status_code}): {resp.text}")
                raise HTTPException(
                    status_code=resp.status_code,
                    detail=f"Canva eksport qilishda xatolik: {resp.text}",
                )
            return resp.json()

    async def get_export_status(self, access_token: str, export_id: str) -> Dict[str, Any]:
        """Eksport holatini tekshirish."""
        if access_token.startswith("canva_at_demo_") or export_id.startswith("exp_demo_"):
            return {
                "job": {
                    "id": export_id,
                    "status": "success",
                    "urls": [
                        "https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf"
                    ]
                }
            }

        url = f"{self.api_base}/exports/{export_id}"
        headers = {"Authorization": f"Bearer {access_token}"}
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.get(url, headers=headers)
            if resp.status_code != 200:
                raise HTTPException(
                    status_code=resp.status_code,
                    detail=f"Eksport holatini olishda xatolik: {resp.text}",
                )
            return resp.json()


canva_service = CanvaService()
