# DevDocs-AI: A Multimodal Conversational Interface for Intelligent Documentation Assistance

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Next.js](https://img.shields.io/badge/Next.js-14.0-black)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-009688)](https://fastapi.tiangolo.com/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0+-blue)](https://www.typescriptlang.org/)
[![Python](https://img.shields.io/badge/Python-3.9+-blue)](https://www.python.org/)

> **Transform how developers interact with documentation through AI-powered natural language conversations**

DevDocs-AI is an intelligent documentation assistant that leverages Retrieval-Augmented Generation (RAG) to help developers understand complex API specifications, SDK manuals, and technical documentation. Simply upload your documents, ask questions in natural language—or even speak them—and receive accurate, contextual answers with source citations.

---

## 📖 Table of Contents

- [Features](#-features)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Getting Started](#-getting-started)
- [Configuration](#-configuration)
- [Project Structure](#-project-structure)
- [Usage](#-usage)
- [Development](#-development)
- [Deployment](#-deployment)
- [Human-Computer Interaction Analysis](#-human-computer-interaction-analysis)
- [Contributing](#-contributing)
- [Testing](#-testing)
- [Troubleshooting](#-troubleshooting)
- [License](#-license)

---

## ✨ Features

### Core Capabilities

- **📄 Multi-Format Document Support**
  - Upload API specifications (OpenAPI YAML/JSON)
  - Process SDK documentation (PDF)
  - Import technical guides (Markdown)
  - Automatic format detection and parsing

- **🤖 RAG-Powered Question Answering**
  - Natural language query processing
  - Context-aware responses using GPT models
  - Semantic search with vector embeddings
  - Intelligent fallback mechanisms (GPT-3.5-turbo to GPT-4)

- **🎤 Multimodal Interaction**
  - **Voice Input**: Ask questions using your microphone or upload audio files
  - **Text-to-Speech**: Listen to answers with 6 different AI voices (alloy, echo, fable, onyx, nova, shimmer)
  - **Adjustable Playback**: Control speed from 0.25x to 4.0x
  - **Single Audio Playback**: Prevents audio overlap for better user experience

- **🔗 Source Citations & Transparency**
  - Every answer includes links to original documentation
  - View exact text chunks used for context
  - Trace AI reasoning back to source material

- **👥 Multi-User Support**
  - Secure authentication via Supabase Auth
  - User-specific document libraries
  - Row-level security for data isolation
  - Session persistence across devices

- **📊 Feedback & Analytics**
  - Rate answer quality (thumbs up/down)
  - Query pattern analysis
  - Usage insights and metrics
  - Optional Apache Spark integration for advanced analytics

- **🔄 Real-Time Processing**
  - Async document processing with Kafka
  - Live upload status indicators
  - Streaming response generation
  - Progress feedback throughout operations

---

## 🏗️ Architecture

DevDocs-AI employs a modern microservices architecture designed for scalability, performance, and maintainability.

### System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                           │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Next.js Frontend (TypeScript + Tailwind CSS)            │  │
│  │  • Chat Interface      • Document Upload                 │  │
│  │  • Voice I/O           • Dashboard                       │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────┬───────────────────────────────────────┘
                          │ REST API / WebSocket
┌─────────────────────────▼───────────────────────────────────────┐
│                      BACKEND SERVICES                            │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  FastAPI Backend (Python)                                │  │
│  │  • RAG Service         • Document Processing             │  │
│  │  • STT/TTS Endpoints   • User Management                 │  │
│  └─────────────┬────────────────────────────────────────────┘  │
└────────────────┼─────────────────────────────────────────────────┘
                 │
        ┌────────┼────────┐
        │        │        │
┌───────▼──┐ ┌──▼────┐ ┌─▼──────────────┐
│  Kafka   │ │ OpenAI│ │   Supabase     │
│  Queue   │ │  API  │ │  PostgreSQL    │
│          │ │       │ │  + pgvector    │
│  Events  │ │ GPT   │ │  + Storage     │
│          │ │ Embed │ │  + Auth        │
└────┬─────┘ └───────┘ └────────────────┘
     │
┌────▼──────────────┐
│ Embedding Worker  │
│                   │
│ • Chunking        │
│ • Vectorization   │
│ • Storage         │
└───────────────────┘
```

### Data Flow

#### 1. Document Upload Pipeline
```
User Upload → Frontend → Backend API → Supabase Storage
                                     ↓
                              Kafka Event
                                     ↓
                            Embedding Worker
                                     ↓
                    ┌────────────────┼────────────────┐
                    ↓                ↓                ↓
              Document Split    Vectorize      Store Embeddings
                (Chunks)        (OpenAI)       (pgvector)
```

#### 2. Question Answering Pipeline
```
User Query → Frontend → Backend API → RAG Service
                                           ↓
                                    Vector Search
                                    (Semantic)
                                           ↓
                                  Retrieve Context
                                  (Top-K Chunks)
                                           ↓
                                    LLM Generation
                                    (OpenAI GPT)
                                           ↓
                                  Answer + Sources
                                           ↓
                                       Frontend
```

#### 3. Voice Interaction Flow
```
Voice Input → Frontend → Transcribe (Whisper) → Text Query → RAG Pipeline
                                                                   ↓
Text Output ← Frontend ← TTS (OpenAI) ← Text Answer ←─────────────┘
```

---

## 🛠️ Tech Stack

### Frontend
| Technology | Version | Purpose |
|------------|---------|---------|
| **Next.js** | 14.0.3 | React framework with App Router, SSR, and SSG |
| **TypeScript** | 5.x | Type-safe JavaScript development |
| **Tailwind CSS** | 3.3.6 | Utility-first CSS framework |
| **Radix UI** | Latest | Accessible headless UI components |
| **Framer Motion** | 10.16.5 | Smooth animations and transitions |
| **Zustand** | 5.0.9 | Lightweight state management |
| **TanStack Query** | 5.90.11 | Server state management & caching |
| **React Dropzone** | 14.2.3 | File upload with drag-and-drop |
| **Supabase JS** | 2.38.4 | Database and auth client |

### Backend
| Technology | Version | Purpose |
|------------|---------|---------|
| **FastAPI** | 0.104.0+ | High-performance async Python framework |
| **LangChain** | 0.1.0+ | LLM orchestration and RAG pipeline |
| **OpenAI** | 1.6.0+ | GPT models, embeddings, Whisper STT, TTS |
| **Supabase** | 2.0.2 | PostgreSQL database with pgvector |
| **Kafka** | 2.0.0+ | Message queue for async processing |
| **NLTK** | 3.8.0+ | Natural language processing |
| **PyPDF** | 3.17.0+ | PDF document parsing |
| **Uvicorn** | 0.24.0+ | ASGI server with async workers |

### Infrastructure
| Component | Technology | Purpose |
|-----------|------------|---------|
| **Database** | PostgreSQL + pgvector | Vector similarity search |
| **Storage** | Supabase Storage | Document file storage |
| **Auth** | Supabase Auth | User authentication & management |
| **Queue** | Apache Kafka | Event-driven document processing |
| **Analytics** | Apache Spark (optional) | Batch analytics and insights |
| **Containerization** | Docker + Docker Compose | Development and deployment |
| **Hosting** | Vercel (Frontend) + Render (Backend) | Production deployment |

---

## 🚀 Getting Started

### Prerequisites

Ensure you have the following installed:

- **Node.js** 18.x or higher
- **Python** 3.9 or higher
- **Git** for version control
- **Docker & Docker Compose** (optional, for containerized setup)

You'll also need accounts and API keys for:

- [Supabase](https://supabase.com) - Database, auth, and storage
- [OpenAI](https://platform.openai.com) - LLM, embeddings, and voice features

### Quick Start (Automated Setup)

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/devdocs-ai.git
   cd devdocs-ai
   ```

2. **Run the setup script**
   ```bash
   # Linux/macOS
   chmod +x setup.sh
   ./setup.sh

   # Windows
   .\setup.sh
   ```

3. **Follow the interactive prompts** to configure environment variables

4. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Manual Setup

#### 1. Clone and Navigate
```bash
git clone https://github.com/yourusername/devdocs-ai.git
cd devdocs-ai
```

#### 2. Set Up Supabase

1. Create a new project at [supabase.com](https://supabase.com)
2. Enable the pgvector extension:
   ```sql
   CREATE EXTENSION IF NOT EXISTS vector;
   ```
3. Run migrations from `supabase/migrations/` in order
4. Create a storage bucket named `api-docs`
5. Configure storage policies (see `setup-storage-bucket.sql`)

#### 3. Configure Environment Variables

**Frontend** (`frontend/.env.local`):
```bash
cp frontend/env.example frontend/.env.local
```

Edit `frontend/.env.local`:
```env
NEXT_PUBLIC_SUPABASE_URL=your_supabase_project_url
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_supabase_anon_key
NEXT_PUBLIC_API_URL=http://localhost:8000
```

**Backend** (`backend/.env`):
```bash
cp backend/env.example backend/.env
```

Edit `backend/.env`:
```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key
OPENAI_API_KEY=your_openai_api_key
KAFKA_BOOTSTRAP_SERVERS=localhost:9092
ALLOWED_ORIGINS=http://localhost:3000
```

#### 4. Install Dependencies

**Frontend**:
```bash
cd frontend
npm install
cd ..
```

**Backend**:
```bash
cd backend
pip install -r requirements.txt
cd ..
```

#### 5. Start Services

**Option A: Docker Compose (Recommended)**
```bash
docker-compose up --build
```

**Option B: Manual Start**

Terminal 1 - Frontend:
```bash
cd frontend
npm run dev
```

Terminal 2 - Backend:
```bash
cd backend
uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

Terminal 3 - Kafka (if using async processing):
```bash
docker-compose up kafka zookeeper
```

Terminal 4 - Embedding Worker:
```bash
cd backend
python embedding_worker.py
```

---

## ⚙️ Configuration

### Environment Variables Reference

#### Frontend Variables

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `NEXT_PUBLIC_SUPABASE_URL` | Supabase project URL | Yes | - |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Supabase anonymous key | Yes | - |
| `NEXT_PUBLIC_API_URL` | Backend API URL | Yes | `http://localhost:8000` |

#### Backend Variables

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `SUPABASE_URL` | Supabase project URL | Yes | - |
| `SUPABASE_SERVICE_ROLE_KEY` | Supabase service role key | Yes | - |
| `OPENAI_API_KEY` | OpenAI API key | Yes | - |
| `OPENAI_TTS_MODEL` | TTS model (tts-1 or tts-1-hd) | No | `tts-1` |
| `MAX_TTS_CHARS` | Max characters for TTS | No | `5000` |
| `MAX_AUDIO_UPLOAD_MB` | Max audio file size (MB) | No | `25` |
| `KAFKA_BOOTSTRAP_SERVERS` | Kafka server address | No | `localhost:9092` |
| `ALLOWED_ORIGINS` | CORS allowed origins | No | `*` |

### Database Configuration

The application uses the following Supabase tables:

- **`api_documents`** - Document metadata (title, type, user_id, status)
- **`api_chunks`** - Document chunks with embeddings (content, embedding vector)
- **`qa_feedback`** - User feedback on answers (rating, comment)
- **`query_logs`** - Analytics data (query, response_time, user_id)

See `supabase/migrations/` for complete schema definitions.

---

## 📁 Project Structure

```
devdocs-ai/
├── frontend/                      # Next.js frontend application
│   ├── app/                      # App Router (Next.js 13+)
│   │   ├── layout.tsx           # Root layout with auth provider
│   │   ├── page.tsx             # Main dashboard page
│   │   ├── globals.css          # Global styles and Tailwind
│   │   └── auth/
│   │       └── callback/        # Auth callback handler
│   │           └── page.tsx
│   ├── components/              # React components
│   │   ├── Dashboard.tsx        # Main dashboard container
│   │   ├── Sidebar.tsx          # Navigation and document list
│   │   ├── DocumentUpload.tsx   # File upload with drag-drop
│   │   ├── ChatInterface.tsx    # Q&A chat UI with voice
│   │   ├── DocumentList.tsx     # Document management
│   │   └── ProcessingStatus.tsx # Real-time status indicators
│   ├── hooks/                   # Custom React hooks
│   │   └── useTTSPlayer.ts     # Text-to-speech audio player
│   ├── utils/                   # Utility functions
│   │   ├── api.ts              # API client
│   │   └── sessionStorage.ts   # Local storage helpers
│   ├── package.json            # Frontend dependencies
│   ├── next.config.js          # Next.js configuration
│   ├── tailwind.config.js      # Tailwind CSS config
│   ├── tsconfig.json           # TypeScript config
│   └── Dockerfile              # Frontend container
│
├── backend/                     # FastAPI backend services
│   ├── api.py                  # Main API endpoints
│   ├── rag_service.py          # RAG operations (Q&A)
│   ├── supabase_client.py      # Database client
│   ├── kafka_producer.py       # Event producer
│   ├── redis_producer.py       # Alternative queue (Redis)
│   ├── embedding_worker.py     # Document processing worker
│   ├── utils/                  # Utility modules
│   │   ├── loaders.py         # Document loaders (PDF, YAML, MD)
│   │   └── splitters.py       # Text chunking strategies
│   ├── requirements.txt        # Core dependencies
│   ├── requirements-ml.txt     # ML/AI dependencies
│   ├── requirements-dev.txt    # Development dependencies
│   ├── pytest.ini             # Test configuration
│   └── Dockerfile             # Backend container
│
├── supabase/                   # Database migrations
│   └── migrations/            # SQL migration files
│       ├── 001_initial_schema.sql
│       ├── 002_fix_vector_search.sql
│       └── ...
│
├── kafka/                      # Message queue config
│   └── topics.json            # Kafka topic definitions
│
├── spark/                      # Analytics (optional)
│   └── analytics.py           # Spark batch processing
│
├── docker-compose.yml         # Multi-container orchestration
├── docker-compose.dev.yml     # Development overrides
├── setup.sh                   # Automated setup script
├── env.example               # Environment template
├── LICENSE                   # MIT License
└── README.md                # This file
```

---

## 💡 Usage

### Uploading Documents

1. **Navigate to Dashboard**: Log in and access the main interface
2. **Select Upload**: Click the "Upload Document" button or drag files to the upload zone
3. **Choose Files**: Select one or more files (supported formats: PDF, YAML, JSON, MD)
4. **Monitor Processing**: Watch real-time status as documents are chunked and embedded
5. **Confirmation**: Receive notification when documents are ready for querying

### Asking Questions

#### Text Input
1. Select a document from the sidebar
2. Type your question in the chat input field
3. Press Enter or click Send
4. View the AI-generated answer with source citations

#### Voice Input
1. Click the microphone icon in the chat input
2. Speak your question clearly
3. Review the transcribed text (editable)
4. Submit to receive an answer

#### Audio File Upload
1. Click the audio upload icon
2. Select an audio file (supported: webm, wav, mp3, mp4, m4a, ogg)
3. Wait for transcription
4. Review and submit the query

### Listening to Answers

1. Click the speaker icon on any answer
2. Choose a voice (alloy, echo, fable, onyx, nova, shimmer)
3. Adjust playback speed if desired (0.25x - 4.0x)
4. Control playback with play/pause/stop buttons
5. Audio is cached for repeated playback

### Providing Feedback

- **Thumbs Up**: Click 👍 to indicate a helpful answer
- **Thumbs Down**: Click 👎 to report an unhelpful answer
- Feedback helps improve the system over time

---

## 🔧 Development

### Running Tests

**Frontend Tests**:
```bash
cd frontend
npm run test              # Run once
npm run test:watch        # Watch mode
npm run test:coverage     # With coverage report
```

**Backend Tests**:
```bash
cd backend
pytest                    # All tests
pytest -v                # Verbose output
pytest --cov=.           # With coverage
pytest tests/test_api.py  # Specific test file
```

**Integration Tests**:
```bash
npm run test:integration
```

### Code Quality

**Linting**:
```bash
# Frontend
cd frontend
npm run lint
npm run lint:fix

# Backend
cd backend
flake8 .
black .
mypy .
```

**Formatting**:
```bash
# Frontend
cd frontend
npm run format
npm run format:check

# Backend
cd backend
black .
isort .
```

### Development Workflow

1. **Create a feature branch**:
   ```bash
   git checkout -b feature/amazing-feature
   ```

2. **Make your changes** with tests

3. **Run quality checks**:
   ```bash
   npm run lint && npm run test
   pytest && flake8 .
   ```

4. **Commit with conventional commits**:
   ```bash
   git commit -m "feat: add amazing feature"
   ```

5. **Push and create PR**:
   ```bash
   git push origin feature/amazing-feature
   ```

### Debugging

**Frontend**:
- Use React DevTools browser extension
- Check browser console for errors
- Enable verbose logging: `localStorage.setItem('debug', 'true')`

**Backend**:
- FastAPI auto-generates docs at `/docs`
- Check logs: `docker-compose logs -f backend`
- Use Python debugger: Add `import pdb; pdb.set_trace()`

**Database**:
- Access Supabase dashboard for table inspection
- Use SQL Editor for direct queries
- Check pgvector indexes: `SELECT * FROM pg_indexes WHERE tablename = 'api_chunks';`

---

## 🚀 Deployment

### Vercel + Render (Recommended)

#### Frontend (Vercel)

1. **Connect Repository**:
   - Go to [vercel.com](https://vercel.com)
   - Import your Git repository
   - Select the `frontend` directory as root

2. **Configure Build Settings**:
   - Build Command: `npm run build`
   - Output Directory: `.next`
   - Install Command: `npm install`

3. **Set Environment Variables**:
   ```
   NEXT_PUBLIC_SUPABASE_URL=your_supabase_url
   NEXT_PUBLIC_SUPABASE_ANON_KEY=your_anon_key
   NEXT_PUBLIC_API_URL=https://your-backend.onrender.com
   ```

4. **Deploy**: Click "Deploy" and wait for completion

#### Backend (Render)

1. **Create Web Service**:
   - Go to [render.com](https://render.com)
   - New → Web Service
   - Connect your repository

2. **Configure Service**:
   - Name: `devdocs-ai-backend`
   - Root Directory: `backend`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn api:app --host 0.0.0.0 --port $PORT`

3. **Set Environment Variables**:
   ```
   SUPABASE_URL=your_supabase_url
   SUPABASE_SERVICE_ROLE_KEY=your_service_key
   OPENAI_API_KEY=your_openai_key
   ALLOWED_ORIGINS=https://your-frontend.vercel.app
   ```

4. **Add Worker Service** (for embedding worker):
   - New → Background Worker
   - Root Directory: `backend`
   - Start Command: `python embedding_worker.py`

5. **Deploy**: Render will auto-deploy on push

### Docker Production Deployment

**Build Images**:
```bash
docker-compose -f docker-compose.yml build
```

**Deploy to Server**:
```bash
# Transfer files
scp -r . user@your-server:/app/devdocs-ai

# SSH to server
ssh user@your-server

# Start services
cd /app/devdocs-ai
docker-compose up -d
```

**Using Docker Swarm**:
```bash
docker stack deploy -c docker-compose.yml devdocs-ai
```

### Environment-Specific Configuration

Create environment-specific compose files:

**docker-compose.prod.yml**:
```yaml
version: '3.8'
services:
  frontend:
    environment:
      - NODE_ENV=production
    deploy:
      replicas: 2
      
  backend:
    deploy:
      replicas: 3
```

Deploy:
```bash
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

### Health Checks & Monitoring

The backend includes health endpoints:

- **Health Check**: `GET /health`
- **Readiness**: `GET /ready`
- **Metrics**: `GET /metrics` (if enabled)

Configure monitoring with tools like:
- **Prometheus** - Metrics collection
- **Grafana** - Dashboards and visualization
- **Sentry** - Error tracking

---

## 🧠 Human-Computer Interaction Analysis

DevDocs-AI's design embodies fundamental HCI principles that enhance usability, accessibility, and user experience. This section analyzes how specific implementation decisions align with established HCI frameworks.

### 4.1 Natural Language Interaction and Reduced Cognitive Load

Traditional documentation interfaces impose significant cognitive overhead through hierarchical navigation, keyword-based search, and manual information synthesis. Users must maintain mental models of documentation structure, formulate effective search queries, and integrate information from multiple sources.

DevDocs-AI reduces cognitive load by accepting questions in natural language, eliminating the need to learn specialized query syntax or understand documentation structure. Users can ask "How do I authenticate API requests?" rather than navigating to authentication sections, searching for "authentication," and synthesizing information across multiple pages.

This aligns with **Norman's principle of minimizing user memory load** by externalizing knowledge requirements into the system. The conversational interface operates at the user's task level—asking questions about their immediate problems—rather than requiring translation into system-level operations (navigation, search, filtering).

### 4.2 Immediate Feedback and Visibility of System Status

DevDocs-AI provides continuous feedback throughout interaction sequences, maintaining visibility of system status. Loading indicators appear during document processing, semantic search, and answer generation. Progress bars show upload status for documents and audio files. Visual indicators communicate recording state during voice input.

This implementation follows **Nielsen's usability heuristic of keeping users informed about system state** through appropriate feedback within reasonable time. The principle proves particularly important for operations with variable latency, such as LLM generation, where users might otherwise suspect system failure.

The chat interface maintains conversation history, providing persistent visibility into past interactions. Users can scroll through previous questions and answers, reducing memory load and enabling reference to earlier responses. This embodies the **principle of recognition rather than recall**, allowing users to reference information rather than remember it.

### 4.3 Error Prevention and Recovery

The system implements multiple error prevention mechanisms:

- **Voice transcription displays in the input field for user review before submission**, preventing errors from speech recognition inaccuracies
- **File upload validates document types and sizes before processing**, providing immediate feedback about unsupported formats
- **The intelligent fallback mechanism ensures continued functionality when GPT-3.5-turbo is unavailable**, preventing complete system failure
- **Source citations accompany generated answers**, enabling users to verify information accuracy

These mechanisms align with **Nielsen's error prevention heuristic**: the best error messages are those that prevent errors from occurring in the first place. By allowing transcription review, validating uploads, and providing fallback capabilities, the system reduces error occurrence and severity.

When errors do occur, the system provides clear, actionable feedback through toast notifications that explain problems in user-centered language and suggest corrective actions. This follows the **principle of providing constructive error messages** that help users recover gracefully.

### 4.4 User Control and Freedom

DevDocs-AI emphasizes user agency through multiple design decisions:

- **Users select which documents to query**, maintaining control over information sources
- **Audio playback includes stop functionality**, allowing users to interrupt lengthy responses
- **Conversation history persists across sessions but can be cleared**
- **Voice input is optional**, with text input always available as an alternative
- **Users can provide feedback on answer quality** through explicit thumbs up/down mechanisms

This implementation follows **Norman's principle of giving users control and freedom** to explore without fear of irreversible consequences. Users can experiment with different questions, document selections, and interaction modalities without penalty.

The feedback mechanism exemplifies the **principle of closing the feedback loop**: users provide input about system performance, enabling continuous improvement. While the current implementation logs feedback for analysis, future iterations could use this data for reinforcement learning or system refinement.

### 4.5 Accessibility and Universal Design

The multimodal interaction capabilities directly support accessibility requirements:

- **Voice input accommodates users with motor impairments** or visual impairments that make typing difficult
- **Text-to-speech output enables hands-free operation** and supports users with visual impairments
- **The text-based chat interface remains available** for users preferring or requiring textual interaction
- **High contrast visual design and clear typography** enhance readability

This approach embodies the **principles of universal design**: creating systems usable by people with diverse abilities without requiring specialized adaptations. Rather than treating accessibility as an afterthought, DevDocs-AI integrates multimodal capabilities as core functionality benefiting all users.

The implementation demonstrates that **accessibility features often enhance usability for everyone**. Voice input proves convenient for mobile users even without disabilities, while text-to-speech enables information consumption while performing other tasks.

### 4.6 Consistency and Standards

DevDocs-AI maintains consistency with established interface patterns:

- **The chat interface follows familiar messaging application conventions** with user messages on the right and assistant responses on the left
- **Icons use standard metaphors** (microphone for voice input, speaker for audio output, thumbs up/down for feedback)
- **The document upload interface mirrors common file upload patterns** with drag-and-drop support
- **Interaction patterns** (hover states, button feedback, loading indicators) align with user expectations from web applications

This consistency reduces learning requirements by leveraging users' existing mental models from other applications. Users familiar with messaging applications immediately understand the chat interface without explicit instruction.

---

## 🤝 Contributing

We welcome contributions from the community! Whether you're fixing bugs, adding features, improving documentation, or suggesting enhancements, your help is appreciated.

### How to Contribute

1. **Fork the Repository**
   ```bash
   git clone https://github.com/yourusername/devdocs-ai.git
   cd devdocs-ai
   ```

2. **Create a Feature Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make Your Changes**
   - Write clean, documented code
   - Follow existing code style conventions
   - Add tests for new functionality
   - Update documentation as needed

4. **Run Tests and Linting**
   ```bash
   # Frontend
   cd frontend
   npm run lint
   npm run test
   
   # Backend
   cd backend
   pytest
   flake8 .
   black . --check
   ```

5. **Commit Your Changes**
   ```bash
   git commit -m "feat: add amazing feature"
   ```
   
   Use [Conventional Commits](https://www.conventionalcommits.org/) format:
   - `feat:` - New feature
   - `fix:` - Bug fix
   - `docs:` - Documentation changes
   - `style:` - Code style changes (formatting)
   - `refactor:` - Code refactoring
   - `test:` - Adding or updating tests
   - `chore:` - Maintenance tasks

6. **Push and Create Pull Request**
   ```bash
   git push origin feature/your-feature-name
   ```
   Then open a PR on GitHub with a clear description of your changes.

### Development Guidelines

- **Code Style**: Follow ESLint (frontend) and PEP 8 (backend)
- **Testing**: Maintain or improve test coverage
- **Documentation**: Update docs for user-facing changes
- **Commits**: Use descriptive commit messages
- **PRs**: Keep pull requests focused and atomic

### Code of Conduct

Please be respectful and constructive in all interactions. We are committed to providing a welcoming and inclusive experience for everyone.

### Getting Help

- 📖 [Documentation](./docs/)
- 💬 [GitHub Discussions](https://github.com/yourusername/devdocs-ai/discussions)
- 🐛 [GitHub Issues](https://github.com/yourusername/devdocs-ai/issues)

---

## 🧪 Testing

### Test Coverage

The project maintains comprehensive test coverage across multiple layers:

#### Frontend Tests

**Unit Tests** (`frontend/components/__tests__/`):
- Component rendering and behavior
- User interaction handling
- State management logic
- Utility functions

**Integration Tests**:
- API communication
- Auth flow
- File upload process
- Chat interface interactions

Run tests:
```bash
cd frontend
npm run test                # Run once
npm run test:watch          # Watch mode
npm run test:coverage       # Generate coverage report
```

#### Backend Tests

**Unit Tests** (`backend/tests/`):
- API endpoint functionality
- RAG service operations
- Document processing logic
- Database queries

**Integration Tests**:
- End-to-end upload workflow
- Question answering pipeline
- Authentication and authorization
- Kafka message handling

Run tests:
```bash
cd backend
pytest                      # All tests
pytest -v                  # Verbose output
pytest --cov=. --cov-report=html  # Coverage report
pytest -k "test_rag"       # Run specific test pattern
```

### Performance Testing

Test system performance under load:

```bash
# Install locust
pip install locust

# Run load test
locust -f tests/load_test.py --host=http://localhost:8000
```

Access the UI at http://localhost:8089 to configure and run tests.

---

## 🐛 Troubleshooting

### Common Issues

#### 1. **Frontend Build Failures**

**Error**: `Module not found` or TypeScript errors

**Solution**:
```bash
cd frontend
rm -rf node_modules .next
npm install
npm run build
```

#### 2. **Backend API Connection Issues**

**Error**: CORS errors or API not reachable

**Solution**:
- Verify `NEXT_PUBLIC_API_URL` in frontend `.env.local`
- Check `ALLOWED_ORIGINS` in backend `.env`
- Ensure backend is running: `curl http://localhost:8000/health`

#### 3. **Database Connection Failures**

**Error**: `PGRST116` or connection timeout

**Solution**:
- Verify Supabase credentials in `.env`
- Check project is not paused on Supabase dashboard
- Ensure pgvector extension is enabled
- Run migrations: Check `supabase/migrations/`

#### 4. **Document Processing Stuck**

**Error**: Documents stuck in "processing" status

**Solution**:
```bash
# Check worker is running
docker-compose logs embedding_worker

# Restart worker
docker-compose restart embedding_worker

# Check Kafka topics
docker-compose exec kafka kafka-topics --list --bootstrap-server localhost:9092
```

#### 5. **OpenAI API Errors**

**Error**: Rate limit or authentication errors

**Solution**:
- Verify `OPENAI_API_KEY` is correct and active
- Check OpenAI account has sufficient credits
- Review rate limits on your OpenAI plan
- Implement request throttling if hitting limits

#### 6. **Voice Features Not Working**

**Error**: Transcription or TTS fails

**Solution**:
- Ensure OpenAI API key has access to Whisper and TTS
- Check audio file format (supported: webm, wav, mp3, mp4, m4a, ogg)
- Verify file size is under 25MB (configurable with `MAX_AUDIO_UPLOAD_MB`)
- Check browser microphone permissions

### Debugging Tools

**Check Service Status**:
```bash
docker-compose ps
```

**View Logs**:
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
```

**Database Inspection**:
```bash
# Access Supabase SQL Editor
# Or use psql:
psql -h your-project.supabase.co -U postgres -d postgres
```

**API Testing**:
```bash
# Health check
curl http://localhost:8000/health

# Test document upload (with auth token)
curl -X POST http://localhost:8000/api/documents \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@test.pdf"
```

### Getting Help

If you encounter issues not covered here:

1. **Search existing issues**: [GitHub Issues](https://github.com/yourusername/devdocs-ai/issues)
2. **Ask in discussions**: [GitHub Discussions](https://github.com/yourusername/devdocs-ai/discussions)
3. **Create a new issue**: Include error messages, logs, and steps to reproduce

---

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](./LICENSE) file for details.

### MIT License Summary

- ✅ Commercial use
- ✅ Modification
- ✅ Distribution
- ✅ Private use
- ❌ Liability
- ❌ Warranty

---

## 🙏 Acknowledgments

DevDocs-AI is built on the shoulders of giants. We're grateful to the following projects and organizations:

### Core Technologies
- **[OpenAI](https://openai.com)** - For GPT models, embeddings, Whisper STT, and TTS capabilities
- **[Supabase](https://supabase.com)** - For the excellent PostgreSQL platform with auth and storage
- **[LangChain](https://langchain.com)** - For the powerful RAG framework and LLM orchestration
- **[Vercel](https://vercel.com)** - For seamless Next.js deployment and hosting
- **[Next.js Team](https://nextjs.org)** - For the amazing React framework

### UI & Design
- **[Tailwind Labs](https://tailwindcss.com)** - For the utility-first CSS framework
- **[Radix UI](https://www.radix-ui.com)** - For accessible headless components
- **[Framer](https://www.framer.com/motion/)** - For beautiful animation capabilities
- **[Lucide](https://lucide.dev)** - For the clean icon library

### Infrastructure
- **[Apache Software Foundation](https://www.apache.org)** - For Kafka and Spark
- **[FastAPI Team](https://fastapi.tiangolo.com)** - For the high-performance Python framework
- **[PostgreSQL](https://www.postgresql.org)** - For the robust database
- **[pgvector Team](https://github.com/pgvector/pgvector)** - For vector similarity search

### Community
- All contributors who have helped improve this project
- The open-source community for inspiration and support
- Researchers in HCI and AI/ML who inform best practices

---

## 📞 Support

### Documentation
- **User Guide**: Coming soon
- **API Reference**: http://localhost:8000/docs (when running locally)
- **Architecture Guide**: See [TECH_STACK.md](./TECH_STACK.md)

### Community
- **GitHub Discussions**: [Ask questions and share ideas](https://github.com/yourusername/devdocs-ai/discussions)
- **GitHub Issues**: [Report bugs and request features](https://github.com/yourusername/devdocs-ai/issues)

### Contact
- **Email**: support@devdocs-ai.com (if applicable)
- **Twitter**: [@devdocs_ai](https://twitter.com/devdocs_ai) (if applicable)

---

<div align="center">

**Built with ❤️ for developers who love great documentation**

[![GitHub stars](https://img.shields.io/github/stars/yourusername/devdocs-ai?style=social)](https://github.com/yourusername/devdocs-ai)
[![GitHub forks](https://img.shields.io/github/forks/yourusername/devdocs-ai?style=social)](https://github.com/yourusername/devdocs-ai)
[![GitHub issues](https://img.shields.io/github/issues/yourusername/devdocs-ai)](https://github.com/yourusername/devdocs-ai/issues)
[![GitHub license](https://img.shields.io/github/license/yourusername/devdocs-ai)](https://github.com/yourusername/devdocs-ai/blob/main/LICENSE)

</div>
