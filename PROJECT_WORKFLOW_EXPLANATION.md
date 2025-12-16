# DevDocs-AI: Complete Technical Workflow & Architecture

## Project Overview

**DevDocs-AI** is a full-stack AI-powered documentation assistant that allows developers to upload technical documentation (PDF, Markdown, OpenAPI specs) and ask questions about them using natural language. The system uses Retrieval-Augmented Generation (RAG) to provide accurate, context-aware answers with source citations.

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                          │
│              (Next.js 14 + React + TypeScript)                  │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────────┐
│                    BACKEND API LAYER                            │
│                  (FastAPI + Python 3.9+)                        │
├─────────────────────────────────────────────────────────────────┤
│  • Document Upload & Processing                                 │
│  • RAG Query Engine                                             │
│  • Voice-to-Text (OpenAI Whisper)                               │
│  • Text-to-Speech (OpenAI TTS)                                  │
└─────────┬─────────────────────┬─────────────────────┬───────────┘
          │                     │                     │
          ↓                     ↓                     ↓
┌─────────────────┐  ┌──────────────────┐  ┌─────────────────────┐
│   Supabase DB   │  │  Supabase Storage│  │   OpenAI APIs       │
│   (PostgreSQL   │  │   (File Storage) │  │  • Embeddings       │
│   + pgvector)   │  │                  │  │  • GPT-3.5-turbo    │
│                 │  │                  │  │  • Whisper STT      │
│  • Documents    │  │  • Uploaded Docs │  │  • TTS-1            │
│  • Chunks       │  │                  │  │                     │
│  • Embeddings   │  │                  │  │                     │
│  • Feedback     │  │                  │  │                     │
│  • Query Logs   │  │                  │  │                     │
└─────────────────┘  └──────────────────┘  └─────────────────────┘
```

---

## Technology Stack

### Frontend
- **Next.js 14** - React framework with App Router
- **TypeScript** - Type-safe JavaScript
- **Tailwind CSS** - Utility-first CSS framework
- **Supabase Auth** - Authentication
- **React Hooks** - State management (useTTSPlayer for audio)
- **Framer Motion** - Animations
- **React Hot Toast** - Notifications

### Backend
- **FastAPI** - Modern Python web framework
- **LangChain** - LLM orchestration framework
- **OpenAI API** - Embeddings (text-embedding-ada-002), LLM (GPT-3.5-turbo), STT (Whisper), TTS
- **Supabase Python Client** - Database and storage operations
- **PyPDF** - PDF parsing
- **PyYAML** - YAML/JSON parsing
- **NLTK** - Natural language processing for intelligent summarization

### Database & Storage
- **PostgreSQL** (via Supabase) - Primary database
- **pgvector** - Vector similarity search extension
- **Supabase Storage** - Object storage for uploaded files

### Infrastructure
- **Docker** - Containerization
- **Vercel** - Frontend deployment
- **Render** - Backend deployment option

---

## Complete Workflow: From Document Upload to Question Answering

### Phase 1: User Authentication

```
1. User visits application
2. Frontend uses Supabase Auth for authentication
3. User signs in with email/password
4. Auth token stored in session
5. User ID used for document isolation (Row-Level Security)
```

### Phase 2: Document Upload & Processing

```
┌─────────────────────────────────────────────────────────────────┐
│ STEP 1: DOCUMENT UPLOAD                                         │
└─────────────────────────────────────────────────────────────────┘

User Action:
├─ User uploads document (PDF/Markdown/OpenAPI YAML/JSON)
└─ Frontend validates file type and size

Frontend (DocumentUpload.tsx):
├─ Creates FormData with file and user_id
├─ Sends POST request to /upload endpoint
└─ Displays upload progress

Backend (api.py - /upload endpoint):
├─ Validates file extension (.pdf, .md, .yaml, .json)
├─ Generates unique document ID (UUID)
├─ Uploads file to Supabase Storage
│   Path: documents/{user_id}/{doc_id}/{filename}
├─ Stores document metadata in api_documents table
│   {
│     id: UUID,
│     name: filename,
│     type: "pdf"|"markdown"|"openapi",
│     storage_path: storage path,
│     user_id: user UUID,
│     status: "processing",
│     created_at: timestamp
│   }
└─ Triggers immediate processing

