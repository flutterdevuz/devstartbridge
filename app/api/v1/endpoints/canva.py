from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.canva import CanvaIntegration, CanvaAuthState
from app.models.user import User
from app.schemas.canva import (
    CanvaConnectResponse,
    CanvaStatusResponse,
    CanvaCreateDesignRequest,
    CanvaExportRequest,
)
from app.services.canva_crypto import (
    generate_pkce_pair,
    generate_oauth_state,
    encrypt_token,
)
from app.services.canva_service import canva_service

router = APIRouter(tags=["Canva Connect Integratsiyasi"])


# ============================================================================
# 1. OAUTH 2.0 PKCE ENDPOINTS
# ============================================================================

@router.get(
    "/integrations/canva/connect",
    response_model=CanvaConnectResponse,
    summary="Canva OAuth 2.0 PKCE avtorizatsiya URL manzilini olish",
)
def get_canva_connect_url(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    1. code_verifier va code_challenge (S256) yaratadi.
    2. Xavfsiz random state yaratadi.
    3. state va verifier'ni foydalanuvchi bilan bog'lab DB'ga saqlaydi (15 min TTL).
    4. Canva ruxsat so'rash URL manzilini qaytaradi.
    """
    code_verifier, code_challenge = generate_pkce_pair()
    state = generate_oauth_state()
    expires_at = datetime.utcnow() + timedelta(minutes=15)

    # Eski holat bo'lsa tozalash
    db.query(CanvaAuthState).filter(CanvaAuthState.user_id == current_user.id).delete()

    auth_state = CanvaAuthState(
        state=state,
        code_verifier=code_verifier,
        user_id=current_user.id,
        expires_at=expires_at,
    )
    db.add(auth_state)
    db.commit()

    authorize_url = canva_service.build_authorize_url(
        code_challenge=code_challenge,
        state=state,
    )

    return CanvaConnectResponse(
        authorize_url=authorize_url,
        state=state,
        code_challenge=code_challenge,
    )


@router.get(
    "/integrations/canva/callback",
    summary="Canva OAuth 2.0 qaytish (callback) manzili",
    response_class=HTMLResponse,
)
async def canva_oauth_callback(
    code: Optional[str] = Query(None),
    state: Optional[str] = Query(None),
    error: Optional[str] = Query(None),
    error_description: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """
    Canva foydalanuvchi tasdiqlagandan so'ng yo'naltiruvchi callback.
    Code va code_verifier orqali tokenlarni oladi, shifrlab DB'ga saqlaydi.
    """
    if error:
        return HTMLResponse(
            content=f"""
            <html>
                <body style="font-family:sans-serif; text-align:center; padding:50px;">
                    <h2 style="color:#ef4444;">Canva ulanishi rad etildi</h2>
                    <p>{error_description or error}</p>
                    <p>Ilovaga qaytishingiz mumkin.</p>
                </body>
            </html>
            """,
            status_code=400,
        )

    if not code or not state:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Canva code yoki state parametri yetishmaydi.",
        )

    auth_state = db.query(CanvaAuthState).filter(CanvaAuthState.state == state).first()
    if not auth_state:
        return HTMLResponse(
            content="""
            <html>
                <body style="font-family:sans-serif; text-align:center; padding:50px;">
                    <h2 style="color:#ef4444;">Xatolik: Autentifikatsiya holati topilmadi yoki muddati o'tgan</h2>
                    <p>Iltimos, ilovaga qaytib qaytadan ulanishga urinib ko'ring.</p>
                </body>
            </html>
            """,
            status_code=400,
        )

    if auth_state.expires_at < datetime.utcnow():
        db.delete(auth_state)
        db.commit()
        return HTMLResponse(
            content="""
            <html>
                <body style="font-family:sans-serif; text-align:center; padding:50px;">
                    <h2 style="color:#ef4444;">Avtorizatsiya muddati tugagan</h2>
                    <p>Iltimos, qaytadan ulanishni boshlang.</p>
                </body>
            </html>
            """,
            status_code=400,
        )

    # Tokenlarni Canva'dan olish
    token_data = await canva_service.exchange_code_for_tokens(
        code=code,
        code_verifier=auth_state.code_verifier,
    )

    access_token = token_data.get("access_token")
    refresh_token = token_data.get("refresh_token")
    expires_in = token_data.get("expires_in", 14400)
    token_type = token_data.get("token_type", "Bearer")
    scope = token_data.get("scope", "")
    user_info = token_data.get("user") or {}

    encrypted_access = encrypt_token(access_token)
    encrypted_refresh = encrypt_token(refresh_token) if refresh_token else None
    expires_at = datetime.utcnow() + timedelta(seconds=expires_in)

    # Foydalanuvchining CanvaIntegratsiyasini saqlash yoki yangilash
    integration = db.query(CanvaIntegration).filter(
        CanvaIntegration.user_id == auth_state.user_id,
    ).first()

    if integration:
        integration.encrypted_access_token = encrypted_access
        integration.encrypted_refresh_token = encrypted_refresh
        integration.token_type = token_type
        integration.expires_at = expires_at
        integration.scope = scope
        integration.is_active = True
        if user_info.get("id"):
            integration.canva_user_id = str(user_info.get("id"))
        if user_info.get("display_name"):
            integration.canva_user_name = str(user_info.get("display_name"))
    else:
        integration = CanvaIntegration(
            user_id=auth_state.user_id,
            encrypted_access_token=encrypted_access,
            encrypted_refresh_token=encrypted_refresh,
            token_type=token_type,
            expires_at=expires_at,
            scope=scope,
            is_active=True,
            canva_user_id=str(user_info.get("id")) if user_info.get("id") else None,
            canva_user_name=str(user_info.get("display_name")) if user_info.get("display_name") else "Canva Foydalanuvchisi",
        )
        db.add(integration)

    # Vaqtincha state'ni o'chiramiz
    db.delete(auth_state)
    db.commit()

    return HTMLResponse(
        content="""
        <!DOCTYPE html>
        <html>
            <head>
                <meta charset="utf-8">
                <meta name="viewport" content="width=device-width, initial-scale=1">
                <title>Canva muvaffaqiyatli ulandi</title>
                <style>
                    body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #0F172A; color: #fff; display: flex; align-items: center; justify-content: center; height: 100vh; margin: 0; }
                    .card { background: #1E293B; border-radius: 20px; padding: 40px; text-align: center; max-width: 400px; box-shadow: 0 10px 25px rgba(0,0,0,0.5); }
                    .badge { background: #10B981; color: white; width: 64px; height: 64px; border-radius: 50%; display: flex; align-items: center; justify-content: center; margin: 0 auto 20px; font-size: 32px; }
                    h2 { margin: 0 0 10px; font-size: 22px; }
                    p { color: #94A3B8; font-size: 14px; line-height: 1.5; }
                    .btn { display: inline-block; margin-top: 20px; padding: 12px 24px; background: linear-gradient(135deg, #7D2AE8, #00C4CC); color: white; text-decoration: none; border-radius: 12px; font-weight: bold; }
                </style>
            </head>
            <body>
                <div class="card">
                    <div class="badge">✓</div>
                    <h2>Canva muvaffaqiyatli ulandi!</h2>
                    <p>Sizning Canva akkauntingiz DevStartBridge ilovasiga muvaffaqiyatli bog'landi. Endi dizaynlar va slaydlarni boshqarishingiz mumkin.</p>
                    <a class="btn" href="javascript:window.close();">Ilovaga qaytish</a>
                </div>
                <script>
                    setTimeout(function() {
                        try { window.close(); } catch(e){}
                    }, 3000);
                </script>
            </body>
        </html>
        """
    )


@router.post(
    "/integrations/canva/disconnect",
    summary="Canva akkauntini uzish (Disconnect)",
)
async def disconnect_canva(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Foydalanuvchi Canva tokenini bekor qilib, integratsiyani uzadi."""
    await canva_service.revoke_tokens(db, current_user.id)
    return {
        "success": True,
        "message": "Canva akkaunti muvaffaqiyatli uzildi.",
    }


@router.get(
    "/integrations/canva/status",
    response_model=CanvaStatusResponse,
    summary="Canva ulanish holatini tekshirish",
)
def get_canva_status(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Foydalanuvchining Canva akkaunti ulanganligini tekshiradi."""
    integration = db.query(CanvaIntegration).filter(
        CanvaIntegration.user_id == current_user.id,
        CanvaIntegration.is_active == True,
    ).first()

    if not integration:
        return CanvaStatusResponse(is_connected=False)

    return CanvaStatusResponse(
        is_connected=True,
        canva_user_name=integration.canva_user_name or "Canva Foydalanuvchisi",
        canva_user_id=integration.canva_user_id,
        connected_at=integration.created_at,
    )


# ============================================================================
# 2. CANVA PROXY ENDPOINTS (DESIGNS & EXPORT)
# ============================================================================

@router.post(
    "/canva/designs",
    summary="Yangi Canva dizayn yaratish (Designs API proxy)",
)
async def create_canva_design(
    request: CanvaCreateDesignRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Mobil ilova uchun Canva Designs API orqali yangi dizayn yaratish proxy'si.
    Foydalanuvchining shifrlangan tokenidan foydalanadi va Canva API'ga murojaat qiladi.
    """
    token = await canva_service.get_valid_access_token(db, current_user.id)
    result = await canva_service.create_design(
        access_token=token,
        title=request.title,
        design_type=request.design_type,
    )
    return result


@router.get(
    "/canva/designs",
    summary="Foydalanuvchining Canva dizaynlarini olish",
)
async def list_canva_designs(
    continuation: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Canva dizaynlari ro'yxatini yuklash."""
    token = await canva_service.get_valid_access_token(db, current_user.id)
    result = await canva_service.list_designs(
        access_token=token,
        continuation=continuation,
    )
    return result


@router.get(
    "/canva/designs/{design_id}",
    summary="Bitta Canva dizayn ma'lumotini olish",
)
async def get_canva_design(
    design_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    token = await canva_service.get_valid_access_token(db, current_user.id)
    result = await canva_service.get_design(
        access_token=token,
        design_id=design_id,
    )
    return result


@router.post(
    "/canva/designs/{design_id}/export",
    summary="Canva dizaynini eksport qilish (PDF/PNG/JPG)",
)
async def export_canva_design(
    design_id: str,
    request: CanvaExportRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Canva Exports API orqali eksport jarayonini boshlash."""
    token = await canva_service.get_valid_access_token(db, current_user.id)
    result = await canva_service.create_export_job(
        access_token=token,
        design_id=design_id,
        format_type=request.format,
    )
    return result


@router.get(
    "/canva/exports/{export_id}",
    summary="Eksport vazifasi holatini tekshirish",
)
async def get_export_status(
    export_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Eksport natijasi va yuklab olish havolalarini olish."""
    token = await canva_service.get_valid_access_token(db, current_user.id)
    result = await canva_service.get_export_status(
        access_token=token,
        export_id=export_id,
    )
    return result
