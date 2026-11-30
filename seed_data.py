import os
import logging
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.database import SessionLocal, Base, engine
from app.models.user import User, SpecialistProfile, UserRole, AvailabilityStatus
from app.models.project import Project, ProjectRole, ProjectStage, ProjectStatus, RolePriority, RoleStatus
from app.models.evaluation import ProjectEvaluation
from app.models.team import ShowcaseTeamMember
from app.models.faq import FAQItem
from app.models.partner import PartnerCompany
from app.models.visit import SiteVisit
from app.models.language import Language
from app.models.translation import Translation
from app.models.bookmark import Bookmark, BookmarkType
from app.models.chat import ChatChannel, ChatMessage, ChatType, MessageType
from app.models.contract import DigitalContract, ContractStatus, ContractPaymentType
from app.models.resource import ProjectResource, ResourceCategory
from app.models.notification import Notification
from app.models.ai_assistant import AIAssistantSession, AIAssistantMessage
from app.models.blog import BlogPost
from app.models.payment import PaymentSettings
from app.models.mentor import MentorProfile, MentorshipSession, MentorActionItem, StartupEvaluation, SessionStatus, EvaluationVerdict, ActionItemStatus
from app.services.security import get_password_hash

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def seed_database(db: Session):
    logger.info("Yagona ma'lumotlar bazasi jadvallarini yaratish...")
    Base.metadata.create_all(bind=engine)

    # 0. Rasmiy tillarni yaratish (uz, uz_cyrl, ru, en)
    if db.query(Language).count() == 0:
        logger.info("4 ta rasmiy til bazaga kiritilmoqda...")
        default_langs = [
            Language(code="uz", name="O'zbekcha", native_name="O'zbekcha", is_active=True, is_default=True, sort_order=1),
            Language(code="uz_cyrl", name="O'zbekcha (kirill)", native_name="Ўзбекча", is_active=True, is_default=False, sort_order=2),
            Language(code="ru", name="Ruscha", native_name="Русский", is_active=True, is_default=False, sort_order=3),
            Language(code="en", name="Inglizcha", native_name="English", is_active=True, is_default=False, sort_order=4),
        ]
        db.add_all(default_langs)
        db.commit()

    # 0.1. Yagona Super Admin foydalanuvchisi (+998934472477 / 20Muhammadsodiq11)
    super_admin = db.query(User).filter(User.phone == "+998934472477").first()
    if not super_admin:
        logger.info("Bosh Super Admin yaratilmoqda...")
        super_admin = User(
            phone="+998934472477",
            email="kozimovmuhammadsodiq4472477@gmail.com",
            hashed_password=get_password_hash("20Muhammadsodiq11"),
            first_name="Muhammadsodiq",
            last_name="Admin",
            full_name="Muhammadsodiq (Super Admin)",
            role=UserRole.SUPER_ADMIN,
            is_superuser=True,
            is_active=True,
            is_onboarded=True
        )
        db.add(super_admin)
        db.commit()
    else:
        super_admin.role = UserRole.SUPER_ADMIN
        super_admin.is_superuser = True
        super_admin.is_active = True
        super_admin.full_name = "Muhammadsodiq (Super Admin)"
        super_admin.hashed_password = get_password_hash("20Muhammadsodiq11")
        db.commit()

    # Boshqa barcha super adminlarni tozalash
    other_super_admins = db.query(User).filter(
        (User.role == UserRole.SUPER_ADMIN) | (User.is_superuser == True),
        User.phone != "+998934472477"
    ).all()
    for o in other_super_admins:
        db.delete(o)
    if other_super_admins:
        db.commit()


    # 0.2. Demo ma'lumotlar (faqat SEED_DEMO_DATA=true bo'lsa yuklanadi)
    seed_demo = os.getenv('SEED_DEMO_DATA', 'false').lower() in ('true', '1')
    if seed_demo:
        seed_demo_data(db)

    # 1. Platforma ko'rgazmali jamoasi ('JAMOA / Loyiha a'zolari' bloki)
    if db.query(ShowcaseTeamMember).count() == 0:
        logger.info("Ko'rgazmali jamoa a'zolari kiritilmoqda...")
        team_members = [
            ShowcaseTeamMember(
                full_name="Alisher Karimov",
                role_title="CEO",
                bio="Startap ekotizimi va mahsulot boshqaruvi bo'yicha 7+ yillik tajriba.",
                order=1
            ),
            ShowcaseTeamMember(
                full_name="Aziz Eshmatov",
                role_title="Lead Developer",
                bio="Python/FastAPI va AI integratsiyalari bo'yicha yetakchi dasturchi.",
                order=2
            ),
            ShowcaseTeamMember(
                full_name="Dilnoza Rahimova",
                role_title="UI/UX Designer",
                bio="Figma va Design System bo'yicha tajribali dizayner.",
                order=3
            ),
            ShowcaseTeamMember(
                full_name="Malika Saidova",
                role_title="Product Designer",
                bio="Foydalanuvchi tajribasi (UX) va vizual brending bo'yicha mutaxassis.",
                order=4
            ),
        ]
        db.add_all(team_members)
        db.commit()

    # 2. Ko'p beriladigan savollar (FAQ - 6 ta to'liq savol)
    if db.query(FAQItem).count() < 6:
        db.query(FAQItem).delete()
        logger.info("FAQ savollari kiritilmoqda...")
        faqs = [
            FAQItem(
                question="DevStartBridge bepulmi?",
                answer="Ha, MVP davrida barcha asosiy funksiyalar — AI baho, rol-xarita va takliflar — to'liq bepul.",
                category="Platforma",
                order=1
            ),
            FAQItem(
                question="AI loyihani qanday baholaydi?",
                answer="AI loyihani 4 asosiy mezon bo'yicha baholaydi: g'oya unikalligi (8/10), muammo dolzarbligi (8/10), bozordagi ehtiyoj (3/10) va texnik imkoniyatlar (7/10).",
                category="AI Baholash",
                order=2
            ),
            FAQItem(
                question="Mutaxassis sifatida nima qilishim kerak?",
                answer="Rolingizni tanlang (Frontend, Backend, Dizayner), tajriba va ko'nikmalaringizni kiritasiz. Tizim sizga mos bo'lgan eng qiziqarli startap takliflarini taqdim etadi.",
                category="Mutaxassislar",
                order=3
            ),
            FAQItem(
                question="G'oyam o'g'irlanmaydimi?",
                answer="Maxfiylik tizimi asosida ma'lumotlaringiz faqat siz tanlagan doirada va faqat tasdiqlangan mutaxassislarga ko'rinadi.",
                category="Xavfsizlik",
                order=4
            ),
            FAQItem(
                question="Moslik foizi nimani anglatadi?",
                answer="Sizning ko'nikmalaringiz, tajribangiz va loyihaning talab etilayotgan 'Rol-xarita'si o'rtasidagi AI tomonidan hisoblangan o'xshashlik darajasini bildiradi.",
                category="Matchmaking",
                order=5
            ),
            FAQItem(
                question="Qaysi sohalar qo'llab-quvvatlanadi?",
                answer="Platformada IT, Edtech, Fintech, Sun'iy intellekt (AI/ML), SaaS, E-commerce, HealthTech, Agrotech va boshqa barcha innovatsion startap yo'nalishlari to'liq qo'llab-quvvatlanadi.",
                category="Sohalar",
                order=6
            ),
        ]
        db.add_all(faqs)
        db.commit()

    # 7. Platforma Rasmiy Hamkor Kompaniyalari (8 ta yirik hamkor)
    if db.query(PartnerCompany).count() == 0:
        logger.info("8 ta hamkor kompaniyalar kiritilmoqda...")
        partners = [
            PartnerCompany(
                name="IT Park Uzbekistan",
                category="Texnopark",
                logo_url="/web/uploads/partner_itpark.svg",
                website_url="https://it-park.uz",
                description="O'zbekiston IT ekotizimi va startaplar xabi",
                order=1,
                is_active=True
            ),
            PartnerCompany(
                name="AloqaVentures",
                category="Venchur fond",
                logo_url="/web/uploads/partner_aloqaventures.svg",
                website_url="https://aloqaventures.uz",
                description="Erta bosqichdagi startaplar uchun korporativ venchur investitsiya fondi",
                order=2,
                is_active=True
            ),
            PartnerCompany(
                name="Plug and Play Uzbekistan",
                category="Akselerator",
                logo_url="/web/uploads/partner_plugandplay.svg",
                website_url="https://plugandplaytechcenter.com",
                description="Xalqaro innovatsiya platformasi va global akselerator",
                order=3,
                is_active=True
            ),
            PartnerCompany(
                name="Raqamli Texnologiyalar Vazirligi",
                category="Davlat hamkori",
                logo_url="/web/uploads/partner_digital.svg",
                website_url="https://digital.uz",
                description="Raqamli iqtisodiyot va IT sohasini rivojlantirish",
                order=4,
                is_active=True
            ),
            PartnerCompany(
                name="INNO Texnopark",
                category="Texnopark",
                logo_url="/web/uploads/partner_inno.svg",
                website_url="https://inno-texnopark.uz",
                description="Innovatsion g'oyalar va ilmiy-amaliy loyihalar markazi",
                order=5,
                is_active=True
            ),
            PartnerCompany(
                name="Astana Hub",
                category="Mintaqaviy hamkor",
                logo_url="/web/uploads/partner_astanahub.svg",
                website_url="https://astanahub.com",
                description="Markaziy Osiyodagi eng yirik xalqaro texnopark",
                order=6,
                is_active=True
            ),
            PartnerCompany(
                name="Uzum Ekotizimi",
                category="Fintex & Savdo",
                logo_url="/web/uploads/partner_uzum.svg",
                website_url="https://uzum.uz",
                description="Milliy raqamli ekotizim, marketpleys va to'lov xizmatlari",
                order=7,
                is_active=True
            ),
            PartnerCompany(
                name="Yandex Cloud",
                category="Bulutli xizmatlar",
                logo_url="/web/uploads/partner_yandex.svg",
                website_url="https://cloud.yandex.ru",
                description="Startaplar uchun yuqori unumdor bulutli infratuzilma",
                order=8,
                is_active=True
            ),
        ]
        db.add_all(partners)
        db.commit()
        logger.info("8 ta hamkor kompaniya bazaga muvaffaqiyatli saqlandi.")

    # 12. Boshlang'ich To'lov va Pro ta'rif sozlamalari
    if db.query(PaymentSettings).count() == 0:
        logger.info("Boshlang'ich to'lov va Pro ta'rif sozlamalari kiritilmoqda...")
        default_pay_settings = PaymentSettings(
            card_number="8600 5304 9182 7401",
            card_holder="DEVSTARTBRIDGE PLATFORM",
            bank_name="Kapitalbank ATB",
            monthly_price=50000,
            discount_active=True,
            discount_percent=20,
            discount_price=40000,
            promo_text="🔥 Yangi startaplar uchun aksiya: 20% chegirma!",
            is_active=True,
        )
        db.add(default_pay_settings)
        db.commit()
        logger.info("To'lov sozlamalari bazaga saqlandi.")