┌─────────────────────────────────────────────────────────────────┐
│ STEP 2: DOCUMENT LOADING                                        │
└─────────────────────────────────────────────────────────────────┘

Process (process_document_immediately function):
├─ Downloads file from Supabase Storage
├─ Saves to temporary file
└─ Loads based on document type:

    For OpenAPI (loaders.py):
    ├─ Parses YAML/JSON structure
    ├─ Extracts API info (title, version, description)
    ├─ Extracts endpoints (path, method, parameters, responses)
    ├─ Extracts schemas (models, properties)
    └─ Creates LangChain Document objects with metadata
    
    For PDF (loaders.py):
    ├─ Uses PyPDFLoader
    ├─ Extracts text from each page
    └─ Creates Document objects with page metadata
    
    For Markdown (loaders.py):
    ├─ Uses TextLoader
    ├─ Reads file content
    └─ Creates Document object

┌─────────────────────────────────────────────────────────────────┐
│ STEP 3: TEXT CHUNKING                                           │
└─────────────────────────────────────────────────────────────────┘

Splitter (splitters.py):
├─ Uses RecursiveCharacterTextSplitter
├─ Configuration:
│   • chunk_size: 800 characters
│   • chunk_overlap: 100 characters
│   • separators: ["\n\n", "\n", " ", ""]
├─ Splits documents into smaller chunks
└─ Preserves metadata with chunk_index

Example:
Document → ["chunk 1 (800 chars)", "chunk 2 (800 chars)", ...]

┌─────────────────────────────────────────────────────────────────┐
│ STEP 4: EMBEDDING GENERATION                                    │
└─────────────────────────────────────────────────────────────────┘

RAG Service (rag_service.py):
├─ For each chunk:
│   ├─ Sends chunk text to OpenAI Embeddings API
│   │   Model: text-embedding-ada-002
│   │   Output: 1536-dimensional vector
│   └─ Receives embedding vector
│
└─ Vector represents semantic meaning of text

Example:
"How to authenticate API requests" → [0.123, -0.456, 0.789, ...]

┌─────────────────────────────────────────────────────────────────┐
│ STEP 5: STORAGE IN VECTOR DATABASE                              │
└─────────────────────────────────────────────────────────────────┘

Database (api_chunks table):
For each chunk:
├─ Stores in api_chunks table:
│   {
│     id: UUID,
│     doc_id: document UUID,
│     chunk_text: "actual text content",
│     metadata: {type, section, chunk_index, etc.},
│     embedding: VECTOR(1536),
│     chunk_index: integer
│   }
└─ pgvector creates index for fast similarity search

Status Update:
└─ Updates api_documents.status = "ready"
```

### Phase 3: Question Answering (RAG Pipeline)

```
┌─────────────────────────────────────────────────────────────────┐
│ STEP 1: USER ASKS QUESTION                                      │
└─────────────────────────────────────────────────────────────────┘

Input Methods:
1. Text Input: User types question directly
2. Voice Input: User records voice → OpenAI Whisper → text
3. Audio Upload: User uploads audio file → OpenAI Whisper → text

Frontend (ChatInterface.tsx):
├─ User enters/speaks question
├─ Selects document to query
├─ Sends POST to /ask endpoint
└─ Displays loading state

┌─────────────────────────────────────────────────────────────────┐
│ STEP 2: QUESTION EMBEDDING                                      │
└─────────────────────────────────────────────────────────────────┘

Backend (rag_service.py - get_answer):
├─ Receives question text
├─ Generates embedding for question
│   OpenAI API: text-embedding-ada-002
│   Question → 1536-dimensional vector
└─ Example: "How do I authenticate?" → [0.234, -0.567, ...]

┌─────────────────────────────────────────────────────────────────┐
│ STEP 3: SEMANTIC SEARCH (Vector Similarity)                     │
└─────────────────────────────────────────────────────────────────┘

Database Query (match_documents RPC function):
├─ Uses pgvector for cosine similarity search
├─ Parameters:
│   • query_embedding: question vector
│   • match_threshold: 0.1 (minimum similarity)
│   • match_count: 5 (top K results)
│   • filter: {doc_id: selected_document_id}
│
├─ PostgreSQL calculates similarity:
│   similarity = 1 - (query_vector <=> chunk_vector)
│
└─ Returns top 5 most similar chunks with scores

