from unittest.mock import MagicMock
from app.services.analytics_service import AnalyticsService
from app.services.llm_provider import OllamaProvider
from app.models.project import Project, ProjectRole, RoleStatus, ProjectStage
from app.models.user import User, SpecialistProfile, UserRole


def test_completeness_and_match_percentage():
    # 1. Startap to'liqligi testi
    mock_project = MagicMock(spec=Project)
    mock_project.id = 1
    mock_project.founder_id = 10
    mock_project.title = "EduPay Test"
    mock_project.description = "Talabalar uchun to'lov platformasi batafsil tavsif bilan."
    mock_project.category = "EdTech"
    mock_project.stage = ProjectStage.MVP
    mock_project.problem_statement = "Kontrakt to'lovlari qiyin va navbatlar ko'p."
    mock_project.solution_statement = "Yagona ilovada barcha kontrakt va to'lovlarni boshqarish."
    mock_project.target_audience = "Talabalar"
    mock_project.views_count = 150

    mock_db = MagicMock()
    # Vakansiyalar va arizalar
    role1 = MagicMock(spec=ProjectRole)
    role1.status = RoleStatus.VACANT
    role1.role_name = "Frontend dasturchi"
    role1.required_skills = ["react", "nextjs"]

    role2 = MagicMock(spec=ProjectRole)
    role2.status = RoleStatus.FILLED
    role2.role_name = "Backend dasturchi"
    role2.required_skills = ["python", "fastapi"]

    mock_db.query.return_value.filter.return_value.all.side_effect = [
        [role1, role2], # roles
        [],             # invitations
        []              # specialists
    ]

    metrics = AnalyticsService.calculate_startup_metrics(mock_db, mock_project)
    assert metrics["is_profile_complete"] is True
    assert metrics["completeness_score"] == 100
    assert metrics["views_count"] == 150
    assert metrics["vacant_roles_count"] == 1
    assert metrics["team_members_count"] == 1


def test_candidate_skill_matching():
    # 2. Nomzodning haqiqiy ko'nikma kesishmasi testi
    mock_user = MagicMock(spec=User)
    mock_user.id = 5
    mock_user.full_name = "Bobur Aliyev"

    mock_profile = MagicMock(spec=SpecialistProfile)
    mock_profile.user_id = 5
    mock_profile.title_role = "Frontend dasturchi"
    mock_profile.skills = ["React", "TypeScript", "Tailwind"]
    mock_profile.experience_level = "1-3 yil"
    mock_profile.bio = "Tajribali dasturchi 3 yillik portfolio bilan."
    mock_profile.cv_url = "/cv/bobur.pdf"

    mock_db = MagicMock()
    # Ochiq vakansiya: React va TypeScript talab qiladi
    v_role = MagicMock(spec=ProjectRole)
    v_role.status = RoleStatus.VACANT
    v_role.role_name = "Frontend dasturchi"
    v_role.required_skills = ["react", "typescript"]
    
    mock_project = MagicMock(spec=Project)
    mock_project.id = 101
    mock_project.title = "SmartEdu"
    mock_project.category = "EdTech"
    v_role.project = mock_project

    mock_db.query.return_value.filter.return_value.all.side_effect = [
        [v_role], # vacant roles
        []        # invitations
    ]

    c_metrics = AnalyticsService.calculate_candidate_metrics(mock_db, mock_user, mock_profile)
    assert c_metrics["is_profile_complete"] is True
    assert c_metrics["matched_startups_count"] == 1
    # 2 ta talab qilingan ko'nikmadan 2 tasi ham nomzodda bor -> 100% moslik
    assert c_metrics["matched_startups"][0]["match_percentage"] == 100.0


