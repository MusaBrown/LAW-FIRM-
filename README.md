# LegalFlow - AI-Powered Legal Case Management System

A comprehensive, production-ready legal case management and analytics platform built for modern law firms. Features AI-powered case outcome prediction, semantic document search, and intelligent legal assistant capabilities.

![Architecture](docs/architecture.png)

## 🚀 Features

### Core Case Management
- **Case Tracking**: Full lifecycle management from intake to resolution
- **Client Management**: Comprehensive client profiles with conflict checking
- **Document Management**: Upload, OCR, and semantic search across all documents
- **Deadline Management**: Automatic calculation of statutory deadlines and reminders
- **Billing Integration**: Track hours and generate invoices

### AI & Analytics
- **Case Outcome Prediction**: ML-powered win probability and risk assessment
- **Semantic Search**: Vector-based document and precedent search
- **AI Legal Assistant**: RAG-powered chatbot with case law integration
- **Analytics Dashboard**: Win rates, revenue forecasting, and performance metrics
- **Document Clustering**: Automatic organization of case files

### Security & Compliance
- **JWT Authentication**: Role-based access control (Admin/Partner/Associate/Paralegal)
- **Field-level Encryption**: Secure storage of sensitive client data
- **Audit Logging**: Complete activity tracking
- **Data Retention**: Automated archival of closed cases

## 🏗️ Architecture

```mermaid
graph TB
    subgraph Frontend
        A[React + TailwindCSS]
        B[React Query]
        C[Recharts]
    end
    
    subgraph Backend
        D[FastAPI]
        E[SQLAlchemy]
        F[Redis Cache]
    end
    
    subgraph ML/AI
        G[Case Predictor]
        H[Embeddings Service]
        I[LLM Service]
    end
    
    subgraph Storage
        J[PostgreSQL]
        K[MinIO/S3]
        L[ChromaDB/FAISS]
    end
    
    A -->|HTTP/REST| D
    D --> E
    D --> F
    D --> G
    D --> H
    D --> I
    E --> J
    H --> L
    D --> K
```

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| **Backend** | Python 3.11, FastAPI, SQLAlchemy |
| **Frontend** | React 18, TailwindCSS, React Query, Recharts |
| **Database** | PostgreSQL 15 (production), SQLite (dev) |
| **ML/AI** | scikit-learn, XGBoost, sentence-transformers, OpenAI |
| **Storage** | MinIO (S3-compatible), Local filesystem |
| **Cache** | Redis |
| **Vector DB** | FAISS / ChromaDB |
| **OCR** | Tesseract, pdfplumber |

## 📦 Quick Start

### Prerequisites
- Docker & Docker Compose
- Node.js 20+ (for local frontend development)
- Python 3.11+ (for local backend development)

### Option 1: Docker Compose (Recommended)

1. **Clone and configure:**
```bash
git clone <repository>
cd lawfirm
cp .env.example .env
# Edit .env with your configuration
```

2. **Start all services:**
```bash
docker-compose up -d
```

3. **Run database migrations:**
```bash
docker-compose exec backend alembic upgrade head
```

4. **Seed the database:**
```bash
docker-compose exec backend python seed_database.py
```

5. **Access the application:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/api/docs

### Option 2: Local Development

#### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Create database
createdb lawfirm_db

# Run migrations
alembic upgrade head

# Seed database
python seed_database.py