Example Results:
[
  {chunk_text: "Authentication uses OAuth 2.0...", similarity: 0.89},
  {chunk_text: "To authenticate, send Bearer token...", similarity: 0.85},
  {chunk_text: "API keys can be generated from...", similarity: 0.78},
  ...
]

┌─────────────────────────────────────────────────────────────────┐
│ STEP 4: CONTEXT PREPARATION                                     │
└─────────────────────────────────────────────────────────────────┘

RAG Service:
├─ Combines retrieved chunks into context
├─ Context = "\n\n".join([chunk1, chunk2, ..., chunk5])
└─ Prepares prompt for LLM

┌─────────────────────────────────────────────────────────────────┐
│ STEP 5: ANSWER GENERATION                                       │
└─────────────────────────────────────────────────────────────────┘

Two Approaches (with fallback):

Primary: OpenAI GPT-3.5-turbo
├─ Prompt Template:
│   """
│   Based on the following documentation context, 
│   please answer the user's question clearly and accurately.
│   
│   Documentation Context:
│   {retrieved_chunks}
│   
│   User Question: {question}
│   
│   Answer:
│   """
├─ Sends to OpenAI Chat Completion API
│   Model: gpt-3.5-turbo
│   Temperature: 0.2 (more focused)
│   Max tokens: 1000
└─ Receives generated answer

Fallback: Intelligent Summarizer (NLTK-based)
├─ Activates if OpenAI fails or not configured
├─ Extracts keywords from question
├─ Scores sentences by keyword overlap
├─ Identifies question type (what/how/list/comparison)
├─ Generates structured answer from chunks
└─ No external LLM needed

┌─────────────────────────────────────────────────────────────────┐
│ STEP 6: RESPONSE DELIVERY                                       │
└─────────────────────────────────────────────────────────────────┘

Backend Response:
{
  "answer": "Generated answer text...",
  "sources": [
    {
      "content": "Chunk preview...",
      "metadata": {type, section, ...},
      "similarity_score": 0.89
    }
  ],
  "document": {document metadata},
  "response_time_ms": 1234,
  "chunk_count": 5
}

Frontend Display:
├─ Shows answer in chat bubble
├─ Displays source citations below answer
├─ Shows response time
├─ Adds feedback buttons (👍 👎)
└─ Adds TTS button (🔊) for read-aloud

┌─────────────────────────────────────────────────────────────────┐
│ STEP 7: LOGGING & ANALYTICS                                     │
└─────────────────────────────────────────────────────────────────┘

Database Logging:
└─ Stores in query_logs table:
    {
      query: "question text",
      doc_id: document UUID,
      user_id: user UUID,
      response_time_ms: 1234,
      chunk_count: 5,
      timestamp: current timestamp
    }
```

### Phase 4: Advanced Features

```
┌─────────────────────────────────────────────────────────────────┐
│ VOICE-TO-TEXT (Speech Input)                                    │
└─────────────────────────────────────────────────────────────────┘

Recording Flow:
1. User clicks microphone button
2. Browser requests microphone permission
3. MediaRecorder API captures audio
4. Audio encoded as WebM/MP4/OGG (browser-dependent)
5. On stop, audio blob created

Upload Flow:
1. User uploads audio file directly
2. File validated (type, size < 25MB)

Transcription:
├─ File sent to POST /api/transcribe
├─ Backend uses OpenAI Whisper API
│   • Primary: gpt-4o-transcribe
│   • Fallback: whisper-1
├─ Returns transcribed text
└─ Frontend inserts text into input field

┌─────────────────────────────────────────────────────────────────┐
│ TEXT-TO-SPEECH (Read Aloud)                                     │
└─────────────────────────────────────────────────────────────────┘

Playback Flow:
1. User clicks 🔊 button on any message
2. Frontend checks cache (session-based)
3. If not cached:
   ├─ Sends POST to /api/tts with:
   │   {text, voice: "alloy", format: "mp3", speed: 1.0}
   ├─ Backend calls OpenAI TTS API
   ├─ Returns audio bytes (MP3)
   └─ Frontend creates object URL and caches
4. HTMLAudioElement plays audio
5. Single-playback controller prevents overlap
6. Shows stop button (⏹) while playing

Voice Options: alloy, echo, fable, onyx, nova, shimmer

