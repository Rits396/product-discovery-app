from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


# SRS schemas
class SRSSection(BaseModel):
    title: str
    content: str
    subsections: Optional[List["SRSSection"]] = None


class SRSContent(BaseModel):
    introduction: Dict[str, Any]
    functional_requirements: List[Dict[str, Any]]
    non_functional_requirements: List[Dict[str, Any]]
    user_stories: List[Dict[str, Any]]
    acceptance_criteria: List[Dict[str, Any]]
    constraints: Optional[List[str]] = None
    assumptions: Optional[List[str]] = None


class SRSCreate(BaseModel):
    title: str = "Software Requirements Specification"
    version: str = "1.0"


class SRSResponse(BaseModel):
    id: int
    project_id: int
    title: str
    version: str
    content: Dict[str, Any]
    raw_text: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Wireframe schemas
class WireframeElement(BaseModel):
    id: str
    type: str  # header, button, input, text, image, nav, card, list, etc.
    label: Optional[str] = None
    x: int
    y: int
    width: int
    height: int
    properties: Optional[Dict[str, Any]] = None


class WireframeData(BaseModel):
    width: int = 375  # Mobile default
    height: int = 812
    elements: List[WireframeElement]
    background_color: str = "#FFFFFF"


class WireframeCreate(BaseModel):
    screen_name: str
    description: Optional[str] = None


class WireframeResponse(BaseModel):
    id: int
    project_id: int
    screen_name: str
    description: Optional[str] = None
    wireframe_data: Dict[str, Any]
    svg_content: Optional[str] = None
    image_url: Optional[str] = None
    order: int
    created_at: datetime

    class Config:
        from_attributes = True


# User Flow schemas
class FlowNode(BaseModel):
    id: str
    type: str  # screen, decision, action, start, end
    label: str
    x: int
    y: int
    properties: Optional[Dict[str, Any]] = None


class FlowEdge(BaseModel):
    id: str
    source: str
    target: str
    label: Optional[str] = None
    type: str = "default"  # default, conditional, back


class UserFlowData(BaseModel):
    nodes: List[FlowNode]
    edges: List[FlowEdge]


class UserFlowCreate(BaseModel):
    flow_name: str
    description: Optional[str] = None


class UserFlowResponse(BaseModel):
    id: int
    project_id: int
    flow_name: str
    description: Optional[str] = None
    flow_data: Dict[str, Any]
    svg_content: Optional[str] = None
    image_url: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Prototype schemas
class PrototypeScreen(BaseModel):
    id: str
    name: str
    wireframe_id: Optional[int] = None
    elements: List[WireframeElement]
    interactions: List[Dict[str, Any]]


class PrototypeData(BaseModel):
    screens: List[PrototypeScreen]
    start_screen: str
    theme: Optional[Dict[str, Any]] = None


class PrototypeCreate(BaseModel):
    name: str = "Main Prototype"


class PrototypeResponse(BaseModel):
    id: int
    project_id: int
    name: str
    prototype_data: Dict[str, Any]
    html_content: Optional[str] = None
    preview_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Generation request schemas
class GenerateSRSRequest(BaseModel):
    regenerate: bool = False


class GenerateWireframesRequest(BaseModel):
    screens: Optional[List[str]] = None  # If None, AI decides screens
    style: str = "modern"  # modern, minimal, classic


class GenerateUserFlowRequest(BaseModel):
    flow_type: str = "main"  # main, authentication, checkout, etc.


class GeneratePrototypeRequest(BaseModel):
    include_animations: bool = True
    theme: str = "light"  # light, dark, custom


# Export schemas
class ExportRequest(BaseModel):
    format: str = "pdf"  # pdf, docx, png, svg, html


class ExportResponse(BaseModel):
    file_url: str
    filename: str
    format: str


# AI Suggestion schemas
class AISuggestion(BaseModel):
    type: str  # improvement, missing, warning
    category: str
    message: str
    priority: str = "medium"  # low, medium, high


class AISuggestionsResponse(BaseModel):
    suggestions: List[AISuggestion]
    quality_score: Optional[float] = None