# Start server
uvicorn app.main:app --reload
```

#### Frontend Setup
```bash
cd frontend
npm install
npm start
```

## 🔐 Default Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@lawfirm.com | admin123 |
| Partner | partner@lawfirm.com | lawyer123 |
| Associate | associate@lawfirm.com | lawyer123 |
| Paralegal | paralegal@lawfirm.com | lawyer123 |

## 📊 API Endpoints

### Authentication
- `POST /api/auth/login` - User login
- `POST /api/auth/refresh` - Refresh token
- `GET /api/auth/me` - Current user info

### Cases
- `GET /api/cases` - List cases with filters
- `POST /api/cases` - Create new case
- `GET /api/cases/{id}` - Get case details
- `PUT /api/cases/{id}` - Update case
- `POST /api/cases/{id}/analyze` - Trigger AI analysis
- `GET /api/cases/{id}/insights` - Get AI insights

### Documents
- `POST /api/documents/upload` - Upload document
- `GET /api/documents` - List documents
- `POST /api/documents/search/semantic` - Semantic search

### AI
- `POST /api/ai/chat` - Chat with AI assistant
- `POST /api/ai/cases/{id}/generate-strategy` - Generate legal strategy
- `POST /api/ai/cases/{id}/draft-motion` - Draft motion/document

### Analytics
- `GET /api/analytics/dashboard` - Dashboard metrics
- `GET /api/analytics/win-rates` - Win rate analysis
- `GET /api/analytics/financial` - Financial analytics

## 🤖 AI/ML Features

### Case Outcome Prediction
Uses Gradient Boosting Classifier with features:
- Case type and jurisdiction
- Client history
- Opposing counsel rating
- Evidence strength

Output:
- Win probability (0-100%)
- Risk score (0-100)
- Predicted resolution timeline
- Key influencing factors (SHAP values)

### Semantic Search
- Document embeddings using sentence-transformers (all-MiniLM-L6-v2)
- Cosine similarity for relevance ranking
- Support for natural language queries like "Find contracts with termination clauses"

### AI Legal Assistant
- RAG (Retrieval Augmented Generation) architecture
- Context-aware responses using case documents
- Integration with legal precedent database
- Document drafting capabilities

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | postgresql://... |
| `REDIS_URL` | Redis connection string | redis://localhost:6379 |
| `SECRET_KEY` | JWT signing key | - |
| `OPENAI_API_KEY` | OpenAI API key (optional) | - |
| `USE_LOCAL_LLM` | Use local LLM via Ollama | false |
| `OLLAMA_HOST` | Ollama server URL | http://localhost:11434 |

### LLM Options

**Option 1: OpenAI (Cloud)**
```env
OPENAI_API_KEY=sk-your-key
USE_LOCAL_LLM=false
```

**Option 2: Local LLM (Ollama)**
```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Pull model
ollama pull llama3.1:70b

# Configure
USE_LOCAL_LLM=true
OLLAMA_HOST=http://localhost:11434
```

## 📁 Project Structure

```
.
├── backend/
│   ├── app/
│   │   ├── api/              # API route handlers
│   │   ├── core/             # Config, database, security
│   │   ├── models/           # SQLAlchemy models
│   │   ├── schemas/          # Pydantic schemas
│   │   ├── services/         # Business logic
│   │   └── ml/               # ML/AI components
│   ├── alembic/              # Database migrations
│   ├── seed_database.py      # Seed data script
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── pages/            # Page components
│   │   ├── context/          # React context
│   │   ├── services/         # API services
│   │   └── hooks/            # Custom hooks
│   └── Dockerfile
├── db/init/                  # Database initialization
├── docker-compose.yml
└── README.md
```

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## 🚢 Deployment

### Production Checklist
- [ ] Change default passwords
- [ ] Set strong SECRET_KEY
- [ ] Configure production database
- [ ] Enable HTTPS/TLS
- [ ] Set up monitoring and logging
- [ ] Configure backup strategy
- [ ] Review and adjust file upload limits
- [ ] Set up proper CORS origins

### Docker Production
```bash
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

## 📝 License

This project is proprietary software. All rights reserved.

## 🤝 Contributing

Please read [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.

## 📞 Support

For support, email support@lawfirm.com or open an issue in the repository.

---

**Note**: This software handles privileged attorney-client information. Ensure proper security measures are in place before production deployment. AI-generated content should always be reviewed by a licensed attorney.