┌─────────────────────────────────────────────────────────────────┐
│ USER FEEDBACK SYSTEM                                             │
└─────────────────────────────────────────────────────────────────┘

Feedback Flow:
1. User clicks 👍 or 👎 on assistant message
2. Frontend sends POST to /feedback
3. Backend stores in qa_feedback table:
   {
     query: "question",
     answer: "response",
     was_helpful: true/false,
     notes: optional text,
     doc_id: document UUID,
     user_id: user UUID
   }
4. Used for quality tracking and improvements
```

---

## Database Schema

### api_documents
```sql
CREATE TABLE api_documents (
    id UUID PRIMARY KEY,
    name TEXT NOT NULL,
    version TEXT,
    type TEXT CHECK (type IN ('openapi', 'markdown', 'pdf')),
    storage_path TEXT NOT NULL,
    user_id UUID REFERENCES auth.users(id),
    status TEXT DEFAULT 'processing',  -- 'processing'|'ready'|'failed'
    created_at TIMESTAMP DEFAULT now(),
    updated_at TIMESTAMP DEFAULT now()
);
```

### api_chunks
```sql
CREATE TABLE api_chunks (
    id UUID PRIMARY KEY,
    doc_id UUID REFERENCES api_documents(id) ON DELETE CASCADE,
    chunk_text TEXT NOT NULL,
    metadata JSONB DEFAULT '{}',
    embedding VECTOR(1536),  -- pgvector type
    chunk_index INTEGER,
    created_at TIMESTAMP DEFAULT now()
);

-- Vector similarity index
CREATE INDEX idx_api_chunks_embedding 
    ON api_chunks 
    USING ivfflat (embedding vector_cosine_ops);
```

### qa_feedback
```sql
CREATE TABLE qa_feedback (
    id UUID PRIMARY KEY,
    query TEXT NOT NULL,
    answer TEXT NOT NULL,
    was_helpful BOOLEAN,
    notes TEXT,
    user_id UUID REFERENCES auth.users(id),
    doc_id UUID REFERENCES api_documents(id),
    timestamp TIMESTAMP DEFAULT now()
);
```

### query_logs
```sql
CREATE TABLE query_logs (
    id UUID PRIMARY KEY,
    query TEXT NOT NULL,
    doc_id UUID REFERENCES api_documents(id),
    user_id UUID REFERENCES auth.users(id),
    response_time_ms INTEGER,
    chunk_count INTEGER,
    timestamp TIMESTAMP DEFAULT now()
);
```

---

## Key Technical Components

### 1. RAG Service (rag_service.py)

**Purpose:** Core engine for semantic search and answer generation

**Components:**
- **OpenAI Embeddings:** Converts text to vectors
- **Vector Search:** Finds similar chunks using cosine similarity
- **LLM Integration:** GPT-3.5-turbo for answer generation
- **Intelligent Summarizer:** NLTK-based fallback when LLM unavailable

**Key Functions:**
```python
get_embedding(text) → vector[1536]
get_answer(question, doc_id) → (answer, sources, chunk_count)
search_similar_chunks(query, doc_id) → chunks[]
```

### 2. Document Processing Pipeline

**Loaders (loaders.py):**
- OpenAPI: Parses YAML/JSON, extracts endpoints/schemas
- PDF: PyPDFLoader extracts text by page
- Markdown: TextLoader reads markdown files

**Splitters (splitters.py):**
- RecursiveCharacterTextSplitter
- Configurable chunk size and overlap
- Preserves semantic boundaries

### 3. Vector Similarity Search

**pgvector Extension:**
- Stores embeddings as VECTOR(1536) type
- Cosine similarity: `1 - (v1 <=> v2)`
- IVFFlat index for fast approximate search

**SQL Function (match_documents):**
```sql
SELECT id, doc_id, chunk_text, metadata, 
       1 - (embedding <=> query_embedding) as similarity
FROM api_chunks
WHERE doc_id = filter_doc_id
  AND 1 - (embedding <=> query_embedding) > match_threshold
ORDER BY similarity DESC
LIMIT match_count;
```

### 4. Authentication & Security

**Supabase Auth:**
- Email/password authentication
- JWT tokens for session management
- Row-Level Security (RLS) policies

**RLS Policies:**
```sql
-- Users only see their own documents
CREATE POLICY "users_own_documents" ON api_documents
    FOR SELECT USING (auth.uid() = user_id);

