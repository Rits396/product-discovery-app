  
# AI Product Discovery App - Architecture Document

## System Overview

### High-Level Architecture
```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER                             │
│  React.js Frontend (Port 3000)                                   │
│  - React Router for navigation                                   │
│  - Axios for API calls                                           │
│  - Material-UI/Tailwind for styling                              │
│  - React Flow for diagrams                                       │
│  - Fabric.js/Konva for wireframe canvas                          │
└────────────────────────┬────────────────────────────────────────┘
                         │ HTTP/REST API
                         │
┌────────────────────────▼────────────────────────────────────────┐
│                      API LAYER                                   │
│  FastAPI Backend (Port 8000)                                     │
│  - JWT Authentication                                            │
│  - RESTful endpoints                                             │
│  - Request validation (Pydantic)                                 │
│  - CORS middleware                                               │
└────────────┬──────────────────────┬─────────────────────────────┘
             │                      │
             │                      │
┌────────────▼─────────┐  ┌────────▼────────────────────────────┐
│   DATABASE LAYER     │  │    AI SERVICE LAYER                  │
│   PostgreSQL         │  │    - OpenAI/Anthropic API            │
│   - User data        │  │    - Custom prompt engineering       │
│   - Projects         │  │    - Response parsing                │
│   - Requirements     │  │    - Quality validation              │
│   - Design artifacts │  │                                      │
└──────────────────────┘  └───────────────────────────────────────┘
```

## Technology Stack

### Frontend
- **Framework**: React 18+ with TypeScript
- **Routing**: React Router v6
- **State Management**: React Context API + React Query
- **UI Components**: Material-UI (MUI) v5
- **Form Handling**: React Hook Form + Yup validation
- **Diagram Rendering**: React Flow
- **Canvas/Wireframes**: Fabric.js or Konva.js
- **HTTP Client**: Axios
- **Styling**: Tailwind CSS + MUI

### Backend
- **Framework**: FastAPI (Python 3.10+)
- **ORM**: SQLAlchemy 2.0
- **Database**: PostgreSQL 14+
- **Authentication**: JWT (python-jose)
- **Password Hashing**: bcrypt
- **Validation**: Pydantic v2
- **AI Integration**: OpenAI API / Anthropic Claude API
- **File Generation**: 
  - ReportLab (PDF)
  - python-docx (Word)
  - Pillow (Images)

### Database Schema (Refined)

