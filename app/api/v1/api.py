from fastapi import APIRouter
from app.api.v1.endpoints import (
    auth,
    onboarding,
    projects,
    vacancies,
    specialists,
    bookmarks,
    ai_analysis,
    invitations,
    chat,
    contracts,
    resources,
    notifications,
    profile,
    ai_assistant,
    blog,
    system,
    admin,
    moderation,
    mentor,
    i18n,
    canva,
    design_editor,
    presentations,
    support,
    payment,
)

api_router = APIRouter()

# Yagona Birlashgan API (Veb va Mobil uchun 1 ta umumiy API va 1 ta Swagger Hujjatlari)
api_router.include_router(auth.router)
api_router.include_router(onboarding.router)
api_router.include_router(projects.router)
api_router.include_router(vacancies.router)
api_router.include_router(specialists.router)
api_router.include_router(bookmarks.router)
api_router.include_router(chat.router)
api_router.include_router(contracts.router)
api_router.include_router(resources.router)
api_router.include_router(notifications.router)
api_router.include_router(profile.router)
api_router.include_router(ai_assistant.router)
api_router.include_router(blog.router)
api_router.include_router(ai_analysis.router)
api_router.include_router(invitations.router)
api_router.include_router(system.router)
api_router.include_router(admin.router)
api_router.include_router(moderation.router)
api_router.include_router(mentor.router, prefix="/mentor", tags=["Mentor Panel"])
api_router.include_router(i18n.router)
api_router.include_router(canva.router)
api_router.include_router(design_editor.router)
api_router.include_router(presentations.router)
api_router.include_router(support.router)
api_router.include_router(payment.router)
