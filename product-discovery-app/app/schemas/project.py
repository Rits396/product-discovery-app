from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from app.models.project import ProjectStatus, ProductType


# Base schemas
class ProjectBase(BaseModel):
    project_name: str = Field(..., min_length=2, max_length=255)
    description: Optional[str] = None
    product_type: ProductType = ProductType.WEB_APP
    target_users: Optional[str] = None


# Create schemas
class ProjectCreate(ProjectBase):
    pass


# Update schemas
class ProjectUpdate(BaseModel):
    project_name: Optional[str] = Field(None, min_length=2, max_length=255)
    description: Optional[str] = None
    product_type: Optional[ProductType] = None
    target_users: Optional[str] = None
    status: Optional[ProjectStatus] = None


# Response schemas
class ProjectResponse(ProjectBase):
    id: int
    user_id: int
    status: ProjectStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ProjectBrief(BaseModel):
    id: int
    project_name: str
    product_type: ProductType
    status: ProjectStatus
    created_at: datetime

    class Config:
        from_attributes = True


class ProjectList(BaseModel):
    projects: List[ProjectBrief]
    total: int


# Requirement schemas
class RequirementBase(BaseModel):
    question_key: str
    question_text: str
    question_type: str = "text"
    options: Optional[List[str]] = None
    category: str = "general"
    order: int = 0


class RequirementCreate(RequirementBase):
    pass


class RequirementAnswer(BaseModel):
    question_key: str
    answer: str


class RequirementAnswerBatch(BaseModel):
    answers: List[RequirementAnswer]


class RequirementResponse(RequirementBase):
    id: int
    project_id: int
    answer: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class GeneratedQuestions(BaseModel):
    questions: List[RequirementBase]
    category: str