def seed_demo_data(db: Session):
    '''Demo foydalanuvchilar, loyihalar va test ma'lumotlari.'''
    logger.info("Demo ma'lumotlar kiritilmoqda...")
    # 0.2. DevStartBridge Menejeri (manager@devstart.uz / +998907777777 / ManagerPass123!)
    manager_user = db.query(User).filter(or_(User.email == "manager@devstart.uz", User.phone == "+998907777777")).first()
    if not manager_user:
        logger.info("DevStartBridge Menejeri yaratilmoqda...")
        manager_user = User(
            phone="+998907777777",
            email="manager@devstart.uz",
            hashed_password=get_password_hash("ManagerPass123!"),
            first_name="DevStart",
            last_name="Menejer",
            full_name="DevStartBridge Menejeri",
            role=UserRole.MANAGER,
            is_superuser=False,
            is_active=True,
            is_onboarded=True
        )
        db.add(manager_user)
        db.commit()
    else:
        manager_user.role = UserRole.MANAGER
        if not manager_user.phone:
            manager_user.phone = "+998907777777"
        db.commit()

    # 0.3. DevStartBridge Dasturchisi (dev@devstart.uz / +998908888888 / DevPass123!)
    dev_user = db.query(User).filter(or_(User.email == "dev@devstart.uz", User.phone == "+998908888888")).first()
    if not dev_user:
        logger.info("DevStartBridge Dasturchisi yaratilmoqda...")
        dev_user = User(
            phone="+998908888888",
            email="dev@devstart.uz",
            hashed_password=get_password_hash("DevPass123!"),
            first_name="DevStart",
            last_name="Dasturchi",
            full_name="DevStartBridge Dasturchisi",
            role=UserRole.DEVELOPER,
            is_superuser=False,
            is_active=True,
            is_onboarded=True
        )
        db.add(dev_user)
        db.commit()
    else:
        dev_user.role = UserRole.DEVELOPER
        if not dev_user.phone:
            dev_user.phone = "+998908888888"
        db.commit()

    # 3. Foydalanuvchilar (Bahodir Yo'lchiyev, Sardor Ergashev, Aziz Qosimov va boshqalar)
    founder = db.query(User).filter(or_(User.email == "founder@devstart.uz", User.phone == "+998912345789")).first()
    if not founder:
        logger.info("Asoschi yaratilmoqda...")
        founder = User(
            phone="+998912345789",
            email="founder@devstart.uz",
            hashed_password=get_password_hash("founder123"),
            first_name="Bahodir",
            last_name="Yo'lchiyev",
            full_name="Bahodir Yo'lchiyev",
            role=UserRole.FOUNDER,
            is_onboarded=True,
            bio="EduPay startapi asoschisi va boshqaruvchisi."
        )
        db.add(founder)
        db.commit()
        db.refresh(founder)

    # Mutaxassis 1: Sardor Ergashev (Product designer • 5+ yil)
    sardor = db.query(User).filter(or_(User.email == "sardor@devstart.uz", User.phone == "+998901111111")).first()
    if not sardor:
        sardor = User(
            phone="+998901111111",
            email="sardor@devstart.uz",
            hashed_password=get_password_hash("spec123"),
            first_name="Sardor",
            last_name="Ergashev",
            full_name="Sardor Ergashev",
            role=UserRole.SPECIALIST,
            is_onboarded=True
        )
        db.add(sardor)
        db.commit()
        db.refresh(sardor)

    sardor_prof = db.query(SpecialistProfile).filter(SpecialistProfile.user_id == sardor.id).first()
    if not sardor_prof:
        sardor_prof = SpecialistProfile(
            user_id=sardor.id,
            title_role="Frontend dasturchi",
            experience_level="1+ yil",
            experience_years=1.5,
            work_condition="Masofaviy",
            skills=["No-code", "HTML", "SQLite", "NextJS", "ReactJS", "Bun", "npm"],
            bio="1 yildan ortiq tajribaga ega frontend dasturchiman. Zamonaviy veb-ilovalar, qulay foydalanuvchi interfeyslari (UI/UX) va moslashuvchan dizaynlarni yaratishga ixtisoslashganman.",
            cv_url="/downloads/Aziz_Eshmatov_CV.pdf",
            cv_filename="Rezyume",
            rating=5.0,
            completed_projects_count=14
        )
        db.add(sardor_prof)
        db.commit()

    # Mutaxassis 2: Aziz Qosimov (Frontend dasturchi - Shartnoma kandidati)
    aziz = db.query(User).filter(or_(User.email == "aziz.qosimov@devstart.uz", User.phone == "+998902222222")).first()
    if not aziz:
        aziz = User(
            phone="+998902222222",
            email="aziz.qosimov@devstart.uz",
            hashed_password=get_password_hash("spec123"),
            first_name="Aziz",
            last_name="Qosimov",
            full_name="Aziz Qosimov",
            role=UserRole.SPECIALIST,
            is_onboarded=True
        )
        db.add(aziz)
        db.commit()
        db.refresh(aziz)

    aziz_prof = db.query(SpecialistProfile).filter(SpecialistProfile.user_id == aziz.id).first()
    if not aziz_prof:
        aziz_prof = SpecialistProfile(
            user_id=aziz.id,
            title_role="Frontend dasturchi",
            experience_level="1-3 yil",
            experience_years=2.5,
            work_condition="Masofaviy",
            skills=["React", "NextJS", "TypeScript", "Tailwind CSS"],
            bio="Frontend bo'yicha React va NextJS dasturchisi.",
            cv_url="/downloads/Aziz_Eshmatov_CV.pdf",
            cv_filename="Aziz_Qosimov_CV.pdf",
            rating=4.9,
            completed_projects_count=8
        )
        db.add(aziz_prof)
        db.commit()

    # Mutaxassis 3: Baxtiyor E. (Backend developer - EduPay jamoasi)
    baxtiyor = db.query(User).filter(or_(User.email == "baxtiyor@devstart.uz", User.phone == "+998903333333")).first()
    if not baxtiyor:
        baxtiyor = User(
            phone="+998903333333",
            email="baxtiyor.spec@devstart.uz",
            hashed_password=get_password_hash("spec123"),
            first_name="Baxtiyor",
            last_name="E.",
            full_name="Baxtiyor E.",
            role=UserRole.SPECIALIST,
            is_onboarded=True
        )
        db.add(baxtiyor)
        db.commit()
        db.refresh(baxtiyor)

    baxtiyor_prof = db.query(SpecialistProfile).filter(SpecialistProfile.user_id == baxtiyor.id).first()
    if not baxtiyor_prof:
        baxtiyor_prof = SpecialistProfile(
            user_id=baxtiyor.id,
            title_role="Backend developer",
            experience_level="3-6 yil",
            experience_years=3.5,
            work_condition="Ofisda",
            skills=["FastAPI", "Python", "PostgreSQL", "Docker"],
            bio="EduPay backend tizimlari ishlab chiquvchisi.",
            rating=4.9,
            completed_projects_count=11
        )
        db.add(baxtiyor_prof)
        db.commit()

    # Mentor: Dr. Alisher Narzullayev (Senior Startup Advisor)
    mentor_user = db.query(User).filter(or_(User.email == "mentor@devstart.uz", User.phone == "+998907777777")).first()
    if not mentor_user:
        mentor_user = User(
            phone="+998907777777",
            email="mentor@devstart.uz",
            hashed_password=get_password_hash("mentor123"),
            first_name="Dr. Alisher",
            last_name="Narzullayev",
            full_name="Dr. Alisher Narzullayev",
            role=UserRole.MENTOR,
            is_onboarded=True,
            bio="10+ yillik IT mentor, venture builder va startup tracker."
        )
        db.add(mentor_user)
        db.commit()
        db.refresh(mentor_user)

    mentor_prof = db.query(MentorProfile).filter(MentorProfile.user_id == mentor_user.id).first()
    if not mentor_prof:
        mentor_prof = MentorProfile(
            user_id=mentor_user.id,
            title="Senior Startup Advisor & Tech Lead",
            company="Plug and Play / Silicon Valley Mentor",
            experience_years=8.0,
            expertise=["Go-to-Market", "FinTech", "EdTech", "AI Integration", "Pitching & Fundraising"],
            bio="10 dan ortiq startaplarning MVP bosqichidan investitsiya jalb qilishigacha yo'l ko'rsatgan maslahatchi.",
            hourly_rate=0.0,
            linkedin_url="https://linkedin.com/in/mentor-devstart",
            telegram_url="@devstart_mentor",
            calendar_url="https://calendly.com",
            rating=5.0,
            reviews_count=18
        )
        db.add(mentor_prof)
        db.commit()

    # 4. EduPay Startapi (Skrinshotlardagi asosiy loyiha)
    edupay = db.query(Project).filter(Project.title == "EduPay").first()
    if not edupay:
        edupay = Project(
            founder_id=founder.id,
            title="EduPay",
            tagline="O'quv markazlari va talabalar uchun to'lov platformasi",
            description=(
                "Muammo: talabalar to'lovlarini kuzatish qiyin. "
                "Yechim: yagona ilovada stipendiya, turar joy va o'quv to'lovlarini boshqarish. "
                "Banklar va universitetlar bilan integratsiya."
            ),
            problem_statement="Talabalar to'lovlarini kuzatish qiyin.",
            solution_statement="Yagona ilovada stipendiya, turar joy va o'quv to'lovlarini boshqarish. Banklar va universitetlar bilan integratsiya.",
            category="EdTech",
            categories_list=["EdTech", "FinTech", "SaaS", "HealthTech", "E-commerce"],
            target_audience="Talabalar",
            audiences_list=["Talabalar", "OTM'lar", "Bank"],
            stage=ProjectStage.IDEA,
            status=ProjectStatus.ACTIVE,
            is_public=True,
            mvp_duration_weeks=4
        )
        db.add(edupay)
        db.commit()
        db.refresh(edupay)

        # Mentor Sessiyasi (EduPay uchun)
        m_session = MentorshipSession(
            mentor_id=mentor_user.id,
            founder_id=founder.id,
            project_id=edupay.id,
            topic="EduPay: MVP arxitekturasi va Go-to-Market strategiyasi",
            meeting_date=datetime.utcnow() + timedelta(days=1, hours=3),
            duration_minutes=45,
            meeting_link="https://meet.google.com/dev-start-mentor",
            status=SessionStatus.CONFIRMED,
            founder_goals="Talabalar bazasini 1-oyda 1000 tagacha yetkazish va OTMlar bilan shartnoma tuzish yo'llari."
        )
        db.add(m_session)

        # Mentor Roadmap Vazifasi (Action Item)
        m_task1 = MentorActionItem(
            mentor_id=mentor_user.id,
            project_id=edupay.id,
            title="3 ta xususiy universitet mas'ullari bilan CustDev intervyusi o'tkazish",
            description="OTM to'lovlarini qabul qilishdagi asosiy muammolarni aniqlash.",
            due_date=datetime.utcnow() + timedelta(days=5),
            status=ActionItemStatus.IN_PROGRESS
        )
        m_task2 = MentorActionItem(
            mentor_id=mentor_user.id,
            project_id=edupay.id,
            title="FastAPI backend tizimida Click va Payme to'lov webhooklarini sinovdan o'tkazish",
            description="Tranzaksiyalarni avtomatlashtirish.",
            due_date=datetime.utcnow() + timedelta(days=8),
            status=ActionItemStatus.TODO
        )
        db.add_all([m_task1, m_task2])

        # Startap Diagnostikasi (Pitch Deck Evaluation)
        m_eval = StartupEvaluation(
            mentor_id=mentor_user.id,
            project_id=edupay.id,
            team_score=8.5,
            market_score=9.0,
            product_score=8.0,
            business_score=8.5,
            total_score=8.5,
            verdict=EvaluationVerdict.READY_FOR_INVESTMENT,
            strengths="Talabalar auditoriyasi aniq, to'lov tizimlari bilan integratsiya imkoniyati yuqori.",
            weaknesses="Universitetlar bilan rasmiy kelishuv muddati uzoq cho'zilishi mumkin.",
            recommendations="Avval xususiy o'quv markazlarida tezkor sinovdan o'tkazish tavsiya etiladi."
        )
        db.add(m_eval)
        db.commit()

        # EduPay AI Baholash (8/10, 8/10, 3/10, 7/10)
        edupay_eval = ProjectEvaluation(
            project_id=edupay.id,
            idea_uniqueness=8.0,
            problem_relevance=8.0,
            market_demand=3.0,
            technical_feasibility=7.0,
            overall_score=7.6,
            summary_text="AI tahlil natijasiga ko'ra EduPay g'oya unikalligi va muammo dolzarbligi yuqori darajada. Bozor raqobatbardoshligini oshirish uchun tezkor prototip talab etiladi.",
            strengths=[
                "Talabalar va ta'lim muassasalari uchun dolzarb og'riqli muammo.",
                "To'lov va stipendiyalarni markazlashgan boshqarish imkoniyati."
            ],
            weaknesses=[
                "Bozordagi mavjud bank ilovalari bilan to'g'ridan-to'g'ri integratsiya talab etiladi."
            ],
            recommendations=[
                "MVP davrini 4 haftada yakunlab, asosiy to'lov modulini ishga tushiring.",
                "Frontend dasturchi va UX/UI dizayner bilan jamoani to'ldiring."
            ]
        )
        db.add(edupay_eval)

        # EduPay Rollari
        role_fe = ProjectRole(
            project_id=edupay.id,
            role_name="Frontend dasturchi",
            priority=RolePriority.HIGH,
            experience_required="1-3 yil",
            required_skills=["React", "NextJS", "TypeScript"],
            description="Talabalar va universitetlar uchun zamonaviy veb va mobil interfeys.",
            status=RoleStatus.VACANT
        )
        role_be = ProjectRole(
            project_id=edupay.id,
            role_name="Backend dasturchi",
            priority=RolePriority.HIGH,
            experience_required="1-3 yil",
            required_skills=["FastAPI", "PostgreSQL", "Docker"],
            description="To'lov shlyuzlari va ma'lumotlar bazasi arxitekturasi.",
            status=RoleStatus.FILLED,
            assigned_specialist_id=baxtiyor.id
        )
        role_design = ProjectRole(
            project_id=edupay.id,
            role_name="UX/UI dizayner",
            priority=RolePriority.MEDIUM,
            experience_required="1-3 yil",
            required_skills=["Figma", "UX research", "User Testing"],
            description="Qulay to'lov va kabinet dizayni.",
            status=RoleStatus.VACANT
        )
        db.add_all([role_fe, role_be, role_design])
        db.commit()

        # 5. Raqamli Shartnoma (Digital Contract #324123 - Skrinshot 1 va 5)
        contract = DigitalContract(
            contract_number="#324123",
            created_by_role="SPECIALIST",
            project_id=edupay.id,
            founder_id=founder.id,
            specialist_id=aziz.id,
            role_title="Frontend dasturchi",
            responsibilities="React va Next.js'da to'lov sahifalarini yaratish. API integratsiyasi va moslashuvchan interfeys. Har hafta bajarilgan ishlarni taqdim etish.",
            work_shape="Masofaviy",
            weekly_hours=20,
            work_schedule="Moslashuvchan",
            start_date="01.11.2026",
            duration_months=12,
            payment_type=ContractPaymentType.MIXED,
            monthly_amount=3000000.0,
            equity_percentage=12.0,
            payment_method="Bank orqali",
            monthly_pay_day=5,
            equity_vesting="12 oyda, har oy 1%",
            equity_explanation="12% — EduPay loyihasidagi egalik ulushi. Bu foydadan foiz emas. Ulush har oy yakunida rasmiylashtiriladi.",
            clauses_deliverables="Aziz Qosimov React va Next.js'da to'lov sahifalarini yaratadi, API integratsiyasi va moslashuvchan interfeysni ta'minlaydi. Har hafta bajarilgan ishlar natijasini ko'rsatadi.",
            clauses_payment="EduPay oyiga 3 000 000 so'm to'laydi. 12% egalik ulushi 12 oy davomida har oy yakunida 1% dan rasmiylashtiriladi. To'lov shartlari faqat ikki tomon roziligi bilan o'zgaradi.",
            clauses_confidentiality="Loyiha doirasida ishlab chiqilgan barcha kodlar, dizaynlar va materiallar startap intellektual mulki hisoblanadi.",
            status=ContractStatus.PENDING
        )
        db.add(contract)
        db.commit()
        db.refresh(contract)

        # 6. Muloqot va Guruh Chati (EduPay guruhi va Aziz Eshmatov bilan shaxsiy chat)
        # Guruh chati: "EduPay guruhi"
        group_channel = ChatChannel(
            title="EduPay guruhi",
            chat_type=ChatType.GROUP,
            project_id=edupay.id,
            video_room_url="https://meet.devstart.uz/edupay-team"
        )
        db.add(group_channel)
        db.commit()
        db.refresh(group_channel)

        # Guruh xabarlari (Skrinshot 1 va 2)
        group_msgs = [
            ChatMessage(
                channel_id=group_channel.id,
                sender_id=founder.id,
                content="Assalomu alaykum EduPay jamoasi! Men Frontend developerman.",
                message_type=MessageType.TEXT
            ),
            ChatMessage(
                channel_id=group_channel.id,
                sender_id=None,
                content="Aziz Eshmatov guruhga qo'shildi",
                message_type=MessageType.SYSTEM
            ),
            ChatMessage(
                channel_id=group_channel.id,
                sender_id=founder.id,
                content="Salom! Vazifalar bajarildimi?",
                message_type=MessageType.TEXT
            ),
            ChatMessage(
                channel_id=group_channel.id,
                sender_id=baxtiyor.id,
                content="Bir nechta qo'shimcha savollarim bor",
                message_type=MessageType.TEXT
            ),
            ChatMessage(
                channel_id=group_channel.id,
                sender_id=baxtiyor.id,
                content="Savollar bo'lsa bemalol )",
                message_type=MessageType.TEXT
            ),
            ChatMessage(
                channel_id=group_channel.id,
                sender_id=baxtiyor.id,
                content="Loyiha taqdimot fayli",
                message_type=MessageType.FILE,
                file_name="Portfolio.pdf",
                file_size_kb=282.7,
                file_url="/downloads/Portfolio.pdf"
            ),
            ChatMessage(
                channel_id=group_channel.id,
                sender_id=None,
                content="Bugungi vazifalar:\n• Toshmat: loyihani ko'rib chiqish\n• Eshmat: PDF faylni tekshirish",
                message_type=MessageType.AI_BOT,
                is_ai_bot=True,
                deadline_text="Deadline: bugun 18:00"
            ),
            ChatMessage(
                channel_id=group_channel.id,
                sender_id=None,
                content="Portfolio.pdf faylini ko'rib chiqildi:\n• Sahifalar tartibi to'g'ri\n• Format to'g'ri",
                message_type=MessageType.AI_BOT,
                is_ai_bot=True,
                deadline_text="Deadline: bugun 18:00"
            ),
        ]
        db.add_all(group_msgs)

        # Shaxsiy chat: Aziz Qosimov bilan (Shartnoma bilan)
        direct_channel = ChatChannel(
            title="Aziz Qosimov",
            chat_type=ChatType.DIRECT,
            project_id=edupay.id,
            user1_id=founder.id,
            user2_id=aziz.id,
            video_room_url=f"https://meet.devstart.uz/room-{founder.id}-{aziz.id}"
        )
        db.add(direct_channel)
        db.commit()
        db.refresh(direct_channel)

        direct_msgs = [
            ChatMessage(
                channel_id=direct_channel.id,
                sender_id=aziz.id,
                content="Assalomu alaykum EduPay jamoasi! Men Frontend developerman. Jamoaga qo'shilmoqchiman. Portfolio: https://portfolio.com",
                message_type=MessageType.TEXT
            ),
            ChatMessage(
                channel_id=direct_channel.id,
                sender_id=founder.id,
                content="Salom! EduPay bo'yicha arizangiz uchun rahmat. Arizangizni ko'rib chiqdim.",
                message_type=MessageType.TEXT
            ),
            ChatMessage(
                channel_id=direct_channel.id,
                sender_id=aziz.id,
                content="Equity 12% va remote format zarur. Imkoni bormi?",
                message_type=MessageType.TEXT
            ),
            ChatMessage(
                channel_id=direct_channel.id,
                sender_id=founder.id,
                content="Ajoyib! Ha jamoaga qo'shilasiz. Rasmiy shartnomani yubordim, tasdiqlang.",
                message_type=MessageType.TEXT
            ),
            ChatMessage(
                channel_id=direct_channel.id,
                sender_id=founder.id,
                content="📄 EduPay loyihasi bo'yicha rasmiy Shartnoma (12% Equity + 3,000,000 so'm)",
                message_type=MessageType.CONTRACT,
                contract_id=contract.id
            ),
        ]
        db.add_all(direct_msgs)

        # 7. Resurslar (Resurslar ekrani - Skrinshot 2)
        resources = [
            ProjectResource(
                project_id=edupay.id,
                uploader_id=founder.id,
                file_name="Portfolio.pdf",
                category=ResourceCategory.DOCUMENT,
                file_size_kb=282.7,
                file_url="/downloads/Portfolio.pdf"
            ),
            ProjectResource(
                project_id=edupay.id,
                uploader_id=founder.id,
                file_name="image1.jpg",
                category=ResourceCategory.CODE,
                file_size_kb=282.7,
                file_url="/downloads/image1.jpg"
            ),
            ProjectResource(
                project_id=edupay.id,
                uploader_id=founder.id,
                file_name="ui-design.fig",
                category=ResourceCategory.FIGMA,
                file_size_kb=282.7,
                file_url="/downloads/ui-design.fig"
            ),
        ]
        db.add_all(resources)

        # 8. Bildirishnomalar (Yangi foydalanuvchilarda 0 ta, faqat real arizalar/hodisalarda yaratiladi)
        # Soxta mock bildirishnomalar olib tashlandi

        # 9. Saqlanganlar (Bookmarks)
        db.add(Bookmark(user_id=founder.id, item_type=BookmarkType.CANDIDATE, item_id=sardor_prof.id))
        db.add(Bookmark(user_id=aziz.id, item_type=BookmarkType.VACANCY, item_id=role_fe.id))

        # 10. AI Yordamchi suhbatlar tarixi (Skrinshot 5 - 'AI yordamchi' va 'Tarix')
        # Bugungi sessiyalar
        ai_s1 = AIAssistantSession(
            user_id=aziz.id,
            title="EduPay haqidagi nimadir",
            created_at=datetime.utcnow()
        )
        ai_s2 = AIAssistantSession(
            user_id=aziz.id,
            title="Portfolio yaxshilanishi",
            created_at=datetime.utcnow()
        )
        ai_s3 = AIAssistantSession(
            user_id=aziz.id,
            title="Ish topishga maslahat",
            created_at=datetime.utcnow()
        )
        # 1-oktyabr sessiyalari
        ai_s4 = AIAssistantSession(
            user_id=aziz.id,
            title="Boshqa noma'lum mavzu",
            created_at=datetime(2026, 10, 1, 14, 20)
        )
        ai_s5 = AIAssistantSession(
            user_id=aziz.id,
            title="Rivojlanish hqidagi suhbat bilan boshla...",
            created_at=datetime(2026, 10, 1, 11, 15)
        )
        # 28-sentyabr sessiyalari
        ai_s6 = AIAssistantSession(
            user_id=aziz.id,
            title="Rivojlanish hqidagi suhbat bilan boshla...",
            created_at=datetime(2026, 9, 28, 16, 45)
        )
        ai_s7 = AIAssistantSession(
            user_id=aziz.id,
            title="Boshqa noma'lum mavzu",
            created_at=datetime(2026, 9, 28, 9, 30)
        )
        db.add_all([ai_s1, ai_s2, ai_s3, ai_s4, ai_s5, ai_s6, ai_s7])
        db.commit()

        # Sessiya xabarlari
        ai_msgs = [
            AIAssistantMessage(
                session_id=ai_s1.id,
                role="user",
                content="Bir nechta qo'shimcha savollarim bor"
            ),
            AIAssistantMessage(
                session_id=ai_s1.id,
                role="assistant",
                content="Salom! Men loyihangiz bo'yicha yordam beraman: jamoa tarkibi, launch muddati, match tahlili yoki statuslar izohini so'rang."
            ),
            AIAssistantMessage(
                session_id=ai_s2.id,
                role="user",
                content="Portfolio yaxshilash haqida tavsiyalar ketma-ketligi"
            ),
            AIAssistantMessage(
                session_id=ai_s2.id,
                role="assistant",
                content="Portfolio yaxshilash ketma-ketligi:\n1. Real keyslar;\n2. Clean code va GitHub;\n3. Mos UI/UX dizaynlar."
            ),
        ]
        db.add_all(ai_msgs)

        # 11. Blog va Maqolalar (Skrinshot 4 - 'Blog' ekrani)
        blog_posts = [
            BlogPost(
                author_id=founder.id,
                author_name="Dr. Elena Rodriguez",
                author_role="Chief of Cardiology",
                author_avatar_url="/uploads/blog/elena.jpg",
                published_date="12.03.2026",
                title="Advancements in Minimally Invasive Cardiac Surgery and Patient Outcomes",
                summary="The shift towards robotic-assisted techniques is transforming surgical precision and improving patient outcomes significantly.",
                content="Full text regarding robotic surgery and technological outcomes in modern cardiology...",
                image_url="/uploads/blog/ecg_cardiac.jpg",
                tags=["HealthTech", "Robotics", "Surgery"],
                views_count=142
            ),
            BlogPost(
                author_id=founder.id,
                author_name="Alisher Karimov",
                author_role="Startap koordinatori",
                published_date="15.03.2026",
                title="Startaplarda MVP yaratish va jamoani shakllantirish bo'yicha qo'llanma",
                summary="G'oyadan birinchi foydalanuvchilargacha bo'lgan yo'lda jamoa tarkibi va mos texnik arxitektura tanlash sirlari.",
                content="MVP ishlab chiqishda eng muhim narsa tezkor prototiplash va mijozlar fikrini o'rganishdir...",
                image_url="/uploads/blog/startup_mvp.jpg",
                tags=["Startups", "MVP", "DevStart"],
                views_count=320
            ),
            BlogPost(
                author_id=aziz.id,
                author_name="Aziz Eshmatov",
                author_role="Lead Developer",
                published_date="20.03.2026",
                title="FastAPI va PostgreSQL bilan yuqori yuklamali arxitektura qurish",
                summary="Asinxron endpointlar, ma'lumotlar bazasi optimallashtirish va optimal xavfsizlik choralari.",
                content="FastAPI microservice arxitekturasi va korxona darajasidagi ma'lumotlar bazasi boshqaruvi...",
                image_url="/uploads/blog/fastapi_arch.jpg",
                tags=["Backend", "FastAPI", "Python"],
                views_count=215
            ),
        ]
        db.add_all(blog_posts)

        db.commit()
        logger.info("Yagona tizimning barcha ma'lumotlari (Chat, Shartnomalar, Resurslar, Bildirgi, Profil, AI Yordamchi, Blog) muvaffaqiyatli kiritildi!")


if __name__ == "__main__":
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()


