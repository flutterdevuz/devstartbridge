from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.project import Project, ProjectRole
from app.schemas.project import (
    ProjectCreate, ProjectUpdate, ProjectResponse, ProjectWithDetailsResponse,
    ProjectRoleCreate, ProjectRoleResponse
)
from app.schemas.team import ProjectTeamMemberResponse
from app.crud.crud_project import (
    create_project, get_project_by_id, get_projects, get_projects_by_founder, add_project_role
)
from app.dependencies import get_current_user, get_current_active_founder, get_current_user_optional

router = APIRouter(prefix="/projects", tags=["Startaplar va Boshqaruv (Projects & Startuper)"])


@router.post(
    "",
    response_model=ProjectWithDetailsResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Yangi startap loyihasi yaratish"
)
def create_new_project(
    project_in: ProjectCreate,
    current_user: User = Depends(get_current_active_founder),
    db: Session = Depends(get_db)
):
    project = create_project(db, founder_id=current_user.id, project_in=project_in)
    return project


@router.get("", response_model=List[ProjectResponse], summary="Barcha ochiq startaplar ro'yxati")
def list_projects(
    skip: int = 0,
    limit: int = 50,
    category: Optional[str] = Query(None),
    stage: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    return get_projects(db, skip=skip, limit=limit, category=category, stage=stage, search=search)


@router.get("/my", response_model=List[ProjectWithDetailsResponse], summary="Mening startaplarim (Asosiy / Home ekrani)")
def list_my_projects(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    **Startuper Asosiy (Home) ekrani:**
    Startap kartochkasi (EduPay), bosqich slayderi (G'oya, MVP, Prototip) va Jamoa a'zolari.
    """
    projects = get_projects_by_founder(db, founder_id=current_user.id)
    results = []

    for p in projects:
        # Jamoa a'zolari
        team = []
        if p.founder:
            team.append(ProjectTeamMemberResponse(
                user_id=p.founder.id,
                full_name=p.founder.full_name,
                role_title="CEO",
                avatar_url=p.founder.avatar_url,
                is_founder=True,
                skills=[]
            ))
        filled_roles = db.query(ProjectRole).filter(
            ProjectRole.project_id == p.id,
            ProjectRole.assigned_specialist_id.isnot(None)
        ).all()
        for fr in filled_roles:
            if fr.assigned_specialist:
                team.append(ProjectTeamMemberResponse(
                    user_id=fr.assigned_specialist.id,
                    full_name=fr.assigned_specialist.full_name,
                    role_title=fr.role_name,
                    avatar_url=fr.assigned_specialist.avatar_url,
                    is_founder=False,
                    skills=fr.assigned_specialist.specialist_profile.skills if fr.assigned_specialist.specialist_profile else []
                ))

        res_obj = ProjectWithDetailsResponse.model_validate(p)
        res_obj.team_members = team
        results.append(res_obj)

    return results


@router.get("/{project_id}", response_model=ProjectWithDetailsResponse, summary="Startap loyihasi to'liq ma'lumotlari")
def get_project_details(
    project_id: int,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    project = get_project_by_id(db, project_id=project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loyiha topilmadi.")

    if not project.is_public:
        if not current_user or (current_user.id != project.founder_id and not current_user.is_superuser):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Ushbu loyiha maxfiy (yopiq) holatda. Faqat loyiha asoschisi ko'ra oladi."
            )

    team = []
    if project.founder:
        team.append(ProjectTeamMemberResponse(
            user_id=project.founder.id,
            full_name=project.founder.full_name,
            role_title="CEO",
            avatar_url=project.founder.avatar_url,
            is_founder=True,
            skills=[]
        ))

    filled_roles = db.query(ProjectRole).filter(
        ProjectRole.project_id == project.id,
        ProjectRole.assigned_specialist_id.isnot(None)
    ).all()
    for fr in filled_roles:
        if fr.assigned_specialist:
            team.append(ProjectTeamMemberResponse(
                user_id=fr.assigned_specialist.id,
                full_name=fr.assigned_specialist.full_name,
                role_title=fr.role_name,
                avatar_url=fr.assigned_specialist.avatar_url,
                is_founder=False,
                skills=fr.assigned_specialist.specialist_profile.skills if fr.assigned_specialist.specialist_profile else []
            ))

    res_obj = ProjectWithDetailsResponse.model_validate(project)
    res_obj.team_members = team
    return res_obj


@router.patch("/{project_id}", response_model=ProjectResponse, summary="Loyiha ma'lumotlarini yoki bosqichini yangilash")
def update_project(
    project_id: int,
    project_in: ProjectUpdate,
    current_user: User = Depends(get_current_active_founder),
    db: Session = Depends(get_db)
):
    project = get_project_by_id(db, project_id=project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loyiha topilmadi.")
    if project.founder_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Siz bu loyihaning egasi emassiz.")

    update_data = project_in.model_dump(exclude_unset=True)
    for field, val in update_data.items():
        setattr(project, field, val)

    # Loyiha ma'lumotlari o'zgarganda AI avtomatik tarzda qayta tahlil qiladi (Dunyo analoglari va o'zgartirishlar)
    re_eval_fields = {"title", "description", "category", "target_audience", "stage", "problem_statement", "solution_statement"}
    if any(k in update_data for k in re_eval_fields):
        from app.services.ai_evaluator import AIEvaluatorService
        from app.models.evaluation import ProjectEvaluation
        from datetime import datetime

        ai_eval = AIEvaluatorService.evaluate_project(
            title=project.title,
            description=project.description,
            category=project.category,
            target_audience=project.target_audience,
            stage=project.stage.value if hasattr(project.stage, "value") else str(project.stage),
            problem_statement=project.problem_statement,
            solution_statement=project.solution_statement
        )
        existing_eval = db.query(ProjectEvaluation).filter(ProjectEvaluation.project_id == project.id).first()
        if existing_eval:
            for ek, ev in ai_eval.items():
                if hasattr(existing_eval, ek):
                    setattr(existing_eval, ek, ev)
            existing_eval.evaluated_at = datetime.utcnow()
        else:
            new_eval = ProjectEvaluation(project_id=project.id, **ai_eval)
            db.add(new_eval)

    db.commit()
    db.refresh(project)
    return project


@router.post("/{project_id}/roles", response_model=ProjectRoleResponse, summary="Rol-xaritaga yangi rol qo'shish ('+ Qo'shish')")
def add_role_to_project(
    project_id: int,
    role_in: ProjectRoleCreate,
    current_user: User = Depends(get_current_active_founder),
    db: Session = Depends(get_db)
):
    """
    **Tahlil natijasi oynasidagi '+ Qo'shish' tugmasi:**
    Loyiha uchun yangi kerakli kasbiy rolni qo'shadi.
    """
    project = get_project_by_id(db, project_id=project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loyiha topilmadi.")
    if project.founder_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Ruxsat berilmagan.")

    role = add_project_role(db, project_id=project_id, role_in=role_in)
    return role


@router.delete("/{project_id}/roles/{role_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Rol-xaritadan rolni olib tashlash ('-')")
def delete_role_from_project(
    project_id: int,
    role_id: int,
    current_user: User = Depends(get_current_active_founder),
    db: Session = Depends(get_db)
):
    """
    **Tahlil natijasi oynasidagi '-' (olib tashlash) tugmasi:**
    Rolni jamoa tarkibidan o'chiradi.
    """
    project = get_project_by_id(db, project_id=project_id)
    if not project or (project.founder_id != current_user.id and not current_user.is_superuser):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Ruxsat berilmagan.")

    role = db.query(ProjectRole).filter(ProjectRole.id == role_id, ProjectRole.project_id == project_id).first()
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rol topilmadi.")

    db.delete(role)
    db.commit()
    return None


@router.post("/{project_id}/toggle-privacy", response_model=ProjectResponse, summary="Loyiha maxfiyligini o'zgartirish (Ochiq / Yopiq)")
def toggle_project_privacy(
    project_id: int,
    current_user: User = Depends(get_current_active_founder),
    db: Session = Depends(get_db)
):
    """
    Loyiha maxfiyligini o'zgartirish:
    - `is_public = False` bo'lsa (yopiq), `True` ga o'tkazadi (ochiq).
    - `is_public = True` bo'lsa (ochiq), `False` ga o'tkazadi (yopiq).
    """
    project = get_project_by_id(db, project_id=project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loyiha topilmadi.")
    if project.founder_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Ruxsat berilmagan.")

    project.is_public = not project.is_public
    db.commit()
    db.refresh(project)
    return project
