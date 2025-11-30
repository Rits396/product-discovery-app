# 🚀 ProductForge - AI-Powered Product Discovery

<div align="center">

![ProductForge](https://img.shields.io/badge/ProductForge-AI%20Powered-a855f7?style=for-the-badge)
![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react)
![FastAPI](https://img.shields.io/badge/FastAPI-Python-009688?style=for-the-badge&logo=fastapi)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?style=for-the-badge&logo=typescript)

**Transform your product ideas into comprehensive requirements, wireframes, and interactive prototypes—automatically.**

</div>

---

## ✨ Features

### 🤖 AI-Powered Discovery
- **Smart Questions** - AI generates targeted questions based on your product type
- **Requirement Gathering** - Comprehensive coverage across functional, non-functional, and technical aspects
- **Suggestions** - AI identifies gaps and provides improvement recommendations

### 📄 Automatic Documentation
- **SRS Generation** - Complete Software Requirements Specification documents
- **Export Options** - PDF, Word, and Markdown formats
- **Version Control** - Track document versions and updates

### 🎨 Design Generation
- **Wireframes** - AI-generated screen layouts based on requirements
- **User Flows** - Navigation diagrams showing user journeys
- **Interactive Prototypes** - Clickable HTML prototypes with animations

### 🔐 Enterprise Ready
- **JWT Authentication** - Secure token-based auth
- **Role Management** - User and Admin roles
- **Project Management** - Create, duplicate, and manage multiple projects

---

## 🏗️ Tech Stack

### Frontend
- **React 18** with TypeScript
- **Material-UI** for components
- **Framer Motion** for animations
- **React Router** for navigation
- **Axios** for API calls

### Backend
- **FastAPI** (Python)
- **SQLAlchemy** ORM
- **SQLite/PostgreSQL** database
- **OpenAI/Anthropic** for AI generation
- **ReportLab** for PDF generation
- **python-docx** for Word documents

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- OpenAI or Anthropic API key

### Backend Setup

```bash
# Navigate to project directory
cd product-discovery-app

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
# Copy env.example.txt to .env and add your API keys

# Run the backend
cd app
python main.py
```

Backend runs at: `http://localhost:8000`
API docs at: `http://localhost:8000/docs`

### Frontend Setup

```bash
# From project root
cd product-discovery-app

# Install dependencies
npm install

# Create .env file with:
# REACT_APP_API_URL=http://localhost:8000

# Start development server
npm start
```

Frontend runs at: `http://localhost:3000`

---

## 📁 Project Structure

```
product-discovery-app/
├── app/                          # Backend (Python/FastAPI)
│   ├── api/endpoints/            # API routes
│   │   ├── auth.py              # Authentication endpoints
│   │   ├── projects.py          # Project CRUD
│   │   ├── requirements.py      # Requirements endpoints
│   │   └── design.py            # Design generation endpoints
│   ├── models/                   # Database models
│   │   ├── user.py
│   │   ├── project.py
│   │   ├── requirement.py
│   │   └── design.py
│   ├── schemas/                  # Pydantic schemas
│   ├── services/                 # Business logic
│   │   ├── ai_service.py        # AI integration
│   │   └── export_service.py    # Document export
│   ├── utils/                    # Utilities
│   │   └── auth.py              # JWT utilities
│   ├── config.py                # Configuration
│   ├── database.py              # Database setup
│   └── main.py                  # FastAPI app
│
├── src/                          # Frontend (React/TypeScript)
│   ├── components/
│   │   └── auth/                # Auth components
│   ├── contexts/
│   │   └── AuthContext.tsx      # Auth state management
│   ├── pages/
│   │   ├── Landing.tsx          # Landing page
│   │   ├── Dashboard.tsx        # Project dashboard
│   │   └── ProjectWizard.tsx    # Main wizard
│   ├── services/
│   │   ├── api.ts               # Axios instance
│   │   ├── auth.service.ts      # Auth API calls
│   │   └── project.service.ts   # Project API calls
│   ├── types/
│   │   └── index.ts             # TypeScript types
│   ├── App.tsx                  # Main app
│   └── index.tsx                # Entry point
│
├── public/                       # Static files
├── package.json                  # NPM dependencies
├── requirements.txt              # Python dependencies
└── tsconfig.json                # TypeScript config
```

---

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# Database
DATABASE_URL=sqlite:///./product_discovery.db

# Security
SECRET_KEY=your-secret-key-here

# AI Provider (choose one)
AI_PROVIDER=openai
OPENAI_API_KEY=sk-your-openai-key

# OR
AI_PROVIDER=anthropic
ANTHROPIC_API_KEY=your-anthropic-key

# Debug
DEBUG=True
```

Create a `.env` file for the frontend:

```env
REACT_APP_API_URL=http://localhost:8000
```

---

## 📖 API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | Login user |
| GET | `/api/auth/me` | Get current user |
| POST | `/api/auth/refresh` | Refresh tokens |

### Projects
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/projects` | List projects |
| POST | `/api/projects` | Create project |
| GET | `/api/projects/{id}` | Get project |
| PUT | `/api/projects/{id}` | Update project |
| DELETE | `/api/projects/{id}` | Delete project |

### Requirements
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/projects/{id}/requirements` | List requirements |
| POST | `/api/projects/{id}/requirements/generate` | Generate AI questions |
| POST | `/api/projects/{id}/requirements/answers` | Submit answers |

### Design
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/projects/{id}/srs/generate` | Generate SRS |
| GET | `/api/projects/{id}/srs/export` | Export SRS |
| POST | `/api/projects/{id}/wireframes/generate` | Generate wireframes |
| POST | `/api/projects/{id}/flows/generate` | Generate user flows |
| POST | `/api/projects/{id}/prototype/generate` | Generate prototype |

---

## 🎯 Usage Flow

1. **Register/Login** - Create an account or sign in
2. **Create Project** - Enter project name, type, and target users
3. **Gather Requirements** - Answer AI-generated questions across categories
4. **Generate SRS** - Create comprehensive requirements document
5. **Generate Wireframes** - AI creates screen layouts
6. **Generate User Flows** - Create navigation diagrams
7. **Generate Prototype** - Get clickable interactive prototype
8. **Export** - Download SRS, wireframes, or prototype HTML

---

## 🔐 Security

- JWT-based authentication with access/refresh tokens
- bcrypt password hashing
- CORS protection
- SQL injection prevention via ORM
- Input validation with Pydantic

---

## 🚢 Deployment

### Backend (Example: Railway/Render)

```bash
# Add Procfile
echo "web: uvicorn app.main:app --host 0.0.0.0 --port \$PORT" > Procfile

# Set environment variables in dashboard
# Deploy via Git
```

### Frontend (Example: Vercel/Netlify)

```bash
# Build
npm run build

# Deploy via CLI or Git integration
```

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

---

## 📝 License

This project is provided for educational and commercial use.

---

## 🙏 Acknowledgments

- OpenAI/Anthropic for AI capabilities
- FastAPI for the excellent Python web framework
- Material-UI for beautiful React components
- The React and Python communities

---

<div align="center">

**Built with ❤️ for product builders**

[Get Started](http://localhost:3000) · [API Docs](http://localhost:8000/docs) · [Report Bug](https://github.com/your-repo/issues)

</div>
