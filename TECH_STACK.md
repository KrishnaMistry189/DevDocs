# DevDocs AI - Complete Tech Stack

## 📋 Overview

DevDocs AI is a full-stack RAG (Retrieval-Augmented Generation) application built with modern technologies for document processing, vector search, and AI-powered question answering.

---

## 🎨 Frontend Stack

### Core Framework
- **Next.js 14.0.3** - React framework with App Router
  - Server-side rendering (SSR)
  - Static site generation (SSG)
  - API routes
  - Image optimization

### Language & Type Safety
- **TypeScript 5.x** - Type-safe JavaScript
- **React 18** - UI library
- **React DOM 18** - DOM rendering

### Styling & UI
- **Tailwind CSS 3.3.6** - Utility-first CSS framework
- **PostCSS 8.4.32** - CSS processing
- **Autoprefixer 10.4.16** - CSS vendor prefixing
- **Framer Motion 10.16.5** - Animation library
- **Lucide React 0.294.0** - Icon library

### UI Components & Libraries
- **Radix UI** - Headless UI components
  - `@radix-ui/react-dialog` - Dialog components
  - `@radix-ui/react-dropdown-menu` - Dropdown menus
  - `@radix-ui/react-select` - Select components
  - `@radix-ui/react-tooltip` - Tooltips
- **React Dropzone 14.2.3** - File upload with drag & drop
- **React Hot Toast 2.4.1** - Toast notifications
- **React Markdown 9.0.1** - Markdown rendering
- **React Syntax Highlighter 15.6.6** - Code syntax highlighting
- **PrismJS 1.29.0** - Code highlighting engine

### State Management & Data Fetching
- **Zustand 5.0.9** - Lightweight state management
- **TanStack React Query 5.90.11** - Server state management & caching
- **Fuse.js 7.0.0** - Fuzzy search library

### Authentication
- **Supabase Auth Helpers Next.js 0.15.0** - Next.js auth integration
- **Supabase Auth UI React 0.4.6** - Pre-built auth components
- **Supabase JS 2.38.4** - Supabase client library

### Utilities
- **clsx 2.1.1** - Conditional class names
- **tailwind-merge 3.4.0** - Merge Tailwind classes

### Development Tools
- **ESLint 8.x** - Code linting
- **Prettier 2.8.8** - Code formatting
- **Jest 29.5.0** - Testing framework
- **@testing-library/react** - React testing utilities
- **@testing-library/jest-dom** - DOM matchers
- **@next/bundle-analyzer** - Bundle size analysis

---

## ⚙️ Backend Stack

### Core Framework
- **FastAPI 0.104.0+** - High-performance Python web framework
  - Async/await support
  - Automatic API documentation (OpenAPI/Swagger)
  - Type validation with Pydantic

### Server & Runtime
- **Uvicorn 0.24.0+** - ASGI server
  - Standard workers for production
  - Hot reload for development

### AI & ML Libraries
- **LangChain 0.1.0+** - LLM orchestration framework
  - Document loaders
  - Text splitters
  - Vector stores
  - Retrieval chains
- **LangChain Community 0.0.10+** - Community integrations
- **LangChain OpenAI 0.0.2+** - OpenAI integration
- **OpenAI 1.6.0+** - OpenAI API client
  - GPT models for chat
  - Embeddings API (text-embedding-ada-002)
  - Speech-to-Text (Whisper/gpt-4o-transcribe)
  - Text-to-Speech (TTS-1/TTS-1-HD)

### Natural Language Processing
- **NLTK 3.8.0+** - Natural Language Toolkit
  - Tokenization
  - Stop words
  - Lemmatization
  - Text summarization

### Database & Storage
- **Supabase 2.0.2** - Backend-as-a-Service
  - PostgreSQL database
  - pgvector extension for vector search
  - Storage buckets for file storage
  - Row-level security (RLS)
- **psycopg2-binary 2.9.0+** - PostgreSQL adapter

### Message Queue & Event Streaming
- **Kafka Python 2.0.0+** - Apache Kafka client
  - Async document processing
  - Event-driven architecture
- **Redis** (Alternative) - In-memory data store
  - Queue management
  - Caching layer

### Document Processing
- **PyPDF 3.17.0+** - PDF parsing
- **PyYAML 6.0.0+** - YAML parsing
- **NumPy 1.21.0+** - Numerical computing
  - Vector operations
  - Embedding calculations

