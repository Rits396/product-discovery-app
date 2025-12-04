from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.user import User
from app.models.project import Project, ProjectStatus
from app.models.requirement import Requirement
from app.models.design import SRSDocument, Wireframe, UserFlow, Prototype
from app.schemas.design import (
    SRSResponse,
    WireframeResponse,
    UserFlowResponse,
    PrototypeResponse,
    GenerateSRSRequest,
    GenerateWireframesRequest,
    GenerateUserFlowRequest,
    GeneratePrototypeRequest,
    ExportRequest,
    AISuggestionsResponse,
)
from app.utils.auth import get_current_user
from app.services.ai_service import AIService
from app.services.export_service import ExportService

router = APIRouter(prefix="/api/projects/{project_id}", tags=["Design"])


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


# ==================== SRS Endpoints ====================

@router.post("/srs/generate", response_model=SRSResponse)
async def generate_srs(
    project_id: int,
    request: GenerateSRSRequest = GenerateSRSRequest(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate Software Requirements Specification document."""
    project = get_project_or_404(project_id, current_user.id, db)
    
    # Get all requirements with answers
    requirements = db.query(Requirement).filter(
        Requirement.project_id == project.id,
        Requirement.answer.isnot(None)
    ).all()
    
    if not requirements:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No answered requirements found. Please complete requirement gathering first."
        )
    
    # Check if SRS already exists
    existing_srs = db.query(SRSDocument).filter(
        SRSDocument.project_id == project.id
    ).first()
    
    if existing_srs and not request.regenerate:
        return existing_srs
    
    # Delete existing SRS if regenerating
    if existing_srs and request.regenerate:
        db.delete(existing_srs)
        db.commit()
        existing_srs = None
    
    # Prepare requirements data for AI
    req_data = [
        {
            "key": r.question_key,
            "question": r.question_text,
            "answer": r.answer,
            "category": r.category
        }
        for r in requirements
    ]
    
    # Generate SRS using AI
    ai_service = AIService()
    srs_content = await ai_service.generate_srs(
        project_name=project.project_name,
        product_type=project.product_type.value,
        target_users=project.target_users or "General users",
        description=project.description or "",
        requirements=req_data
    )
    
    # Save or update SRS
    if existing_srs:
        existing_srs.content = srs_content["content"]
        existing_srs.raw_text = srs_content.get("raw_text", "")
        version_parts = existing_srs.version.split(".")
        existing_srs.version = f"{version_parts[0]}.{int(version_parts[1]) + 1}"
        db.commit()
        db.refresh(existing_srs)
        srs = existing_srs
    else:
        srs = SRSDocument(
            project_id=project.id,
            title=f"SRS - {project.project_name}",
            content=srs_content["content"],
            raw_text=srs_content.get("raw_text", "")
        )
        db.add(srs)
        db.commit()
        db.refresh(srs)
    
    # Update project status
    project.status = ProjectStatus.SRS_GENERATED
    db.commit()
    
    return srs


@router.get("/srs", response_model=SRSResponse)
def get_srs(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get the SRS document for a project."""
    project = get_project_or_404(project_id, current_user.id, db)
    
    srs = db.query(SRSDocument).filter(
        SRSDocument.project_id == project.id
    ).order_by(SRSDocument.created_at.desc()).first()
    
    if not srs:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="SRS document not found. Generate one first."
        )
    
    return srs


@router.get("/srs/export")
async def export_srs(
    project_id: int,
    format: str = "pdf",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Export SRS document in various formats."""
    project = get_project_or_404(project_id, current_user.id, db)
    
    srs = db.query(SRSDocument).filter(
        SRSDocument.project_id == project.id
    ).first()
    
    if not srs:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="SRS document not found"
        )
    
    export_service = ExportService()
    
    if format == "pdf":
        content, media_type = await export_service.export_srs_pdf(srs)
        filename = f"SRS_{project.project_name}.pdf"
    elif format == "docx":
        content, media_type = await export_service.export_srs_docx(srs)
        filename = f"SRS_{project.project_name}.docx"
    elif format == "md":
        content, media_type = await export_service.export_srs_markdown(srs)
        filename = f"SRS_{project.project_name}.md"
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported format: {format}. Use pdf, docx, or md."
        )
    
    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )


# ==================== Wireframe Endpoints ====================

@router.post("/wireframes/generate", response_model=List[WireframeResponse])
async def generate_wireframes(
    project_id: int,
    request: GenerateWireframesRequest = GenerateWireframesRequest(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate wireframes for the project."""
    project = get_project_or_404(project_id, current_user.id, db)
    
    # Delete existing wireframes for regeneration
    db.query(Wireframe).filter(Wireframe.project_id == project.id).delete()
    db.commit()
    
    # Get SRS for context
    srs = db.query(SRSDocument).filter(
        SRSDocument.project_id == project.id
    ).first()
    
    # Get requirements for context
    requirements = db.query(Requirement).filter(
        Requirement.project_id == project.id,
        Requirement.answer.isnot(None)
    ).all()
    
    ai_service = AIService()
    export_service = ExportService()
    
    wireframes_data = await ai_service.generate_wireframes(
        project_name=project.project_name,
        product_type=project.product_type.value,
        target_users=project.target_users or "General users",
        srs_content=srs.content if srs else None,
        requirements=[{"question": r.question_text, "answer": r.answer} for r in requirements],
        screens=request.screens,
        style=request.style
    )
    
    # Save wireframes with generated SVG
    wireframes = []
    for i, wf_data in enumerate(wireframes_data):
        # Generate SVG from layout data
        layout_data = wf_data.get("layout", {})
        svg_content = await export_service.generate_wireframe_svg(layout_data)
        
        wireframe = Wireframe(
            project_id=project.id,
            screen_name=wf_data["screen_name"],
            description=wf_data.get("description", ""),
            wireframe_data=layout_data,
            svg_content=svg_content,
            order=i
        )
        db.add(wireframe)
        wireframes.append(wireframe)
    
    db.commit()
    for wf in wireframes:
        db.refresh(wf)
    
    # Update project status
    project.status = ProjectStatus.DESIGN_IN_PROGRESS
    db.commit()
    
    return wireframes


@router.get("/wireframes", response_model=List[WireframeResponse])
def list_wireframes(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all wireframes for a project."""
    project = get_project_or_404(project_id, current_user.id, db)
    
    wireframes = db.query(Wireframe).filter(
        Wireframe.project_id == project.id
    ).order_by(Wireframe.order).all()
    
    return wireframes


@router.get("/wireframes/{wireframe_id}", response_model=WireframeResponse)
def get_wireframe(
    project_id: int,
    wireframe_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific wireframe."""
    project = get_project_or_404(project_id, current_user.id, db)
    
    wireframe = db.query(Wireframe).filter(
        Wireframe.id == wireframe_id,
        Wireframe.project_id == project.id
    ).first()
    
    if not wireframe:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wireframe not found"
        )
    
    return wireframe


# ==================== User Flow Endpoints ====================

@router.post("/flows/generate", response_model=List[UserFlowResponse])
async def generate_user_flows(
    project_id: int,
    request: GenerateUserFlowRequest = GenerateUserFlowRequest(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate user flow diagrams."""
    project = get_project_or_404(project_id, current_user.id, db)
    
    # Delete existing flows for regeneration
    db.query(UserFlow).filter(UserFlow.project_id == project.id).delete()
    db.commit()
    
    # Get wireframes for context
    wireframes = db.query(Wireframe).filter(
        Wireframe.project_id == project.id
    ).all()
    
    # Get SRS for context
    srs = db.query(SRSDocument).filter(
        SRSDocument.project_id == project.id
    ).first()
    
    ai_service = AIService()
    export_service = ExportService()
    
    flows_data = await ai_service.generate_user_flows(
        project_name=project.project_name,
        product_type=project.product_type.value,
        wireframes=[{"name": w.screen_name, "data": w.wireframe_data} for w in wireframes],
        srs_content=srs.content if srs else None,
        flow_type=request.flow_type
    )
    
    # Save user flows with generated SVG
    flows = []
    for flow_data in flows_data:
        # Generate SVG from flow data
        flow_graph_data = flow_data.get("flow", {})
        svg_content = await export_service.generate_flow_svg(flow_graph_data)
        
        flow = UserFlow(
            project_id=project.id,
            flow_name=flow_data["flow_name"],
            description=flow_data.get("description", ""),
            flow_data=flow_graph_data,
            svg_content=svg_content
        )
        db.add(flow)
        flows.append(flow)
    
    db.commit()
    for f in flows:
        db.refresh(f)
    
    return flows


@router.get("/flows", response_model=List[UserFlowResponse])
def list_user_flows(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all user flows for a project."""
    project = get_project_or_404(project_id, current_user.id, db)
    
    flows = db.query(UserFlow).filter(
        UserFlow.project_id == project.id
    ).all()
    
    return flows


# ==================== Prototype Endpoints ====================

@router.post("/prototype/generate", response_model=PrototypeResponse)
async def generate_prototype(
    project_id: int,
    request: GeneratePrototypeRequest = GeneratePrototypeRequest(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate interactive prototype."""
    project = get_project_or_404(project_id, current_user.id, db)
    
    # Delete existing prototypes for regeneration
    db.query(Prototype).filter(Prototype.project_id == project.id).delete()
    db.commit()
    
    # Get wireframes
    wireframes = db.query(Wireframe).filter(
        Wireframe.project_id == project.id
    ).order_by(Wireframe.order).all()
    
    if not wireframes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No wireframes found. Generate wireframes first."
        )
    
    # Get user flows
    flows = db.query(UserFlow).filter(
        UserFlow.project_id == project.id
    ).all()
    
    ai_service = AIService()
    prototype_data = await ai_service.generate_prototype(
        project_name=project.project_name,
        wireframes=[{
            "id": w.id,
            "name": w.screen_name,
            "data": w.wireframe_data
        } for w in wireframes],
        flows=[f.flow_data for f in flows],
        include_animations=request.include_animations,
        theme=request.theme
    )
    
    # Generate HTML
    export_service = ExportService()
    html_content = await export_service.generate_prototype_html(
        prototype_data,
        project.project_name
    )
    
    # Save prototype
    prototype = Prototype(
        project_id=project.id,
        name=f"{project.project_name} Prototype",
        prototype_data=prototype_data,
        html_content=html_content
    )
    db.add(prototype)
    db.commit()
    db.refresh(prototype)
    
    # Update project status
    project.status = ProjectStatus.COMPLETED
    db.commit()
    
    return prototype


@router.get("/prototype", response_model=PrototypeResponse)
def get_prototype(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get the prototype for a project."""
    project = get_project_or_404(project_id, current_user.id, db)
    
    prototype = db.query(Prototype).filter(
        Prototype.project_id == project.id
    ).order_by(Prototype.created_at.desc()).first()
    
    if not prototype:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prototype not found. Generate one first."
        )
    
    return prototype


@router.get("/prototype/preview")
def preview_prototype(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get the HTML preview of the prototype."""
    project = get_project_or_404(project_id, current_user.id, db)
    
    prototype = db.query(Prototype).filter(
        Prototype.project_id == project.id
    ).first()
    
    if not prototype or not prototype.html_content:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prototype preview not available"
        )
    
    return Response(
        content=prototype.html_content,
        media_type="text/html"
    )


# ==================== AI Suggestions ====================

@router.get("/suggestions", response_model=AISuggestionsResponse)
async def get_ai_suggestions(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get AI suggestions for improving the project."""
    project = get_project_or_404(project_id, current_user.id, db)
    
    # Gather project data
    requirements = db.query(Requirement).filter(
        Requirement.project_id == project.id
    ).all()
    
    srs = db.query(SRSDocument).filter(
        SRSDocument.project_id == project.id
    ).first()
    
    wireframes = db.query(Wireframe).filter(
        Wireframe.project_id == project.id
    ).all()
    
    ai_service = AIService()
    suggestions = await ai_service.get_suggestions(
        project_name=project.project_name,
        product_type=project.product_type.value,
        requirements=[{
            "question": r.question_text,
            "answer": r.answer,
            "category": r.category
        } for r in requirements],
        srs_content=srs.content if srs else None,
        wireframes=[w.wireframe_data for w in wireframes]
    )
    
    return suggestions