```sql
-- Users table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(50) DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Projects table
CREATE TABLE projects (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    project_name VARCHAR(255) NOT NULL,
    product_type VARCHAR(100),
    target_users TEXT,
    status VARCHAR(50) DEFAULT 'draft',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Requirements table
CREATE TABLE requirements (
    id SERIAL PRIMARY KEY,
    project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
    question_key VARCHAR(255) NOT NULL,
    question_text TEXT NOT NULL,
    answer TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- SRS Documents table
CREATE TABLE srs_documents (
    id SERIAL PRIMARY KEY,
    project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
    content JSONB NOT NULL,
    version INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Wireframes table
CREATE TABLE wireframes (
    id SERIAL PRIMARY KEY,
    project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
    screen_name VARCHAR(255) NOT NULL,
    wireframe_data JSONB NOT NULL,
    image_url VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- User flows table
CREATE TABLE user_flows (
    id SERIAL PRIMARY KEY,
    project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
    flow_name VARCHAR(255) NOT NULL,
    flow_data JSONB NOT NULL,
    image_url VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Prototypes table
CREATE TABLE prototypes (
    id SERIAL PRIMARY KEY,
    project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
    prototype_data JSONB NOT NULL,
    html_url VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## API Endpoints Design

### Authentication
- POST `/api/auth/register` - User registration
- POST `/api/auth/login` - User login
- POST `/api/auth/refresh` - Refresh token
- GET `/api/auth/me` - Get current user

### Projects
- GET `/api/projects` - List user's projects
- POST `/api/projects` - Create new project
- GET `/api/projects/{id}` - Get project details
- PUT `/api/projects/{id}` - Update project
- DELETE `/api/projects/{id}` - Delete project

### Requirements
- POST `/api/projects/{id}/requirements/questions` - Get AI-generated questions
- POST `/api/projects/{id}/requirements/answers` - Submit answers
- GET `/api/projects/{id}/requirements` - Get all requirements
- PUT `/api/projects/{id}/requirements/{req_id}` - Update requirement

### SRS Generation
- POST `/api/projects/{id}/srs/generate` - Generate SRS document
- GET `/api/projects/{id}/srs` - Get SRS document
- PUT `/api/projects/{id}/srs` - Update SRS
- GET `/api/projects/{id}/srs/export` - Export SRS (PDF/Word)

### Design Generation
- POST `/api/projects/{id}/wireframes/generate` - Generate wireframes
- GET `/api/projects/{id}/wireframes` - Get all wireframes
- POST `/api/projects/{id}/flows/generate` - Generate user flows
- GET `/api/projects/{id}/flows` - Get user flows
- POST `/api/projects/{id}/prototype/generate` - Generate prototype
- GET `/api/projects/{id}/prototype` - Get prototype

### Export
- GET `/api/projects/{id}/export/srs` - Export SRS
- GET `/api/projects/{id}/export/wireframes` - Export wireframes as ZIP
- GET `/api/projects/{id}/export/flows` - Export flows
- GET `/api/projects/{id}/export/prototype` - Export prototype

### Admin (Optional)
- GET `/api/admin/users` - List all users
- PUT `/api/admin/users/{id}/role` - Update user role
- GET `/api/admin/projects` - List all projects

## AI Prompt Engineering Strategy

### 1. Requirement Gathering Prompts
```python
REQUIREMENT_QUESTIONS_PROMPT = """
You are a product manager conducting a discovery session.
Based on the following project information:
- Project Name: {project_name}
- Product Type: {product_type}
- Target Users: {target_users}

Generate 10-15 specific questions to gather detailed requirements.
Questions should cover:
1. Core features and functionality
2. User goals and pain points
3. Technical constraints
4. Non-functional requirements (performance, security, etc.)
5. Success metrics

Return as JSON array with format:
[
  {"key": "question_1", "text": "What is...", "type": "text"},
  {"key": "question_2", "text": "Select...", "type": "multiple_choice", "options": [...]}
]
"""