def test_hallucination_guard_rejects_unpermitted_numbers():
    # 3. AI javobidagi begona raqam/foizni rad etish
    provider = OllamaProvider()
    allowed_numbers = {"75", "150", "2", "1"} # Profil to'liqligi, ko'rishlar, vakansiyalar

    valid_response = {
        "summary": "Loyiha bo'yicha 150 ta ko'rish qayd etilgan va profil to'liqligi 75%.",
        "strengths": ["Jamoada 1 kishi bor", "Vakansiyalar soni 2 ta"],
        "weaknesses": ["Ko'rishlar 150 ta bilan cheklangan"],
        "recommendations": ["1. Reklamani kuchaytiring", "2. Jamoani kengaytiring"]
    }
    assert provider.validate_guard(valid_response, allowed_numbers) is True

    # Noto'g'ri raqam uydirgan javob: 999 yoki 45% (ruxsat berilmagan)
    hallucinated_response = {
        "summary": "Loyiha 999 ta mijozga ega va konversiya 45% ga yetdi.",
        "strengths": ["Kuchli tomon"],
        "weaknesses": ["Zaif tomon"],
        "recommendations": ["Tavsiya"]
    }
    assert provider.validate_guard(hallucinated_response, allowed_numbers) is False


def test_incomplete_empty_profile_no_fake_result():
    # 4. Bo'sh profilda soxta natija chiqmasligi
    mock_project = MagicMock(spec=Project)
    mock_project.id = 2
    mock_project.title = ""
    mock_project.description = ""
    mock_project.category = ""
    mock_project.problem_statement = ""
    mock_project.solution_statement = ""
    mock_project.target_audience = ""
    mock_project.stage = ProjectStage.IDEA
    mock_project.views_count = 0

    mock_db = MagicMock()
    mock_db.query.return_value.filter.return_value.all.return_value = []

    res = AnalyticsService.analyze_startup(mock_db, mock_project)
    assert res["status"] == "INCOMPLETE_PROFILE"
    assert res["ai_analysis"] is None
    assert "Tahlil uchun profilni to'ldiring" in res["message"]


def test_different_profiles_produce_different_metrics():
    # 5. Ikki xil profil ikki xil natija berishi
    mock_db = MagicMock()
    mock_db.query.return_value.filter.return_value.all.return_value = []

    p1 = MagicMock(spec=Project)
    p1.id = 10
    p1.title = "FinTech Pro"
    p1.description = "Banklar uchun innovatsion hisob-kitob tizimi."
    p1.category = "FinTech"
    p1.problem_statement = "O'tkazmalar kechikmoqda."
    p1.solution_statement = "Tezkor API integratsiyasi."
    p1.target_audience = "Banklar"
    p1.stage = ProjectStage.GROWTH
    p1.views_count = 500

    p2 = MagicMock(spec=Project)
    p2.id = 20
    p2.title = "SimpleBlog"
    p2.description = "Shaxsiy blog platformasi."
    p2.category = "Media"
    p2.problem_statement = "Yozish qiyin."
    p2.solution_statement = "Oddiy muharrir."
    p2.target_audience = "Mualliflar"
    p2.stage = ProjectStage.IDEA
    p2.views_count = 10

    res1 = AnalyticsService.analyze_startup(mock_db, p1)
    res2 = AnalyticsService.analyze_startup(mock_db, p2)

    assert res1["metrics"]["views_count"] == 500
    assert res2["metrics"]["views_count"] == 10
    assert res1["metrics"]["title"] != res2["metrics"]["title"]
    assert res1["ai_analysis"]["summary"] != res2["ai_analysis"]["summary"]


def test_authorization_user_cannot_access_other_users_project():
    # 6. Foydalanuvchi faqat O'Z loyihasi tahlilini ola oladi, boshqanikiga ruxsat yo'q
    from app.api.v1.endpoints.ai_analysis import get_startup_analysis
    mock_db = MagicMock()

    # User 1 (Asoschi A)
    user_a = MagicMock(spec=User)
    user_a.id = 101

    # Loyiha B (Asoschi B ga tegishli)
    # Query faqat Project.founder_id == current_user.id bo'yicha filter qiladi
    mock_db.query.return_value.filter.return_value.filter.return_value.order_by.return_value.first.return_value = None

    response = get_startup_analysis(project_id=999, lang="uz", accept_language=None, current_user=user_a, db=mock_db)
    assert response["status"] == "NOT_FOUND"
    assert "Sizda hali yaratilgan startap loyihasi yo'q" in response["message"]
