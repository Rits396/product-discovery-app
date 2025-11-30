from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class SRSDocument(Base):
    __tablename__ = "srs_documents"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False)
    version = Column(String(20), default="1.0")
    content = Column(JSON, nullable=False)  # Structured SRS content
    raw_text = Column(Text, nullable=True)  # Plain text version
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="srs_documents")

    def __repr__(self):
        return f"<SRSDocument(id={self.id}, project_id={self.project_id}, version='{self.version}')>"


class Wireframe(Base):
    __tablename__ = "wireframes"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    screen_name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    wireframe_data = Column(JSON, nullable=False)  # Layout structure
    svg_content = Column(Text, nullable=True)  # SVG representation
    image_url = Column(String(500), nullable=True)
    order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="wireframes")

    def __repr__(self):
        return f"<Wireframe(id={self.id}, screen='{self.screen_name}')>"


class UserFlow(Base):
    __tablename__ = "user_flows"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    flow_name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    flow_data = Column(JSON, nullable=False)  # Flow structure with nodes and edges
    svg_content = Column(Text, nullable=True)  # SVG representation
    image_url = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="user_flows")

    def __repr__(self):
        return f"<UserFlow(id={self.id}, name='{self.flow_name}')>"


class Prototype(Base):
    __tablename__ = "prototypes"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), default="Main Prototype")
    prototype_data = Column(JSON, nullable=False)  # Screens and interactions
    html_content = Column(Text, nullable=True)  # Generated HTML
    preview_url = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="prototypes")

    def __repr__(self):
        return f"<Prototype(id={self.id}, name='{self.name}')>"

