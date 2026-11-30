from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.user import User, SpecialistProfile, AvailabilityStatus
from app.models.project import Project, ProjectRole, RoleStatus
from app.models.invitation import Invitation, InvitationType, InvitationStatus
from app.schemas.stats import SpecialistMatchResult, ProjectRecommendationForSpecialist


class MatchingEngineService:
    """
    DevStartBridge Moslik va Tavsiya Dvigateli:
    - Mutaxassis ko'nikmalari, roli va tajribasini loyiha 'Rol-xarita'si bilan solishtiradi.
    - 'Moslik foizi' (0-100%) va aniq moslik sabablarini hisoblaydi.
    - 'Tez taklif' (Bir tugma bilan butun jamoaga taklif yuborish) imkoniyatini ta'minlaydi.
    """

    @staticmethod
    def calculate_match(
        role_name: str,
        required_skills: List[str],
        specialist_title: str,
        specialist_skills: List[str],
        experience_years: float,
        availability: AvailabilityStatus
    ) -> Dict[str, Any]:
        score = 0.0
        reasons = []

        # 1. Rol nomi mosligi (40 ball)
        r_name = role_name.lower()
        s_title = specialist_title.lower()
        
        if r_name in s_title or s_title in r_name:
            score += 40.0
            reasons.append(f"Kasbiy yo'nalish to'liq mos keladi: {specialist_title}")
        elif any(part in s_title for part in r_name.split()):
            score += 25.0
            reasons.append(f"Tegishli profil: {specialist_title}")
        else:
            score += 10.0

        # 2. Ko'nikmalar mosligi (40 ball)
        if required_skills:
            req_lower = [s.lower() for s in required_skills]
            spec_lower = [s.lower() for s in (specialist_skills or [])]
            
            matched = set(req_lower).intersection(set(spec_lower))
            match_ratio = len(matched) / len(req_lower)
            skill_score = min(40.0, match_ratio * 40.0)
            score += skill_score
            
            if matched:
                reasons.append(f"Talab qilingan ko'nikmalarga ega: {', '.join(list(matched)[:3])}")
        else:
            score += 30.0

        # 3. Tajriba (10 ball)
        if experience_years >= 3.0:
            score += 10.0
            reasons.append(f"Yuqori tajriba darajasi ({experience_years} yil)")
        elif experience_years >= 1.0:
            score += 8.0
            reasons.append(f"Amaliy tajribaga ega ({experience_years} yil)")
        else:
            score += 5.0

        # 4. Bandlik holati (10 ball)
        if availability == AvailabilityStatus.AVAILABLE:
            score += 10.0
            reasons.append("Hozirda yangi loyihalar uchun faol qidirmoqda")
        elif availability == AvailabilityStatus.OPEN_TO_OFFERS:
            score += 7.0
            reasons.append("Qiziqarli takliflarga ochiq")
        else:
            score += 2.0

        match_percentage = round(min(99.0, max(45.0, score)), 1)
        return {
            "match_percentage": match_percentage,
            "reasons": reasons
        }

    @classmethod
    def get_top_specialists_for_project(
        cls,
        db: Session,
        project_id: int,
        limit: int = 10
    ) -> List[SpecialistMatchResult]:
        """
        Loyiha uchun eng mos mutaxassislarni qidiradi va moslik foizi bo'yicha saralaydi.
        """
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            return []

        roles = db.query(ProjectRole).filter(
            ProjectRole.project_id == project_id,
            ProjectRole.status != RoleStatus.FILLED
        ).all()

        specialists = db.query(SpecialistProfile).join(User).filter(User.is_active == True).all()
        results = []

        for spec in specialists:
            best_role_match = None
            best_score = 0.0
            best_reasons = []

            for role in roles:
                calc = cls.calculate_match(
                    role_name=role.role_name,
                    required_skills=role.required_skills or [],
                    specialist_title=spec.title_role,
                    specialist_skills=spec.skills or [],
                    experience_years=spec.experience_years,
                    availability=spec.availability_status
                )
                if calc["match_percentage"] > best_score:
                    best_score = calc["match_percentage"]
                    best_reasons = calc["reasons"]
                    best_role_match = role

            if best_score >= 50.0 and best_role_match:
                results.append(SpecialistMatchResult(
                    specialist_id=spec.id,
                    user_id=spec.user_id,
                    full_name=spec.user.full_name,
                    title_role=spec.title_role,
                    avatar_url=spec.user.avatar_url,
                    rating=spec.rating,
                    experience_years=spec.experience_years,
                    match_percentage=best_score,
                    match_reasons=best_reasons,
                    matched_role_id=best_role_match.id if best_role_match else None,
                    matched_role_name=best_role_match.role_name if best_role_match else None
                ))

        # Moslik foizi bo'yicha saralash
        results.sort(key=lambda x: x.match_percentage, reverse=True)
        return results[:limit]

    @classmethod
    def get_recommendations_for_specialist(
        cls,
        db: Session,
        specialist_user_id: int,
        limit: int = 10
    ) -> List[ProjectRecommendationForSpecialist]:
        """
        Mutaxassis uchun mos startaplarni topish ('Qiziqarli startapga qo'shilaman').
        """
        spec = db.query(SpecialistProfile).filter(SpecialistProfile.user_id == specialist_user_id).first()
        if not spec:
            return []

        vacant_roles = db.query(ProjectRole).join(Project).filter(
            ProjectRole.status == RoleStatus.VACANT,
            Project.is_public == True
        ).all()

        recommendations = []
        seen_projects = set()

        for role in vacant_roles:
            if role.project_id in seen_projects:
                continue

            calc = cls.calculate_match(
                role_name=role.role_name,
                required_skills=role.required_skills or [],
                specialist_title=spec.title_role,
                specialist_skills=spec.skills or [],
                experience_years=spec.experience_years,
                availability=spec.availability_status
            )

            if calc["match_percentage"] >= 60.0:
                seen_projects.add(role.project_id)
                overall_score = role.project.evaluation.overall_score if role.project.evaluation else None
                
                recommendations.append(ProjectRecommendationForSpecialist(
                    project_id=role.project.id,
                    title=role.project.title,
                    tagline=role.project.tagline,
                    category=role.project.category,
                    stage=role.project.stage.value,
                    overall_score=overall_score,
                    match_percentage=calc["match_percentage"],
                    match_reasons=calc["reasons"],
                    role_needed=role.role_name
                ))

        recommendations.sort(key=lambda x: x.match_percentage, reverse=True)
        return recommendations[:limit]

    @classmethod
    def quick_invite_team(
        cls,
        db: Session,
        founder_user_id: int,
        project_id: int,
        message: Optional[str] = None
    ) -> List[Invitation]:
        """
        'TEZ TAKLIF': Bir tugma bilan har bir bo'sh rol uchun eng yuqori mos nomzodga taklif yuboradi.
        """
        project = db.query(Project).filter(
            Project.id == project_id,
            Project.founder_id == founder_user_id
        ).first()

        if not project:
            return []

        roles = db.query(ProjectRole).filter(
            ProjectRole.project_id == project_id,
            ProjectRole.status == RoleStatus.VACANT
        ).all()

        specialists = db.query(SpecialistProfile).join(User).filter(User.is_active == True).all()
        created_invitations = []

        for role in roles:
            best_spec = None
            best_calc = None
            highest_score = 0.0

            for spec in specialists:
                if spec.user_id == founder_user_id:
                    continue

                # Oldin taklif yuborilganmi tekshirish
                existing_invite = db.query(Invitation).filter(
                    Invitation.project_id == project_id,
                    Invitation.recipient_id == spec.user_id
                ).first()
                if existing_invite:
                    continue

                calc = cls.calculate_match(
                    role_name=role.role_name,
                    required_skills=role.required_skills or [],
                    specialist_title=spec.title_role,
                    specialist_skills=spec.skills or [],
                    experience_years=spec.experience_years,
                    availability=spec.availability_status
                )
                if calc["match_percentage"] > highest_score:
                    highest_score = calc["match_percentage"]
                    best_spec = spec
                    best_calc = calc

            if best_spec and highest_score >= 60.0:
                invite = Invitation(
                    project_id=project_id,
                    project_role_id=role.id,
                    sender_id=founder_user_id,
                    recipient_id=best_spec.user_id,
                    type=InvitationType.FOUNDER_INVITATION,
                    status=InvitationStatus.PENDING,
                    match_score=highest_score,
                    match_reasons=best_calc["reasons"] if best_calc else [],
                    message=message or f"Salom! '{project.title}' loyihasida '{role.role_name}' roliga sizni taklif qilamiz."
                )
                db.add(invite)
                role.status = RoleStatus.INVITED
                created_invitations.append(invite)

        db.commit()
        for inv in created_invitations:
            db.refresh(inv)
        return created_invitations
