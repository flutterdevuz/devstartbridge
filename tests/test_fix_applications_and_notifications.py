from unittest.mock import MagicMock
from fastapi import HTTPException
from app.models.user import User
from app.models.project import Project, ProjectRole, RoleStatus
from app.models.invitation import Invitation, InvitationStatus, InvitationType
from app.models.notification import Notification
from app.api.v1.endpoints.vacancies import apply_to_vacancy, ApplyVacancyRequest


def test_duplicate_application_rejected():
    # 1. Test: Bir arizani ikki marta yuborib bo'lmasligi
    mock_db = MagicMock()
    mock_user = MagicMock(spec=User)
    mock_user.id = 10
    mock_user.full_name = "Ali Valiyev"

    mock_role = MagicMock(spec=ProjectRole)
    mock_role.id = 5
    mock_role.role_name = "Frontend dasturchi"
    mock_role.project = MagicMock(spec=Project)
    mock_role.project.id = 100
    mock_role.project.founder_id = 99

    # DB dan rolni topadi
    mock_db.query.return_value.filter.return_value.first.side_effect = [
        mock_role,      # role
        MagicMock(),    # existing invitation topildi (alllaqachon ariza yuborilgan!)
    ]

    req = ApplyVacancyRequest(message="Yana bir bor ariza yuboryapman")

    raised = False
    try:
        apply_to_vacancy(vacancy_id=5, req=req, current_user=mock_user, db=mock_db)
    except HTTPException as e:
        raised = True
        assert e.status_code == 400
        assert "allaqachon" in e.detail

    assert raised is True, "Dublikat arizaga HTTPException(400) ko'tarilmadi!"


def test_notification_sent_only_to_founder():
    # 2. Test: Ariza yuborilganda faqat tegishli foydalanuvchiga (asoschiga) bildirishnoma kelishi
    mock_db = MagicMock()
    mock_user = MagicMock(spec=User)
    mock_user.id = 15
    mock_user.full_name = "Komil Rahimov"

    mock_project = MagicMock(spec=Project)
    mock_project.id = 200
    mock_project.title = "SmartAgro"
    mock_project.founder_id = 77  # Asoschi ID

    mock_role = MagicMock(spec=ProjectRole)
    mock_role.id = 8
    mock_role.role_name = "Python Backend"
    mock_role.project = mock_project

    # Role topiladi, existing_inv yo'q (None), specialist_profile yo'q (None)
    mock_db.query.return_value.filter.return_value.first.side_effect = [
        mock_role, # role
        None,      # existing_inv
        None       # spec_profile
    ]

    added_objects = []
    mock_db.add.side_effect = lambda obj: added_objects.append(obj)

    def mock_refresh(inv):
        inv.id = 123

    mock_db.refresh.side_effect = mock_refresh

    req = ApplyVacancyRequest(message="Arizamni qabul qiling")
    resp = apply_to_vacancy(vacancy_id=8, req=req, current_user=mock_user, db=mock_db)

    assert resp.project_title == "SmartAgro"

    # Notification qo'shilganini tekshirish
    notifications = [obj for obj in added_objects if isinstance(obj, Notification)]
    assert len(notifications) == 1
    notif = notifications[0]
    # Faqat asoschi ID siga jo'natilgan!
    assert notif.user_id == 77
    assert notif.user_id != mock_user.id
    assert "Komil Rahimov yangi ariza yubordi!" in notif.title
    assert "SmartAgro" in notif.subtitle


def test_new_user_has_zero_notifications():
    # 3. Test: Yangi akkauntda bildirishnoma 0 ta ekanligi
    mock_db = MagicMock()
    new_user = MagicMock(spec=User)
    new_user.id = 888

    # Yangi user uchun notifications bo'sh ro'yxat qaytaradi
    mock_db.query.return_value.filter.return_value.order_by.return_value.all.return_value = []

    from app.api.v1.endpoints.notifications import list_my_notifications
    res = list_my_notifications(current_user=new_user, db=mock_db)

    assert len(res) == 0