-- Users only see chunks from their documents
CREATE POLICY "users_own_chunks" ON api_chunks
    FOR SELECT USING (
        EXISTS (
            SELECT 1 FROM api_documents
            WHERE api_documents.id = api_chunks.doc_id
            AND api_documents.user_id = auth.uid()
        )
    );
```

---

## API Endpoints

### Document Management
- **POST /upload** - Upload document
- **GET /documents/{user_id}** - List user's documents
- **GET /status/{doc_id}** - Check processing status
- **POST /process/{doc_id}** - Manually trigger processing

### Question Answering
- **POST /ask** - Ask question (standard response)
- **POST /ask/stream** - Ask question (streaming response)
- **POST /feedback** - Submit feedback

### Voice Features
- **POST /api/transcribe** - Speech-to-text
- **POST /api/tts** - Text-to-speech

### Analytics
- **GET /analytics/{user_id}** - Get usage statistics

---

## Performance Optimizations

### Backend
1. **Async Processing:** FastAPI async endpoints
2. **Vector Indexing:** IVFFlat index for fast similarity search
3. **Connection Pooling:** Supabase client connection reuse
4. **Immediate Processing:** Documents processed synchronously for faster readiness

### Frontend
1. **React Query:** API response caching
2. **TTS Audio Caching:** Session-based object URL cache
3. **Lazy Loading:** Components loaded on demand
4. **Abort Controllers:** Cancel in-flight requests

### Database
1. **Indexed Columns:** user_id, doc_id, timestamp
2. **Vector Indexes:** pgvector IVFFlat for embeddings
3. **Cascade Deletes:** Automatic cleanup of related records

---

## Deployment Architecture

### Development
```
Frontend: localhost:3000 (Next.js dev server)
Backend: localhost:8000 (uvicorn with --reload)
Database: Supabase cloud
Storage: Supabase Storage
```

### Production
```
Frontend: Vercel
├─ Next.js optimized build
├─ Edge functions
├─ Global CDN
└─ Automatic HTTPS

Backend: Render / Railway
├─ Docker container
├─ Auto-scaling
├─ Health checks
└─ Environment variables

Database: Supabase
├─ Managed PostgreSQL
├─ pgvector extension
├─ Automatic backups
└─ Connection pooling

Storage: Supabase Storage
├─ Object storage
├─ CDN integration
└─ Access policies
```

---

## Error Handling & Resilience

### Backend
- Try-catch blocks around all external API calls
- Graceful fallback from GPT to Intelligent Summarizer
- Timeout protection (30s for OpenAI calls)
- Detailed logging with request IDs

### Frontend
- Toast notifications for user-facing errors
- Loading states during async operations
- Retry logic for network failures
- Graceful degradation when features unavailable

### Database
- Row-Level Security prevents unauthorized access
- Cascade deletes maintain referential integrity
- Transaction support for multi-step operations

---

## Summary of Data Flow

**Complete Journey:**
1. **User Authentication** → Supabase Auth validates, issues JWT
2. **Document Upload** → Stored in Supabase Storage
3. **Processing** → Loaded, chunked, embedded, stored in pgvector
4. **User Question** → Converted to embedding
5. **Semantic Search** → pgvector finds similar chunks (cosine similarity)
6. **Context Retrieval** → Top K chunks combined
7. **Answer Generation** → GPT-3.5-turbo or Intelligent Summarizer
8. **Response** → Answer + sources + metadata returned
9. **Display** → Rendered in chat with TTS and feedback options
10. **Logging** → Query logged for analytics

**Technologies in Action:**
- **Next.js:** Renders UI, handles routing, SSR
- **FastAPI:** Processes requests, orchestrates services
- **LangChain:** Document loading, splitting, retrieval chains
- **OpenAI:** Embeddings (semantic vectors), GPT (answers), Whisper (STT), TTS
- **PostgreSQL + pgvector:** Stores documents, chunks, embeddings, performs similarity search
- **Supabase:** Database hosting, authentication, file storage
- **NLTK:** Fallback text analysis and summarization

---

This architecture enables DevDocs-AI to provide fast, accurate, and contextual answers to documentation questions while supporting advanced features like voice input/output and maintaining user privacy through secure multi-tenancy.


