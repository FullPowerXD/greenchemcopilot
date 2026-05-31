# GreenChem Copilot

An AI-powered Green Chemistry Assistant that analyzes uploaded chemistry experiment PDFs, extracts chemical compounds, evaluates environmental and safety risks, recommends greener alternatives, and provides explainable scientific recommendations.

## Architecture

```
greenchen-copilot/
├── backend/                # FastAPI Python backend
│   ├── app/
│   │   ├── main.py         # FastAPI application entry point
│   │   ├── config.py       # Configuration & settings
│   │   ├── database.py     # SQLAlchemy + SQLite setup
│   │   ├── models.py       # Database models
│   │   ├── schemas.py      # Pydantic schemas
│   │   ├── routers/
│   │   │   ├── analyses.py # Analysis CRUD + pipeline
│   │   │   ├── knowledge.py# RAG knowledge management
│   │   │   └── reports.py  # Report download
│   │   ├── services/
│   │   │   ├── pdf_extractor.py     # PDF text extraction
│   │   │   ├── chem_extractor.py    # Chemical compound extraction
│   │   │   ├── scoring_engine.py    # Algorithmic green scoring
│   │   │   ├── rag_engine.py        # ChromaDB vector retrieval
│   │   │   ├── llm_service.py       # OpenRouter LLM integration
│   │   │   └── report_generator.py  # PDF report generation
│   │   └── utils/
│   │       └── molecule_validator.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/               # React + TypeScript frontend
│   ├── src/
│   │   ├── components/     # UI components (shadcn-style)
│   │   ├── pages/          # Page components
│   │   ├── lib/            # API client & utilities
│   │   └── types/          # TypeScript types
│   ├── package.json
│   ├── vite.config.ts
│   └── tailwind.config.js
├── .env.example
└── README.md
```

## Features

- **PDF Upload & Analysis**: Upload chemistry experiment PDFs for automated analysis
- **Chemical Extraction**: Identifies chemical compounds with PubChem validation
- **Scientific Scoring Engine**: Algorithmic scoring (Toxicity, Environmental Impact, Biodegradability, Green Score)
- **RAG Knowledge Base**: ChromaDB vector database for scientific document retrieval
- **LLM Integration**: Configurable OpenRouter API for AI recommendations
- **Explainable AI (XAI)**: Every recommendation includes scientific explanation, sources, and confidence scores
- **Human-in-the-Loop Validation**: Approve or reject AI recommendations before finalizing
- **Report Generation**: Downloadable PDF reports with full analysis

## Scoring Formula

```
Green Score = 0.4 × Safety + 0.3 × Biodegradability + 0.3 × Environmental Impact

Safety = 100 - Toxicity Score
Environmental Impact = 100 - Environmental Risk Score
```

Scores range from 0-100 (higher = greener).

## Prerequisites

- Python 3.10+
- Node.js 18+
- npm

## Installation

### 1. Clone and navigate

```bash
git clone <repo-url>
cd greenchen-copilot
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate
# Activate (macOS/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment config
copy .env.example .env
# Edit .env with your OpenRouter API key

# Run the backend
uvicorn app.main:app --reload --port 8000
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

### 4. Access the application

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## API Endpoints

### Analyses
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/analyses/upload` | Upload PDF for analysis |
| GET | `/api/analyses/` | List all analyses |
| GET | `/api/analyses/{id}` | Get analysis details |
| PUT | `/api/analyses/{id}/validate` | Human validation (approve/reject) |
| POST | `/api/analyses/{id}/generate-report` | Generate PDF report |

### Knowledge Base (RAG)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/knowledge/upload` | Upload document to RAG |
| GET | `/api/knowledge/` | List all knowledge documents |
| DELETE | `/api/knowledge/{id}` | Delete document from RAG |
| GET | `/api/knowledge/stats` | Knowledge base statistics |

### Reports
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/reports/{filename}` | Download generated report |

## Workflow

1. **Upload** a chemistry experiment PDF
2. **Extraction** pipeline identifies chemical compounds
3. **Scoring engine** calculates green chemistry metrics
4. **RAG system** retrieves relevant scientific context
5. **LLM** generates safer alternatives and recommendations
6. **Human expert** reviews and validates recommendations
7. **PDF report** is generated with full analysis

## Configuration

Environment variables (`.env`):

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENROUTER_API_KEY` | OpenRouter API key | (required) |
| `LLM_MODEL` | LLM model | `deepseek/deepseek-chat` |
| `DATABASE_URL` | SQLite database path | `sqlite:///./greenchen.db` |
| `CHROMADB_DIR` | ChromaDB storage directory | `./chromadb` |

## Tech Stack

- **Frontend**: React, TypeScript, TailwindCSS, Shadcn UI, Recharts
- **Backend**: FastAPI, SQLAlchemy, SQLite
- **Vector DB**: ChromaDB with sentence-transformers
- **LLM**: OpenRouter API (configurable models)
- **PDF**: PyMuPDF, ReportLab

## License

MIT