### HTTP & Networking
- **httpx 0.24.0** - Async HTTP client
- **python-multipart 0.0.6+** - Multipart form data handling
- **WebSockets 10.4** - Real-time communication

### Security & Authentication
- **python-jose 3.3.0+** - JWT handling
- **passlib 1.7.0+** - Password hashing
  - bcrypt support

### Data Validation
- **Pydantic 2.5.0+** - Data validation
  - Type checking
  - Schema validation
  - Settings management

### Utilities
- **python-dotenv 1.0.0+** - Environment variable management

---

## 🗄️ Database & Storage

### Primary Database
- **PostgreSQL** (via Supabase)
  - Relational database
  - JSONB support for flexible schemas
  - Full-text search capabilities

### Vector Database
- **pgvector** (PostgreSQL extension)
  - Vector similarity search
  - 384-dimensional embeddings (OpenAI ada-002)
  - Cosine similarity for semantic search

### File Storage
- **Supabase Storage**
  - Object storage for documents
  - Public/private bucket support
  - CDN integration

### Database Schema
- `api_documents` - Document metadata
- `api_chunks` - Document chunks with embeddings
- `qa_feedback` - User feedback on answers
- `query_logs` - Analytics and query tracking

---

## 🚀 Infrastructure & DevOps

### Containerization
- **Docker** - Containerization
  - Multi-stage builds
  - Development and production configurations
- **Docker Compose** - Multi-container orchestration
  - Service orchestration
  - Volume management
  - Network configuration

### Message Queue Infrastructure
- **Apache Kafka 7.4.0** (Confluent)
  - Event streaming platform
  - Topic: `api-doc-upload`
  - Consumer groups for workers
- **Zookeeper 7.4.0** - Kafka coordination
- **Redis** (Alternative) - Lightweight queue option

### Analytics (Optional)
- **Apache Spark 3.5** - Distributed analytics
  - Batch processing
  - Query pattern analysis
  - Performance insights
  - Feedback analysis

### Deployment Platforms
- **Vercel** - Frontend hosting
  - Next.js optimization
  - Edge functions
  - Global CDN
  - Automatic deployments
- **Render** - Backend hosting
  - Web services
  - Background workers
  - PostgreSQL databases
- **Railway** - Alternative backend hosting

### CI/CD
- **GitHub Actions** (implied)
- **Vercel CLI** - Deployment automation
- **Render CLI** - Service management

---

## 🔧 Development Tools

### Code Quality
- **ESLint** - JavaScript/TypeScript linting
- **Prettier** - Code formatting
- **TypeScript Compiler** - Type checking
- **Jest** - Unit testing
- **Testing Library** - Component testing

### Build Tools
- **Next.js Build System** - Frontend bundling
- **Webpack** (via Next.js) - Module bundling
- **SWC** - Fast TypeScript/JavaScript compiler

### Package Management
- **npm** - Node.js package manager
- **pip** - Python package manager

### Version Control
- **Git** - Source control
- **GitHub** - Repository hosting

---

## 🔐 Security & Authentication

### Authentication
- **Supabase Auth** - Authentication service
  - Email/password authentication
  - OAuth providers (configurable)
  - JWT tokens
  - Session management

### Security Features
- **Row-Level Security (RLS)** - Database-level access control
- **CORS Middleware** - Cross-origin resource sharing
- **Environment Variables** - Secure credential management
- **JWT Validation** - Token verification
- **Password Hashing** - bcrypt encryption

---

## 📊 Monitoring & Analytics

### Logging
- **Console Logging** - Application logs
- **Error Tracking** - Error monitoring
- **Query Logs** - Database query tracking

### Analytics
- **Query Pattern Analysis** - User behavior insights
- **Feedback Collection** - Answer quality tracking
- **Performance Metrics** - Response time tracking
- **Spark Analytics** - Batch processing insights

---

## 🌐 API & Integration

### API Architecture
- **RESTful API** - FastAPI endpoints
- **OpenAPI/Swagger** - API documentation
- **Streaming Responses** - Real-time answer generation
- **WebSocket Support** - Real-time updates

### Voice & Audio Features
- **Speech-to-Text (STT)** - OpenAI Whisper API
  - Endpoint: `POST /api/transcribe`
  - Voice input for questions
  - Supports multiple audio formats (webm, wav, mp3, mp4, m4a, ogg)
  - Fallback from gpt-4o-transcribe to whisper-1
