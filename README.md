# Enterprise RAG Knowledge Assistant

<div align="center">

![Next.js](https://img.shields.io/badge/Next.js-15-black?style=for-the-badge&logo=next.js)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-336791?style=for-the-badge&logo=postgresql)
![Redis](https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis)

**Production-grade RAG system for enterprise knowledge management**

[Features](#features) • [Architecture](#architecture) • [Quick Start](#quick-start) • [Deployment](#deployment) • [API Documentation](#api-documentation)

</div>

---

## Overview

Enterprise RAG Knowledge Assistant is a comprehensive full-stack application that provides AI-powered knowledge management for DevOps, SRE, and Engineering teams. It combines advanced hybrid retrieval (BM25 + Vector search) with large language models to deliver accurate, context-aware answers with source citations.

## Features

### Core Capabilities
- 🔍 **Hybrid Retrieval Pipeline** - Combines BM25 sparse retrieval with FAISS dense vector search
- 🧠 **Conversational AI** - Context-aware chat with streaming responses
- 📄 **Document Ingestion** - Support for PDF, DOCX, TXT, and Markdown files
- 🔄 **Automatic Chunking** - Semantic and recursive chunking strategies
- 📊 **Analytics Dashboard** - Real-time metrics and performance tracking
- 🔐 **Role-Based Access** - Admin, Engineer, and Viewer roles with JWT authentication

### Technical Features
- Cross-encoder reranking for improved retrieval quality
- Redis-backed conversation memory
- Markdown rendering with syntax highlighting
- Source citations with page references
- Real-time streaming responses

## Architecture

```mermaid
graph TB
    subgraph "Frontend"
        FE[Next.js 15<br/>TypeScript<br/>TailwindCSS<br/>shadcn/ui]
    end

    subgraph "API Gateway"
        GW[FastAPI<br/>Python 3.11]
    end

    subgraph "RAG Pipeline"
        QE[Query Expansion]
        BM25[BM25 Retrieval]
        FAISS[FAISS Vector Store]
        RER[Cross-Encoder<br/>Reranker]
        LLM[LLM Generation]
    end

    subgraph "Storage"
        PG[(PostgreSQL)]
        REDIS[(Redis)]
    end

    subgraph "External"
        OPENROUTER[OpenRouter API]
        SENTENCE[Sentence<br/>Transformers]
    end

    FE --> GW
    GW --> QE
    QE --> BM25
    QE --> FAISS
    BM25 --> RER
    FAISS --> RER
    RER --> LLM
    LLM --> OPENROUTER
    GW --> PG
    GW --> REDIS
    FAISS --> SENTENCE
```

## Tech Stack

| Layer | Technology |
|-------|------------|
| **Frontend** | Next.js 15, TypeScript, TailwindCSS, shadcn/ui, Zustand, Recharts |
| **Backend** | FastAPI, Python 3.11, SQLAlchemy |
| **Database** | PostgreSQL, Redis |
| **RAG** | LangChain, FAISS, BM25, Cross-Encoder |
| **Embeddings** | BAAI/bge-small-en-v1.5 |
| **LLM** | OpenRouter-compatible APIs (DeepSeek, Llama, Qwen) |

## Quick Start

### Prerequisites
- Node.js 18+
- Python 3.11+
- PostgreSQL 14+
- Redis 7+

### Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp ../.env.example .env
# Edit .env with your configuration

# Run migrations (requires PostgreSQL)
alembic upgrade head

# Start the backend server
uvicorn main:app --reload --port 8000
```

### Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Copy environment file
cp ../.env.example .env.local
# Edit .env.local with your API URL

# Start development server
npm run dev
```

### Access the Application

- Frontend: http://localhost:3000
- API Docs: http://localhost:8000/docs

## Project Structure

```
ent_RAG/
├── frontend/                 # Next.js 15 Frontend
│   ├── app/
│   │   ├── (auth)/          # Login & Register
│   │   ├── (protected)/     # Protected routes
│   │   ├── globals.css
│   │   ├── layout.tsx
│   │   └── page.tsx
│   ├── components/          # UI Components
│   │   ├── ui/              # shadcn/ui components
│   │   ├── chat/            # Chat components
│   │   └── analytics/       # Chart components
│   ├── stores/              # Zustand stores
│   ├── lib/                 # API & utilities
│   └── types/               # TypeScript types
│
├── backend/                  # FastAPI Backend
│   ├── api/v1/
│   │   ├── auth/            # Authentication
│   │   ├── documents/       # Document management
│   │   ├── chat/            # Chat endpoints
│   │   ├── feedback/       # User feedback
│   │   ├── analytics/       # Analytics & metrics
│   │   └── admin/           # Admin operations
│   ├── core/                # Config & security
│   ├── models/              # SQLAlchemy models
│   ├── services/            # Business logic
│   ├── rag/                 # RAG pipeline
│   │   ├── pipeline.py      # Main pipeline
│   │   ├── embeddings.py    # Sentence transformers
│   │   ├── vector_store.py  # FAISS index
│   │   ├── retrieval.py     # BM25 retrieval
│   │   ├── reranking.py     # Cross-encoder
│   │   └── memory.py        # Redis memory
│   └── ingestion/           # Document processing
│
├── .env.example             # Environment template
└── README.md               # This file
```

## API Documentation

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register new user |
| POST | `/api/v1/auth/login` | Login and get tokens |
| POST | `/api/v1/auth/refresh` | Refresh access token |
| GET | `/api/v1/auth/me` | Get current user |

### Documents

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/documents/upload` | Upload document |
| GET | `/api/v1/documents` | List documents |
| GET | `/api/v1/documents/{id}` | Get document details |
| DELETE | `/api/v1/documents/{id}` | Delete document |
| POST | `/api/v1/documents/{id}/reindex` | Re-index document |

### Chat

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/chat` | Send message (non-streaming) |
| POST | `/api/v1/chat/stream` | Send message (streaming) |
| GET | `/api/v1/chat/conversations` | List conversations |
| POST | `/api/v1/chat/conversations` | Create conversation |
| GET | `/api/v1/chat/conversations/{id}` | Get conversation messages |

### Analytics

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/analytics/overview` | Get overview metrics |
| GET | `/api/v1/analytics/usage` | Get usage trends |
| GET | `/api/v1/analytics/topics` | Get top search topics |
| GET | `/api/v1/analytics/performance` | Get performance metrics |
| GET | `/api/v1/analytics/logs` | Get query logs |

### Admin

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/admin/users` | List users |
| PUT | `/api/v1/admin/users/{id}` | Update user |
| GET | `/api/v1/admin/jobs` | Get ingestion jobs |
| POST | `/api/v1/admin/reindex-all` | Re-index all documents |
| GET | `/api/v1/admin/system` | Get system stats |

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://...@localhost:5432/rag_assistant` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `SECRET_KEY` | JWT signing key | Required |
| `OPENROUTER_API_KEY` | LLM API key | Required |
| `EMBEDDING_MODEL` | Sentence transformer model | `BAAI/bge-small-en-v1.5` |
| `NEXT_PUBLIC_API_URL` | Frontend API URL | `http://localhost:8000` |

## Deployment

### Vercel (Frontend)

1. Push code to GitHub
2. Import project in Vercel
3. Add environment variables
4. Deploy

### Render/Railway (Backend)

1. Connect GitHub repository
2. Set environment variables
3. Deploy from Docker or directly

## Evaluation Metrics

The RAG pipeline is evaluated using:

- **Recall@K** - Proportion of relevant documents retrieved
- **MRR (Mean Reciprocal Rank)** - Average of reciprocal ranks
- **Faithfulness** - LLM response alignment with context
- **Answer Relevance** - Quality of generated answers

## Roadmap

- [x] Authentication with JWT
- [x] Document upload and chunking
- [x] Hybrid retrieval (BM25 + FAISS)
- [x] Cross-encoder reranking
- [x] Streaming chat responses
- [x] Redis conversation memory
- [x] Analytics dashboard
- [ ] Evaluation pipeline with RAGAS
- [ ] Multi-modal document support
- [ ] Custom embedding fine-tuning

## License

MIT License - See LICENSE file for details.

---

<div align="center">

**Built with ❤️ for enterprise knowledge management**

</div>