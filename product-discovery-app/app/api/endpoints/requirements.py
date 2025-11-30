from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.user import User
from app.models.project import Project, ProjectStatus
from app.models.requirement import Requirement
from app.schemas.project import (
    RequirementResponse,
    RequirementAnswerBatch,
    GeneratedQuestions,
)
from app.utils.auth import get_current_user
from app.services.ai_service import AIService

router = APIRouter(prefix="/api/projects/{project_id}/requirements", tags=["Requirements"])


def get_project_or_404(project_id: int, user_id: int, db: Session) -> Project:
    """Helper to get project or raise 404."""
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == user_id
    ).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    return project


@router.get("", response_model=List[RequirementResponse])
def list_requirements(
    project_id: int,
    category: str = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all requirements for a project."""
    project = get_project_or_404(project_id, current_user.id, db)
    
    query = db.query(Requirement).filter(Requirement.project_id == project.id)
    
    if category:
        query = query.filter(Requirement.category == category)
    
    requirements = query.order_by(Requirement.order, Requirement.id).all()
    return requirements


@router.post("/generate", response_model=GeneratedQuestions)
async def generate_questions(
    project_id: int,
    category: str = "general",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate AI-powered questions for requirement gathering."""
    project = get_project_or_404(project_id, current_user.id, db)
    
    # Get existing requirements to avoid duplicates
    existing = db.query(Requirement).filter(
        Requirement.project_id == project.id,
        Requirement.category == category
    ).all()
    
    existing_keys = [r.question_key for r in existing]
    
    # Generate questions using AI
    ai_service = AIService()
    questions = await ai_service.generate_requirement_questions(
        project_name=project.project_name,
        product_type=project.product_type.value,
        target_users=project.target_users or "General users",
        description=project.description or "",
        category=category,
        existing_keys=existing_keys
    )
    
    # Save new questions to database
    order_start = len(existing)
    for i, q in enumerate(questions):
        new_req = Requirement(
            project_id=project.id,
            question_key=q["question_key"],
            question_text=q["question_text"],
            question_type=q.get("question_type", "text"),
            options=q.get("options"),
            category=category,
            order=order_start + i
        )
        db.add(new_req)
    
    db.commit()
    
    # Update project status
    if project.status == ProjectStatus.DRAFT:
        project.status = ProjectStatus.REQUIREMENTS
        db.commit()
    
    return GeneratedQuestions(questions=questions, category=category)


@router.post("/answers")
def submit_answers(
    project_id: int,
    answers: RequirementAnswerBatch,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit answers to requirement questions."""
    project = get_project_or_404(project_id, current_user.id, db)
    
    updated_count = 0
    for answer in answers.answers:
        requirement = db.query(Requirement).filter(
            Requirement.project_id == project.id,
            Requirement.question_key == answer.question_key
        ).first()
        
        if requirement:
            requirement.answer = answer.answer
            updated_count += 1
    
    db.commit()
    
    return {
        "message": f"Updated {updated_count} answers",
        "updated_count": updated_count
    }


@router.get("/{requirement_id}", response_model=RequirementResponse)
def get_requirement(
    project_id: int,
    requirement_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific requirement."""
    project = get_project_or_404(project_id, current_user.id, db)
    
    requirement = db.query(Requirement).filter(
        Requirement.id == requirement_id,
        Requirement.project_id == project.id
    ).first()
    
    if not requirement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Requirement not found"
        )
    
    return requirement


@router.put("/{requirement_id}", response_model=RequirementResponse)
def update_requirement(
    project_id: int,
    requirement_id: int,
    answer: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a specific requirement answer."""
    project = get_project_or_404(project_id, current_user.id, db)
    
    requirement = db.query(Requirement).filter(
        Requirement.id == requirement_id,
        Requirement.project_id == project.id
    ).first()
    
    if not requirement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Requirement not found"
        )
    
    requirement.answer = answer
    db.commit()
    db.refresh(requirement)
    
    return requirement


@router.delete("/{requirement_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_requirement(
    project_id: int,
    requirement_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a specific requirement."""
    project = get_project_or_404(project_id, current_user.id, db)
    
    requirement = db.query(Requirement).filter(
        Requirement.id == requirement_id,
        Requirement.project_id == project.id
    ).first()
    
    if not requirement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Requirement not found"
        )
    
    db.delete(requirement)
    db.commit()
    return None


@router.get("/categories/list")
def list_categories(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all requirement categories for a project."""
    project = get_project_or_404(project_id, current_user.id, db)
    
    categories = db.query(Requirement.category).filter(
        Requirement.project_id == project.id
    ).distinct().all()
    
    return {
        "categories": [c[0] for c in categories],
        "available_categories": [
            "general",
            "functional",
            "non_functional",
            "user_stories",
            "constraints",
            "technical"
        ]
    }