- **Text-to-Speech (TTS)** - OpenAI TTS API
  - Endpoint: `POST /api/tts`
  - Read aloud feature for questions and answers
  - 6 voice options (alloy, echo, fable, onyx, nova, shimmer)
  - Adjustable speed (0.25x to 4.0x)
  - Audio formats: MP3, WAV
  - Client-side caching for performance
  - Single audio playback (prevents overlap)

### External Services
- **OpenAI API** - LLM, embeddings, and voice
- **Supabase API** - Database and storage
- **Kafka API** - Event streaming

---

## 📦 Project Structure

```
devdocs-ai/
├── frontend/              # Next.js application
│   ├── app/              # App Router pages
│   ├── components/       # React components
│   ├── utils/           # Utility functions
│   └── package.json     # Frontend dependencies
│
├── backend/             # FastAPI application
│   ├── api.py           # Main API routes
│   ├── rag_service.py   # RAG operations
│   ├── embedding_worker.py  # Document processor
│   ├── utils/           # Document loaders/splitters
│   └── requirements.txt # Python dependencies
│
├── supabase/            # Database migrations
│   └── migrations/      # SQL migration files
│
├── kafka/               # Kafka configuration
│   └── topics.json      # Topic definitions
│
├── spark/               # Analytics pipeline
│   └── analytics.py     # Spark jobs
│
└── docker-compose.yml   # Container orchestration
```

---

## 🔄 Data Flow Architecture

### Document Upload Flow
```
User → Frontend → FastAPI → Supabase Storage → Kafka Event → 
Embedding Worker → Chunking → OpenAI Embeddings → Vector Store
```

### Question Answering Flow
```
User Query → Frontend → FastAPI → Vector Search → 
Context Retrieval → OpenAI GPT → Answer Generation → User
```

### Analytics Flow
```
User Interactions → Kafka Events → Spark Processing → 
Insights & Recommendations
```

---

## 📈 Performance Optimizations

### Frontend
- **Next.js Image Optimization** - Automatic image optimization
- **Code Splitting** - Lazy loading components
- **Static Generation** - Pre-rendered pages
- **React Query Caching** - API response caching

### Backend
- **Async Processing** - Non-blocking operations
- **Vector Indexing** - Fast similarity search
- **Connection Pooling** - Database connection management
- **Caching** - Redis for frequently accessed data

### Database
- **Vector Indexes** - Fast embedding search
- **Query Optimization** - Indexed columns
- **Connection Pooling** - Efficient database connections

---

## 🎯 Key Features Enabled by Tech Stack

1. **Real-time Document Processing** - Kafka + Workers
2. **Semantic Search** - pgvector + OpenAI Embeddings
3. **AI-Powered Q&A** - LangChain + OpenAI GPT
4. **Multi-user Support** - Supabase Auth + RLS
5. **Scalable Architecture** - Docker + Microservices
6. **Modern UI/UX** - Next.js + Tailwind + Framer Motion
7. **Type Safety** - TypeScript + Pydantic
8. **Analytics** - Spark + Query Logs
9. **Voice Input/Output** - OpenAI Whisper + TTS
   - Voice questions via microphone or audio file upload
   - Read aloud answers with multiple voice options
   - Single-playback audio controller prevents overlap

---

## 📝 Environment Variables

### Frontend
- `NEXT_PUBLIC_SUPABASE_URL`
- `NEXT_PUBLIC_SUPABASE_ANON_KEY`
- `NEXT_PUBLIC_BACKEND_URL`

### Backend
- `SUPABASE_URL`
- `SUPABASE_SERVICE_ROLE_KEY`
- `OPENAI_API_KEY`
- `OPENAI_TTS_MODEL` (default: tts-1)
- `MAX_TTS_CHARS` (default: 5000)
- `MAX_AUDIO_UPLOAD_MB` (default: 25)
- `KAFKA_BOOTSTRAP_SERVERS`
- `ALLOWED_ORIGINS`

---

## 🔄 Version Information

- **Node.js**: 18+
- **Python**: 3.9+
- **PostgreSQL**: 14+ (via Supabase)
- **Next.js**: 14.0.3
- **FastAPI**: 0.104.0+
- **React**: 18
- **TypeScript**: 5.x

---

## 📚 Additional Resources

- [Next.js Documentation](https://nextjs.org/docs)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [LangChain Documentation](https://python.langchain.com/)
- [Supabase Documentation](https://supabase.com/docs)
- [OpenAI API Documentation](https://platform.openai.com/docs)
- [Apache Kafka Documentation](https://kafka.apache.org/documentation/)

---

*Last Updated: Based on current project configuration*