SRS_GENERATION_PROMPT = """
Based on the following requirement answers, generate a comprehensive SRS document.

Project: {project_name}
Type: {product_type}
Answers: {answers}

Generate a structured SRS with these sections:
1. Introduction & Purpose
2. Functional Requirements (detailed, numbered)
3. Non-Functional Requirements
4. User Stories
5. Acceptance Criteria
6. Constraints & Assumptions

Return as structured JSON.
"""
```

### 2. Wireframe Generation Prompts
```python
WIREFRAME_PROMPT = """
Based on the SRS requirements, generate wireframe specifications for key screens.

Requirements: {srs_summary}

For each screen, provide:
1. Screen name
2. Layout structure (header, main, footer, sidebar)
3. Components (buttons, forms, lists, etc.)
4. Component positions and sizes
5. Navigation flow

Return as JSON with screen definitions.
"""
```

### 3. User Flow Generation Prompts
```python
USER_FLOW_PROMPT = """
Create user flow diagrams based on the wireframes and requirements.

Wireframes: {wireframes}
User Stories: {user_stories}

Generate flows for key user journeys:
1. Primary user flows (e.g., onboarding, core feature usage)
2. Alternative paths
3. Error states

Return as graph structure (nodes and edges) in JSON.
"""
```

## File Structure

```
product-discovery-app/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── project.py
│   │   │   ├── requirement.py
│   │   │   └── design.py
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── project.py
│   │   │   └── design.py
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── deps.py
│   │   │   └── endpoints/
│   │   │       ├── auth.py
│   │   │       ├── projects.py
│   │   │       ├── requirements.py
│   │   │       ├── design.py
│   │   │       └── export.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── ai_service.py
│   │   │   ├── srs_service.py
│   │   │   ├── wireframe_service.py
│   │   │   ├── flow_service.py
│   │   │   └── export_service.py
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── auth.py
│   │       └── validators.py
│   ├── alembic/
│   ├── tests/
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── auth/
│   │   │   │   ├── Login.tsx
│   │   │   │   └── Register.tsx
│   │   │   ├── common/
│   │   │   │   ├── Navbar.tsx
│   │   │   │   ├── Footer.tsx
│   │   │   │   └── Loading.tsx
│   │   │   ├── dashboard/
│   │   │   │   ├── Dashboard.tsx
│   │   │   │   └── ProjectCard.tsx
│   │   │   ├── wizard/
│   │   │   │   ├── ProjectWizard.tsx
│   │   │   │   ├── ProjectInfo.tsx
│   │   │   │   ├── RequirementGathering.tsx
│   │   │   │   └── RequirementSummary.tsx
│   │   │   ├── design/
│   │   │   │   ├── WireframeViewer.tsx
│   │   │   │   ├── FlowDiagram.tsx
│   │   │   │   ├── PrototypeViewer.tsx
│   │   │   │   └── AISuggestions.tsx
│   │   │   └── export/
│   │   │       └── ExportPanel.tsx
│   │   ├── contexts/
│   │   │   ├── AuthContext.tsx
│   │   │   └── ProjectContext.tsx
│   │   ├── services/
│   │   │   ├── api.ts
│   │   │   ├── auth.service.ts
│   │   │   ├── project.service.ts
│   │   │   └── design.service.ts
│   │   ├── types/
│   │   │   ├── user.ts
│   │   │   ├── project.ts
│   │   │   └── design.ts
│   │   ├── utils/
│   │   │   ├── constants.ts
│   │   │   └── helpers.ts
│   │   ├── pages/
│   │   │   ├── Home.tsx
│   │   │   ├── Dashboard.tsx
│   │   │   ├── ProjectCreate.tsx
│   │   │   └── ProjectView.tsx
│   │   ├── App.tsx
│   │   ├── index.tsx
│   │   └── routes.tsx
│   ├── package.json
│   ├── tsconfig.json
│   └── tailwind.config.js
└── README.md
```

## Development Phases

### Phase 1: Foundation (Week 1-2)
- Set up project structure
- Database setup and migrations
- Basic authentication system
- Landing page and dashboard

### Phase 2: Requirement Gathering (Week 3-4)
- Project creation wizard
- AI question generation
- Requirement capture interface
- SRS generation

### Phase 3: Design Generation (Week 5-7)
- Wireframe generation and viewer
- User flow generation
- Prototype creation
- AI suggestions

### Phase 4: Export & Polish (Week 8-9)
- Export functionality
- Admin panel
- Testing and bug fixes
- Documentation

### Phase 5: Deployment (Week 10)
- Production setup
- Performance optimization
- Security hardening
- Go live

## Security Considerations

1. **Authentication**: JWT with short expiry + refresh tokens
2. **Password Storage**: bcrypt with salt rounds
3. **API Rate Limiting**: Prevent abuse
4. **Input Validation**: All inputs validated server-side
5. **SQL Injection Prevention**: Use ORM parameterized queries
6. **XSS Prevention**: Sanitize user inputs
7. **CORS**: Proper CORS configuration
8. **Environment Variables**: Sensitive data in .env files

## Performance Optimization

1. **Database Indexing**: Index frequently queried columns
2. **Caching**: Redis for session and API response caching
3. **Lazy Loading**: Load components and data on demand
4. **API Pagination**: Paginate large datasets
5. **Image Optimization**: Compress generated images
6. **Code Splitting**: React lazy loading
7. **CDN**: Static assets via CDN

## Next Steps

Now I'll implement the complete code in the following order:
1. Backend setup and core models
2. Authentication system
3. Project and requirement APIs
4. AI services integration
5. Design generation services
6. Frontend components
7. Integration and testing