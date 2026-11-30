import datetime
from typing import Dict, Any, List, Set, Optional
from sqlalchemy.orm import Session
from app.models.project import Project, ProjectRole, RoleStatus
from app.models.user import User, SpecialistProfile
from app.models.invitation import Invitation
from app.services.llm_provider import default_llm_provider


class AnalyticsService:

    @staticmethod
    def calculate_startup_metrics(db: Session, project: Project) -> Dict[str, Any]:
        """
        Startap bo'yicha bazadagi haqiqiy faktik ko'rsatkichlar va profil to'liqligi.
        """
        # 1. Profil to'liqligi hisobi
        fields_weights = {
            "title": (15, bool(project.title and project.title.strip())),
            "description": (25, bool(project.description and len(project.description.strip()) >= 20)),
            "category": (15, bool(project.category and project.category.strip())),
            "stage": (10, bool(project.stage)),
            "problem_statement": (15, bool(project.problem_statement and len(project.problem_statement.strip()) >= 10)),
            "solution_statement": (15, bool(project.solution_statement and len(project.solution_statement.strip()) >= 10)),
            "target_audience": (5, bool(project.target_audience and project.target_audience.strip()))
        }

        earned_points = sum(weight for weight, is_filled in fields_weights.values() if is_filled)
        missing_fields = [field for field, (_, is_filled) in fields_weights.items() if not is_filled]

        # Muhim maydonlar to'ldirilganmi?
        is_profile_complete = (
            fields_weights["title"][1] and
            fields_weights["description"][1] and
            fields_weights["category"][1]
        )

        # 2. Faoliyat va jamoa ko'rsatkichlari (Real ma'lumotlar bazasidan)
        roles = db.query(ProjectRole).filter(ProjectRole.project_id == project.id).all()
        filled_roles = [r for r in roles if r.status == RoleStatus.FILLED]
        vacant_roles = [r for r in roles if r.status == RoleStatus.VACANT]

        # Kelgan va yuborilgan arizalar
        invitations = db.query(Invitation).filter(Invitation.project_id == project.id).all()
        incoming_invitations = [inv for inv in invitations if inv.sender_id != project.founder_id]

        raw_views = getattr(project, "views_count", 0)
        views_count = int(raw_views) if isinstance(raw_views, (int, float, str)) and str(raw_views).isdigit() else 0

        # Vakansiyalar uchun bazadagi nomzodlarning mosligi
        all_vacant_skills = set()
        for r in vacant_roles:
            if isinstance(r.required_skills, list):
                all_vacant_skills.update([s.lower() for s in r.required_skills if isinstance(s, str)])

        specialists = db.query(SpecialistProfile).all()
        matching_candidates = []
        for sp in specialists:
            sp_skills = set([s.lower() for s in (sp.skills or []) if isinstance(s, str)])
            intersection = all_vacant_skills.intersection(sp_skills)
            if intersection:
                match_pct = round((len(intersection) / max(len(all_vacant_skills), 1)) * 100, 1)
                matching_candidates.append({
                    "specialist_id": sp.user_id,
                    "title_role": sp.title_role,
                    "match_percentage": match_pct,
                    "shared_skills": list(intersection)
                })

        matching_candidates.sort(key=lambda x: x["match_percentage"], reverse=True)

        data_points_count = (
            len([f for f, (_, is_filled) in fields_weights.items() if is_filled]) +
            len(roles) +
            len(invitations) +
            (1 if views_count > 0 else 0)
        )

        return {
            "project_id": project.id,
            "title": project.title,
            "category": project.category,
            "stage": str(project.stage.value if hasattr(project.stage, "value") else project.stage),
            "completeness_score": earned_points,
            "is_profile_complete": is_profile_complete,
            "missing_fields": missing_fields,
            "views_count": views_count,
            "incoming_applications_count": len(incoming_invitations),
            "total_roles_count": len(roles),
            "team_members_count": len(filled_roles),
            "vacant_roles_count": len(vacant_roles),
            "vacant_roles_list": [r.role_name for r in vacant_roles],
            "matching_candidates_count": len(matching_candidates),
            "top_matching_candidates": matching_candidates[:5],
            "data_points_count": data_points_count,
            "calculated_at": datetime.datetime.utcnow().isoformat()
        }

    @staticmethod
    def calculate_candidate_metrics(db: Session, user: User, profile: Optional[SpecialistProfile]) -> Dict[str, Any]:
        """
        Nomzod bo'yicha bazadagi haqiqiy ma'lumotlar va bozor talabiga moslik hisobi.
        """
        if not profile:
            return {
                "user_id": user.id,
                "full_name": user.full_name,
                "completeness_score": 10,
                "is_profile_complete": False,
                "missing_fields": ["title_role", "skills", "experience_level", "bio"],
                "data_points_count": 1,
                "calculated_at": datetime.datetime.utcnow().isoformat()
            }

        skills = [s.strip() for s in (profile.skills or []) if isinstance(s, str) and s.strip()]
        user_skills_set = set(s.lower() for s in skills)

        fields_weights = {
            "full_name": (15, bool(user.full_name and len(user.full_name.strip()) >= 3)),
            "title_role": (25, bool(profile.title_role and len(profile.title_role.strip()) >= 2)),
            "skills": (25, len(skills) >= 2),
            "experience_level": (15, bool(profile.experience_level)),
            "bio": (10, bool(profile.bio and len(profile.bio.strip()) >= 10)),
            "cv_url": (10, bool(profile.cv_url and profile.cv_url.strip()))
        }

        earned_points = sum(weight for weight, is_filled in fields_weights.values() if is_filled)
        missing_fields = [field for field, (_, is_filled) in fields_weights.items() if not is_filled]

        is_profile_complete = (
            fields_weights["title_role"][1] and
            len(skills) >= 1
        )

        # Bazadagi haqiqiy ochiq vakansiyalar bilan solishtirish
        vacant_roles = db.query(ProjectRole).filter(ProjectRole.status == RoleStatus.VACANT).all()
        matched_startups = []
        market_skills_counter: Dict[str, int] = {}

        for role in vacant_roles:
            proj = role.project
            if not proj:
                continue

            role_skills = [s.strip().lower() for s in (role.required_skills or []) if isinstance(s, str)]
            for rs in role_skills:
                market_skills_counter[rs] = market_skills_counter.get(rs, 0) + 1

            intersection = user_skills_set.intersection(role_skills)
            
            # Agar vakansiya ko'nikmalari ko'rsatilgan bo'lsa
            if role_skills:
                match_pct = round((len(intersection) / len(role_skills)) * 100, 1)
            else:
                # Agar ko'nikma ko'rsatilmagan bo'lsa, kasb nomi mosligiga qarab
                title_match = profile.title_role.lower() in role.role_name.lower() or role.role_name.lower() in profile.title_role.lower()
                match_pct = 70.0 if title_match else 30.0

            if match_pct >= 25.0:
                matched_startups.append({
                    "project_id": proj.id,
                    "project_title": proj.title,
                    "category": proj.category,
                    "role_name": role.role_name,
                    "match_percentage": match_pct,
                    "matched_skills": list(intersection),
                    "missing_skills": list(set(role_skills) - user_skills_set)
                })

        matched_startups.sort(key=lambda x: x["match_percentage"], reverse=True)

        # Nomzodda yo'q, lekin bozorda eng ko'p so'ralayotgan ko'nikmalar
        missing_market_skills = []
        for skill_name, count in sorted(market_skills_counter.items(), key=lambda x: x[1], reverse=True):
            if skill_name not in user_skills_set:
                missing_market_skills.append({"skill": skill_name, "demands_count": count})
            if len(missing_market_skills) >= 5:
                break

        # Ariza statistikasi
        user_invitations = db.query(Invitation).filter(
            (Invitation.recipient_id == user.id) | (Invitation.sender_id == user.id)
        ).all()

        data_points_count = len(skills) + len(matched_startups) + len(user_invitations) + 2

        return {
            "user_id": user.id,
            "full_name": user.full_name,
            "title_role": profile.title_role,
            "skills": skills,
            "completeness_score": earned_points,
            "is_profile_complete": is_profile_complete,
            "missing_fields": missing_fields,
            "matched_startups_count": len(matched_startups),
            "matched_startups": matched_startups[:5],
            "missing_market_skills": missing_market_skills,
            "total_applications": len(user_invitations),
            "data_points_count": data_points_count,
            "calculated_at": datetime.datetime.utcnow().isoformat()
        }

    @classmethod
    def analyze_startup(cls, db: Session, project: Project) -> Dict[str, Any]:
        """
        Startap tahlili:
        1. Bazadan hisoblangan statistika
        2. Hallucination-free AI sharhi (faqat statistikadagi raqamlar bilan)
        """
        metrics = cls.calculate_startup_metrics(db, project)

        if not metrics["is_profile_complete"]:
            return {
                "status": "INCOMPLETE_PROFILE",
                "message": "Tahlil uchun profilni to'ldiring.",
                "missing_fields": metrics["missing_fields"],
                "metrics": metrics,
                "ai_analysis": None,
                "ai_available": False
            }

        # Prompt tayyorlash
        system_instruction = (
            "Siz professional startap maslahatchisi va audit mutaxassisisiz. "
            "Quyida berilgan aniq hisoblangan ko'rsatkichlarga tayanib, loyihani tahlil qiling. "
            "QAT'IY QOIDA: Ma'lumotda ko'rsatilmagan yangi raqam, foiz, kompaniya yoki faktlarni aslo o'ylab topmang! "
            "Agar ma'lumot kam bo'lsa, buni aniq ko'rsating."
        )

        roles_str = ', '.join(metrics['vacant_roles_list']) if metrics['vacant_roles_list'] else "ochiq vakansiya yo'q"
        user_context = (
            f"Loyiha nomi: {metrics['title']}\n"
            f"Soha (Kategoriya): {metrics['category']}\n"
            f"Bosqich: {metrics['stage']}\n"
            f"Profil to'liqligi: {metrics['completeness_score']}%\n"
            f"Ko'rishlar soni: {metrics['views_count']}\n"
            f"Kelgan arizalar soni: {metrics['incoming_applications_count']}\n"
            f"Jamoa a'zolari: {metrics['team_members_count']} kishi\n"
            f"Ochiq vakansiyalar soni: {metrics['vacant_roles_count']} ta ({roles_str})\n"
            f"Bazadagi mos mutaxassislar soni: {metrics['matching_candidates_count']} nafar"
        )

        expected_numbers = {
            str(metrics["completeness_score"]),
            str(metrics["views_count"]),
            str(metrics["incoming_applications_count"]),
            str(metrics["team_members_count"]),
            str(metrics["vacant_roles_count"]),
            str(metrics["matching_candidates_count"])
        }

        ai_result = default_llm_provider.generate_analysis(
            system_instruction=system_instruction,
            user_context=user_context,
            expected_numbers=expected_numbers,
            temperature=0.1
        )

        if not ai_result:
            # Deterministic, fact-based xulosa (AI model o'chiq bo'lsa)
            ai_result = {
                "summary": (
                    f"'{metrics['title']}' loyihasi {metrics['stage']} bosqichida bo'lib, "
                    f"profil to'liqligi {metrics['completeness_score']}% ni tashkil etadi. "
                    f"Ayni paytda {metrics['vacant_roles_count']} ta ochiq vakansiya mavjud."
                ),
                "strengths": [
                    f"Profil to'liqlik ko'rsatkichi {metrics['completeness_score']}% darajada.",
                    f"Bazada loyihangiz vakansiyalariga mos keluvchi {metrics['matching_candidates_count']} nafar nomzod aniqlandi."
                ],
                "weaknesses": [
                    f"Loyiha bo'yicha ko'rishlar soni {metrics['views_count']} ta.",
                    "Profil to'liqroq bo'lishi uchun tavsif va maqsadli auditoriyani batafsilroq yoritish tavsiya etiladi."
                ],
                "recommendations": [
                    f"Ochiq vakansiyalar ({metrics['vacant_roles_count']} ta) bo'yicha bazadagi mos nomzodlarga taklif yuboring.",
                    "Loyiha tavsifiga aniq raqamli natijalar va texnologik stekni qo'shing."
                ],
                "basis": f"{metrics['data_points_count']} ta bazaviy parametr asosida hisoblandi"
            }
            ai_available = False
        else:
            ai_available = True

        return {
            "status": "SUCCESS",
            "metrics": metrics,
            "ai_analysis": ai_result,
            "ai_available": ai_available
        }

    @classmethod
    def analyze_candidate(cls, db: Session, user: User) -> Dict[str, Any]:
        """
        Nomzod tahlili:
        1. Bazadan mutaxassis va bozor vakansiyalari statistikasi
        2. Hallucination-free AI sharhi
        """
        profile = user.specialist_profile
        metrics = cls.calculate_candidate_metrics(db, user, profile)

        if not metrics["is_profile_complete"]:
            return {
                "status": "INCOMPLETE_PROFILE",
                "message": "Tahlil uchun profilni to'ldiring.",
                "missing_fields": metrics["missing_fields"],
                "metrics": metrics,
                "ai_analysis": None,
                "ai_available": False
            }

        system_instruction = (
            "Siz tajribali IT kadrlar tahlilchisisiz. "
            "Quyida berilgan ko'nikmalar va real ochiq vakansiyalar statistikasi asosida nomzodni baholang. "
            "QAT'IY QOIDA: Ma'lumotda ko'rsatilmagan yangi raqam, soxta kompaniya yoki faktlarni to'qib chiqarmang!"
        )

        matched_names = [f"{m['project_title']} ({m['match_percentage']}%)" for m in metrics["matched_startups"]]
        missing_skill_names = [m["skill"] for m in metrics["missing_market_skills"]]

        user_context = (
            f"Mutaxassis: {metrics['full_name']}\n"
            f"Yo'nalish: {metrics['title_role']}\n"
            f"Ko'nikmalar: {', '.join(metrics['skills'])}\n"
            f"Profil to'liqligi: {metrics['completeness_score']}%\n"
            f"Mos kelgan startaplar soni: {metrics['matched_startups_count']} ta\n"
            f"Eng mos startaplar: {', '.join(matched_names) or 'Mos loyiha topilmadi'}\n"
            f"Bozorda talab qilinayotgan yetishmayotgan ko'nikmalar: {', '.join(missing_skill_names) or 'Aniqlanmadi'}\n"
            f"Yuborilgan va qabul qilingan takliflar: {metrics['total_applications']} ta"
        )

        expected_numbers = {
            str(metrics["completeness_score"]),
            str(metrics["matched_startups_count"]),
            str(metrics["total_applications"])
        }
        for m in metrics["matched_startups"]:
            expected_numbers.add(str(m["match_percentage"]))

        ai_result = default_llm_provider.generate_analysis(
            system_instruction=system_instruction,
            user_context=user_context,
            expected_numbers=expected_numbers,
            temperature=0.1
        )

        if not ai_result:
            matched_summary = f"{metrics['matched_startups_count']} ta startapga mos keladi" if metrics['matched_startups_count'] > 0 else "Hozircha mos vakansiya mavjud emas"
            ai_result = {
                "summary": (
                    f"{metrics['title_role']} yo'nalishidagi profilingiz {matched_summary}. "
                    f"Profil to'liqligi {metrics['completeness_score']}% ni tashkil qiladi."
                ),
                "strengths": [
                    f"Asosiy ko'nikmalaringiz: {', '.join(metrics['skills'][:4])}.",
                    f"Profil to'liqlik darajasi {metrics['completeness_score']}%."
                ],
                "weaknesses": [
                    f"Bozordagi vakansiyalarda qo'shimcha so'ralayotgan ko'nikmalar: {', '.join(missing_skill_names[:3]) or 'yetarli'}.",
                    "Portfolio va loyihalar tavsifini kengaytirish talab etiladi."
                ],
                "recommendations": [
                    f"Aniqlangan mos startaplarga ariza topshiring.",
                    f"O'rganish uchun tavsiya: {', '.join(missing_skill_names[:2]) or 'zamonaviy vositalar'}."
                ],
                "basis": f"{metrics['data_points_count']} ta real parametr asosida hisoblandi"
            }
            ai_available = False
        else:
            ai_available = True

        return {
            "status": "SUCCESS",
            "metrics": metrics,
            "ai_analysis": ai_result,
            "ai_available": ai_available
        }
