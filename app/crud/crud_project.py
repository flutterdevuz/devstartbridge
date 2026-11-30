from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.project import Project, ProjectRole, RoleStatus, RolePriority
from app.models.evaluation import ProjectEvaluation
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectRoleCreate
from app.services.ai_evaluator import AIEvaluatorService


def get_project_by_id(db: Session, project_id: int) -> Optional[Project]:
    return db.query(Project).filter(Project.id == project_id).first()


def get_projects(
    db: Session,
    skip: int = 0,
    limit: int = 50,
    category: Optional[str] = None,
    stage: Optional[str] = None,
    search: Optional[str] = None
) -> List[Project]:
    query = db.query(Project).filter(Project.is_public == True)
    if category:
        query = query.filter(Project.category.ilike(f"%{category}%"))
    if stage:
        query = query.filter(Project.stage == stage)
    if search:
        query = query.filter(
            (Project.title.ilike(f"%{search}%")) |
            (Project.description.ilike(f"%{search}%"))
        )
    return query.order_by(Project.created_at.desc()).offset(skip).limit(limit).all()


def get_projects_by_founder(db: Session, founder_id: int) -> List[Project]:
    return db.query(Project).filter(Project.founder_id == founder_id).order_by(Project.created_at.desc()).all()


def create_project(db: Session, founder_id: int, project_in: ProjectCreate) -> Project:
    db_project = Project(
        founder_id=founder_id,
        title=project_in.title,
        tagline=project_in.tagline,
        description=project_in.description,
        category=project_in.category,
        target_audience=project_in.target_audience,
        stage=project_in.stage,
        is_public=project_in.is_public if project_in.is_public is not None else False,
        icon_name=project_in.icon_name if hasattr(project_in, "icon_name") and project_in.icon_name else "rocket_launch",
        mvp_duration_weeks=project_in.mvp_duration_weeks
    )
    db.add(db_project)
    db.commit()
    db.refresh(db_project)

    # 1. AI 4-mezonli baholashni amalga oshirish
    ai_eval = AIEvaluatorService.evaluate_project(
        title=db_project.title,
        description=db_project.description,
        category=db_project.category,
        target_audience=db_project.target_audience,
        stage=db_project.stage.value,
        problem_statement=db_project.problem_statement,
        solution_statement=db_project.solution_statement
    )
    db_evaluation = ProjectEvaluation(
        project_id=db_project.id,
        idea_uniqueness=ai_eval["idea_uniqueness"],
        problem_relevance=ai_eval["problem_relevance"],
        market_demand=ai_eval["market_demand"],
        technical_feasibility=ai_eval["technical_feasibility"],
        overall_score=ai_eval["overall_score"],
        summary_text=ai_eval["summary_text"],
        strengths=ai_eval["strengths"],
        weaknesses=ai_eval["weaknesses"],
        recommendations=ai_eval["recommendations"]
    )
    db.add(db_evaluation)

    # 2. Rol-xarita (Agar foydalanuvchi alohida kiritmagan bo'lsa, AI avtomatik tuzadi)
    if project_in.initial_roles:
        for r in project_in.initial_roles:
            role_obj = ProjectRole(
                project_id=db_project.id,
                role_name=r.role_name,
                priority=r.priority,
                required_skills=r.required_skills,
                description=r.description
            )
            db.add(role_obj)
    else:
        generated_roles = AIEvaluatorService.generate_role_map(
            title=db_project.title,
            description=db_project.description,
            category=db_project.category,
            stage=db_project.stage.value
        )
        for gr in generated_roles:
            role_obj = ProjectRole(
                project_id=db_project.id,
                role_name=gr["role_name"],
                priority=gr["priority"],
                required_skills=gr["required_skills"],
                description=gr["description"]
            )
            db.add(role_obj)

    db.commit()
    db.refresh(db_project)
    return db_project


def add_project_role(db: Session, project_id: int, role_in: ProjectRoleCreate) -> ProjectRole:
    db_role = ProjectRole(
        project_id=project_id,
        role_name=role_in.role_name,
        priority=role_in.priority,
        required_skills=role_in.required_skills,
        description=role_in.description
    )
    db.add(db_role)
    db.commit()
    db.refresh(db_role)
    return db_role
