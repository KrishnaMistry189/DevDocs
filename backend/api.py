"""
Main FastAPI application for DevDocs AI
Handles file uploads, RAG-based Q&A, and feedback collection
"""

import os
import time
import uuid
import json
from typing import List, Optional
from datetime import datetime

from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field, validator
import httpx
from openai import OpenAI

from supabase_client import get_supabase_client
from rag_service import get_rag_service
from kafka_producer import KafkaProducer
from utils.loaders import DocumentLoader
from utils.splitters import DocumentSplitter
import tempfile
from fastapi.responses import Response

app = FastAPI(title="DevDocs AI API", version="1.0.0")

# --- CORS middleware -------------------------------------------------------
# Accept a comma-separated ALLOWED_ORIGINS env variable so we don't have to
# hard-code preview/production URLs in source control.
# Example in Render dashboard:
#   ALLOWED_ORIGINS=https://dev-docs-ai.vercel.app,https://devdocs-ai.onrender.com
# Fallback to localhost when the variable is not set (local dev).

_default_origins = [
    "http://localhost:3000",
    "http://frontend:3000",
]

origins_env = os.getenv("ALLOWED_ORIGINS")
if origins_env:
    _default_origins.extend([o.strip() for o in origins_env.split(",") if o.strip()])

app.add_middleware(
    CORSMiddleware,
    allow_origins=_default_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
supabase = get_supabase_client()
kafka_producer = KafkaProducer()
loader = DocumentLoader()
splitter = DocumentSplitter()

# Pydantic models
class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, description="The question to ask about the document")
    doc_id: str = Field(..., description="The document ID to search in")
    user_id: Optional[str] = Field(None, description="The user ID making the request")

class FeedbackRequest(BaseModel):
    query: str
    answer: str
    was_helpful: bool
    notes: Optional[str] = None
    doc_id: Optional[str] = None
    user_id: Optional[str] = None

class DocumentResponse(BaseModel):
    id: str
    name: str
    version: Optional[str]
    type: str
    created_at: datetime

class TranscribeResponse(BaseModel):
    text: str
    model: str
    duration_ms: Optional[int] = None

class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Text to synthesize")
    voice: str = Field("alloy", description="Voice to use (alloy, echo, fable, onyx, nova, shimmer)")
    format: str = Field("mp3", description="Audio format (mp3 or wav)")
    speed: float = Field(1.0, ge=0.25, le=4.0, description="Speed of speech (0.25 to 4.0)")
    
    @validator('text')
    def validate_text(cls, v):
        v = v.strip()
        if not v:
            raise ValueError("Text cannot be empty")
        max_chars = int(os.getenv("MAX_TTS_CHARS", "5000"))
        if len(v) > max_chars:
            raise ValueError(f"Text exceeds maximum length of {max_chars} characters")
        return v
    
    @validator('voice')
    def validate_voice(cls, v):
        allowed_voices = ["alloy", "echo", "fable", "onyx", "nova", "shimmer"]
        if v not in allowed_voices:
            raise ValueError(f"Voice must be one of: {', '.join(allowed_voices)}")
        return v
    
    @validator('format')
    def validate_format(cls, v):
        allowed_formats = ["mp3", "wav"]
        if v not in allowed_formats:
            raise ValueError(f"Format must be one of: {', '.join(allowed_formats)}")
        return v

async def process_document_immediately(doc_id: str, storage_path: str, doc_type: str, user_id: str, filename: str):
    """Process a document immediately: load, chunk, embed, and store"""
    try:
        print(f"🔄 Processing document immediately: {filename} (ID: {doc_id})")
        
        # Download file from Supabase Storage
        file_content = supabase.storage.from_("api-docs").download(storage_path)
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(filename)[1]) as temp_file:
            temp_file.write(file_content)
            temp_file_path = temp_file.name
        
        try:
            # Load document based on type
            if doc_type == "openapi":
                documents = loader.load_openapi(temp_file_path)
            elif doc_type == "pdf":
                documents = loader.load_pdf(temp_file_path)
            elif doc_type == "markdown":
                documents = loader.load_markdown(temp_file_path)
            else:
                raise ValueError(f"Unsupported document type: {doc_type}")
            
            # Split documents into chunks
            chunks = splitter.split_documents(documents)
            
            # Create embeddings and store in database
            rag_service = get_rag_service()
            
            for i, chunk in enumerate(chunks):
                # Get embedding for chunk text
                embedding = rag_service.get_embedding(chunk["text"])
                
                # Prepare chunk data
                chunk_data = {
                    "doc_id": doc_id,
                    "chunk_text": chunk["text"],
                    "metadata": chunk.get("metadata", {}),
                    "embedding": embedding,
                    "chunk_index": i
                }
                
                # Insert into database
                result = supabase.table("api_chunks").insert(chunk_data).execute()
                
                if not result.data:
                    print(f"⚠️  Failed to store chunk {i} for document {doc_id}")
            
            # Update document status to ready
            supabase.table("api_documents").update(
                {"status": "ready"}
            ).eq("id", doc_id).execute()
            
            print(f"✅ Successfully processed {len(chunks)} chunks for document {doc_id}")
            
        finally:
            # Clean up temporary file
            os.unlink(temp_file_path)
            
    except Exception as e:
        print(f"❌ Error processing document {doc_id}: {str(e)}")
        # Update document status to failed
        supabase.table("api_documents").update(
            {"status": "failed", "error": str(e)}
        ).eq("id", doc_id).execute()
        raise

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "DevDocs AI API is running", "version": "1.0.0"}

@app.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    user_id: str = Form(...),
    version: Optional[str] = Form(None)
):
    """
    Upload a document (OpenAPI spec, PDF, or Markdown)
    Stores file in Supabase Storage and emits Kafka event for processing
    """
    try:
        print(f"📤 Upload request received: file={file.filename}, user_id={user_id}")
        # Validate file type
        allowed_types = ['.yaml', '.yml', '.json', '.pdf', '.md', '.markdown']
        file_extension = os.path.splitext(file.filename)[1].lower()
        
        if file_extension not in allowed_types:
            raise HTTPException(
                status_code=400, 
                detail=f"File type {file_extension} not supported. Allowed: {allowed_types}"
            )

        # Determine document type
        doc_type_map = {
            '.yaml': 'openapi', '.yml': 'openapi', '.json': 'openapi',
            '.pdf': 'pdf', '.md': 'markdown', '.markdown': 'markdown'
        }
        doc_type = doc_type_map[file_extension]

        # Generate unique ID and storage path
        doc_id = str(uuid.uuid4())
        storage_path = f"documents/{user_id}/{doc_id}/{file.filename}"

        # Upload file to Supabase Storage
        file_content = await file.read()
        print(f"📁 Uploading to storage: {storage_path}")
        supabase.storage.from_("api-docs").upload(
            path=storage_path,
            file=file_content,
            file_options={"content-type": file.content_type}
        )
        print(f"✅ File uploaded to storage successfully")

        # Store document metadata in database
        document_data = {
            "id": doc_id,
            "name": file.filename,
            "version": version,
            "type": doc_type,
            "storage_path": storage_path,
            "user_id": user_id,
            "status": "processing"
        }
        
        print(f"💾 Inserting document metadata: {document_data}")
        result = supabase.table("api_documents").insert(document_data).execute()
        
        if not result.data:
            print(f"❌ Failed to insert document metadata")
            raise HTTPException(status_code=500, detail="Failed to store document metadata")
        
        print(f"✅ Document metadata stored successfully")

        # Try to emit Kafka event for processing (if available)
        try:
            kafka_event = {
                "doc_id": doc_id,
                "storage_path": storage_path,
                "doc_type": doc_type,
                "user_id": user_id,
                "filename": file.filename
            }
            
            kafka_producer.send_message("api-doc-upload", kafka_event)
            print(f"✅ Kafka event sent for document {doc_id}")
        except Exception as e:
            print(f"⚠️  Kafka event failed: {str(e)}")
            # Continue without Kafka - we'll process immediately

        # Process document immediately if Kafka is not available
        try:
            await process_document_immediately(doc_id, storage_path, doc_type, user_id, file.filename)
            print(f"✅ Document processed immediately: {doc_id}")
        except Exception as e:
            print(f"❌ Immediate processing failed: {str(e)}")
            import traceback
            traceback.print_exc()
            # Update document status to failed
            supabase.table("api_documents").update(
                {"status": "failed", "error": str(e)}
            ).eq("id", doc_id).execute()
            print(f"📝 Document {doc_id} marked as failed due to processing error")

        return {
            "message": "Document uploaded successfully",
            "doc_id": doc_id,
            "status": "processing"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

def synthesize_speech(text: str, voice: str = "alloy", fmt: str = "mp3", speed: float = 1.0) -> bytes:
    """
    Synthesize speech using OpenAI Text-to-Speech API
    Returns audio bytes
    """
    try:
        # Initialize OpenAI client
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key or openai_api_key == "your_openai_api_key_here":
            raise ValueError("OPENAI_API_KEY not configured")
        
        client = OpenAI(api_key=openai_api_key, timeout=30.0)
        
        # Get TTS model from env or use default
        tts_model = os.getenv("OPENAI_TTS_MODEL", "tts-1")
        
        # Map format to response format
        response_format = fmt  # "mp3" or "wav"
        
        # Call OpenAI TTS API
        response = client.audio.speech.create(
            model=tts_model,
            voice=voice,
            input=text,
            response_format=response_format,
            speed=speed
        )
        
        # Return audio bytes
        return response.content
        
    except Exception as e:
        error_msg = str(e)
        print(f"❌ TTS synthesis failed: {error_msg}")
        # Don't leak API keys in error messages
        if openai_api_key and openai_api_key[:10] in error_msg:
            error_msg = error_msg.replace(openai_api_key[:10], "[REDACTED]")
        raise ValueError(f"Speech synthesis failed: {error_msg}")

async def transcribe_audio(
    file_bytes: bytes,
    filename: str,
    content_type: str,
    model: str = "gpt-4o-transcribe",
    language: Optional[str] = "en",
    prompt: Optional[str] = None
) -> dict:
    """
    Transcribe audio using OpenAI Speech-to-Text API
    Tries gpt-4o-transcribe first, falls back to whisper-1 if needed
    Returns: dict with text, model, and duration_ms
    """
    start_time = time.time()
    request_id = str(uuid.uuid4())
    
    try:
        # Initialize OpenAI client
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key or openai_api_key == "your_openai_api_key_here":
            raise ValueError("OPENAI_API_KEY not configured")
        
        client = OpenAI(api_key=openai_api_key)
        
        # Prepare file for OpenAI API
        # OpenAI expects a file-like object, so we'll use tempfile
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(filename)[1]) as temp_file:
            temp_file.write(file_bytes)
            temp_file_path = temp_file.name
        
        try:
            # Try gpt-4o-transcribe first (preferred)
            if model == "gpt-4o-transcribe":
                try:
                    print(f"🎤 [Request {request_id}] Attempting transcription with gpt-4o-transcribe")
                    with open(temp_file_path, "rb") as audio_file:
                        transcript = client.audio.transcriptions.create(
                            model="gpt-4o-transcribe",
                            file=audio_file,
                            language=language,
                            prompt=prompt,
                            response_format="json"
                        )
                    duration_ms = int((time.time() - start_time) * 1000)
                    print(f"✅ [Request {request_id}] Transcription successful with gpt-4o-transcribe in {duration_ms}ms")
                    return {
                        "text": transcript.text,
                        "model": "gpt-4o-transcribe",
                        "duration_ms": duration_ms
                    }
                except Exception as e:
                    # If gpt-4o-transcribe fails, fallback to whisper-1
                    error_msg = str(e)
                    print(f"⚠️  [Request {request_id}] gpt-4o-transcribe failed: {error_msg}, falling back to whisper-1")
                    if "model" in error_msg.lower() or "not found" in error_msg.lower():
                        # Model not available, use whisper-1
                        model = "whisper-1"
                    else:
                        # Other error, still try whisper-1
                        model = "whisper-1"
            
            # Fallback to whisper-1
            if model == "whisper-1":
                print(f"🎤 [Request {request_id}] Attempting transcription with whisper-1")
                with open(temp_file_path, "rb") as audio_file:
                    transcript = client.audio.transcriptions.create(
                        model="whisper-1",
                        file=audio_file,
                        language=language,
                        prompt=prompt,
                        response_format="json"
                    )
                duration_ms = int((time.time() - start_time) * 1000)
                print(f"✅ [Request {request_id}] Transcription successful with whisper-1 in {duration_ms}ms")
                return {
                    "text": transcript.text,
                    "model": "whisper-1",
                    "duration_ms": duration_ms
                }
            
            raise ValueError(f"Unsupported model: {model}")
            
        finally:
            # Clean up temp file
            if os.path.exists(temp_file_path):
                os.unlink(temp_file_path)
                
    except Exception as e:
        duration_ms = int((time.time() - start_time) * 1000)
        error_msg = str(e)
        print(f"❌ [Request {request_id}] Transcription failed after {duration_ms}ms: {error_msg}")
        # Don't log API keys or sensitive info
        safe_error = error_msg.replace(openai_api_key[:10] if openai_api_key else "", "[REDACTED]")
        raise HTTPException(
            status_code=500,
            detail=f"Transcription failed: {safe_error}"
        )

@app.post("/api/tts")
async def text_to_speech_endpoint(request: TTSRequest):
    """
    Convert text to speech using OpenAI TTS
    Returns audio file (mp3 or wav)
    """
    request_id = str(uuid.uuid4())
    start_time = time.time()
    
    try:
        print(f"🔊 [Request {request_id}] TTS request: {len(request.text)} chars, voice={request.voice}, format={request.format}, speed={request.speed}")
        
        # Synthesize speech
        audio_bytes = synthesize_speech(
            text=request.text,
            voice=request.voice,
            fmt=request.format,
            speed=request.speed
        )
        
        duration_ms = int((time.time() - start_time) * 1000)
        print(f"✅ [Request {request_id}] TTS synthesis successful in {duration_ms}ms, {len(audio_bytes)} bytes")
        
        # Determine content type
        content_type = "audio/mpeg" if request.format == "mp3" else "audio/wav"
        
        # Get model name from env
        tts_model = os.getenv("OPENAI_TTS_MODEL", "tts-1")
        
        # Return audio with headers
        return Response(
            content=audio_bytes,
            media_type=content_type,
            headers={
                "X-TTS-Model": tts_model,
                "X-TTS-Voice": request.voice,
                "X-TTS-Latency-Ms": str(duration_ms),
                "Content-Disposition": f'inline; filename="speech.{request.format}"'
            }
        )
        
    except ValueError as e:
        error_msg = str(e)
        print(f"❌ [Request {request_id}] TTS validation error: {error_msg}")
        raise HTTPException(status_code=400, detail=error_msg)
    except Exception as e:
        error_msg = str(e)
        print(f"❌ [Request {request_id}] TTS error: {error_msg}")
        raise HTTPException(status_code=500, detail=f"TTS failed: {error_msg}")

@app.post("/api/transcribe", response_model=TranscribeResponse)
async def transcribe_audio_endpoint(
    file: UploadFile = File(...),
    language: Optional[str] = Form("en"),
    prompt: Optional[str] = Form(None),
    response_format: Optional[str] = Form("json"),
    model: Optional[str] = Form("gpt-4o-transcribe")
):
    """
    Transcribe audio file using OpenAI Speech-to-Text
    Supports gpt-4o-transcribe (preferred) and whisper-1 (fallback)
    """
    request_id = str(uuid.uuid4())
    
    try:
        # Validate file is provided
        if not file:
            raise HTTPException(status_code=422, detail="No file provided")
        
        # Validate file size (25MB max)
        max_size_mb = int(os.getenv("MAX_AUDIO_UPLOAD_MB", "25"))
        max_size_bytes = max_size_mb * 1024 * 1024
        
        # Read file content
        file_content = await file.read()
        file_size = len(file_content)
        
        if file_size == 0:
            raise HTTPException(status_code=400, detail="Empty file not allowed")
        
        if file_size > max_size_bytes:
            raise HTTPException(
                status_code=413,
                detail=f"File too large. Maximum size: {max_size_mb}MB"
            )
        
        # Validate MIME type
        allowed_mime_types = [
            "audio/webm",
            "audio/wav",
            "audio/mpeg",
            "audio/mp4",
            "audio/x-m4a",
            "audio/ogg",
            "audio/mp3",
            "audio/x-wav",
            "audio/wave"
        ]
        
        content_type = file.content_type or ""
        # Also check filename extension as fallback
        filename_lower = (file.filename or "").lower()
        valid_extensions = [".webm", ".wav", ".mp3", ".mpeg", ".mp4", ".m4a", ".ogg"]
        has_valid_extension = any(filename_lower.endswith(ext) for ext in valid_extensions)
        
        if content_type not in allowed_mime_types and not has_valid_extension:
            raise HTTPException(
                status_code=415,
                detail=f"Unsupported file type. Allowed types: {', '.join(allowed_mime_types)}"
            )
        
        # Sanitize filename
        safe_filename = os.path.basename(file.filename or "audio.webm")
        safe_filename = "".join(c for c in safe_filename if c.isalnum() or c in ".-_")[:255]
        
        # Validate model
        if model not in ["gpt-4o-transcribe", "whisper-1"]:
            # Use default if invalid
            model = os.getenv("OPENAI_TRANSCRIBE_MODEL", "gpt-4o-transcribe")
            if model not in ["gpt-4o-transcribe", "whisper-1"]:
                model = "gpt-4o-transcribe"
        
        print(f"🎤 [Request {request_id}] Transcribing audio: {safe_filename} ({file_size} bytes, {content_type})")
        
        # Perform transcription
        result = await transcribe_audio(
            file_bytes=file_content,
            filename=safe_filename,
            content_type=content_type,
            model=model,
            language=language,
            prompt=prompt
        )
        
        return TranscribeResponse(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        error_msg = str(e)
        print(f"❌ [Request {request_id}] Transcription endpoint error: {error_msg}")
        raise HTTPException(
            status_code=500,
            detail=f"Transcription failed: {error_msg}"
        )

@app.get("/documents/{user_id}")
async def get_documents(user_id: str):
    """Get all documents for a user"""
    try:
        result = supabase.table("api_documents").select("*").eq("user_id", user_id).execute()
        return {"documents": result.data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch documents: {str(e)}")

@app.post("/ask")
async def ask_question(request: AskRequest):
    """
    Ask a question about a specific document using RAG
    Returns streaming response with answer and sources
    """
    try:
        start_time = time.time()
        
        # Validate query
        if not request.question.strip():
            raise HTTPException(status_code=400, detail="Empty query not allowed")
        
        print(f"🔍 Processing query: '{request.question}' for document: {request.doc_id}")
        
        # Get document info
        doc_result = supabase.table("api_documents").select("*").eq("id", request.doc_id).execute()
        if not doc_result.data:
            raise HTTPException(status_code=404, detail="Document not found")
        
        document = doc_result.data[0]
        
        # Get answer using RAG service
        rag_service = get_rag_service()
        answer, sources, chunk_count = await rag_service.get_answer(
            question=request.question,
            doc_id=request.doc_id,
            user_id=request.user_id
        )
        
        response_time = int((time.time() - start_time) * 1000)
        
        print(f"✅ Query processed successfully. Found {chunk_count} chunks, response time: {response_time}ms")
        
        # Log query for analytics
        log_data = {
            "query": request.question,
            "doc_id": request.doc_id,
            "user_id": request.user_id,
            "response_time_ms": response_time,
            "chunk_count": chunk_count
        }
        
        supabase.table("query_logs").insert(log_data).execute()
        
        return {
            "answer": answer,
            "sources": sources,
            "document": document,
            "response_time_ms": response_time,
            "chunk_count": chunk_count
        }

    except Exception as e:
        print(f"❌ Error processing query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get answer: {str(e)}")

@app.post("/ask/stream")
async def ask_question_stream(request: AskRequest):
    """
    Stream the answer for better UX
    """
    try:
        async def generate_response():
            start_time = time.time()
            
            # Get document info
            doc_result = supabase.table("api_documents").select("*").eq("id", request.doc_id).execute()
            if not doc_result.data:
                yield f"data: {json.dumps({'error': 'Document not found'})}\n\n"
                return
            
            document = doc_result.data[0]
            
            # Stream answer using RAG service
            rag_service = get_rag_service()
            async for chunk in rag_service.get_answer_stream(
                question=request.question,
                doc_id=request.doc_id,
                user_id=request.user_id
            ):
                yield f"data: {json.dumps(chunk)}\n\n"
            
            # Send final metadata
            response_time = int((time.time() - start_time) * 1000)
            yield f"data: {json.dumps({'metadata': {'response_time_ms': response_time}})}\n\n"
            
            # Log query
            log_data = {
                "query": request.question,
                "doc_id": request.doc_id,
                "user_id": request.user_id,
                "response_time_ms": response_time
            }
            supabase.table("query_logs").insert(log_data).execute()

        return StreamingResponse(
            generate_response(),
            media_type="text/plain",
            headers={"Cache-Control": "no-cache", "Connection": "keep-alive"}
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Streaming failed: {str(e)}")

@app.post("/feedback")
async def submit_feedback(request: FeedbackRequest):
    """Submit feedback for a Q&A interaction"""
    try:
        feedback_data = {
            "query": request.query,
            "answer": request.answer,
            "was_helpful": request.was_helpful,
            "notes": request.notes,
            "doc_id": request.doc_id,
            "user_id": request.user_id
        }
        
        result = supabase.table("qa_feedback").insert(feedback_data).execute()
        
        if not result.data:
            raise HTTPException(status_code=500, detail="Failed to store feedback")
        
        return {"message": "Feedback submitted successfully"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to submit feedback: {str(e)}")

@app.get("/search/{doc_id}")
async def search_chunks(doc_id: str, query: str, limit: int = 10):
    """Search for relevant chunks in a document"""
    try:
        # Get chunks using vector similarity search
        result = supabase.rpc(
            "match_documents",
            {
                "query_embedding": get_rag_service().get_embedding(query),
                "match_count": limit,
                "filter": {"doc_id": doc_id}
            }
        ).execute()
        
        return {"chunks": result.data}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

@app.get("/status/{doc_id}")
async def get_document_status(doc_id: str):
    """Get document processing status and chunk count"""
    try:
        # Get document info
        doc_result = supabase.table("api_documents").select("*").eq("id", doc_id).execute()
        if not doc_result.data:
            raise HTTPException(status_code=404, detail="Document not found")
        
        document = doc_result.data[0]
        
        # Get chunk count
        chunks_result = supabase.table("api_chunks").select("id").eq("doc_id", doc_id).execute()
        chunk_count = len(chunks_result.data)
        
        # Determine status
        # Priority: Check chunk count first (most reliable indicator)
        if chunk_count > 0:
            status = "ready"
        elif document.get("status") == "failed":
            status = "failed"
        else:
            status = "processing"
        
        return {
            "doc_id": doc_id,
            "status": status,
            "chunk_count": chunk_count,
            "document": document
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Status check failed: {str(e)}")

@app.post("/process/{doc_id}")
async def process_document_manually(doc_id: str):
    """Manually trigger document processing"""
    try:
        # Get document info
        doc_result = supabase.table("api_documents").select("*").eq("id", doc_id).execute()
        if not doc_result.data:
            raise HTTPException(status_code=404, detail="Document not found")
        
        document = doc_result.data[0]
        
        # Check if already processed
        chunks_result = supabase.table("api_chunks").select("id").eq("doc_id", doc_id).execute()
        if len(chunks_result.data) > 0:
            return {"message": "Document already processed", "doc_id": doc_id, "status": "ready"}
        
        # Process the document
        await process_document_immediately(
            doc_id=doc_id,
            storage_path=document["storage_path"],
            doc_type=document["type"],
            user_id=document["user_id"],
            filename=document["name"]
        )
        
        return {"message": "Document processed successfully", "doc_id": doc_id, "status": "ready"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")

@app.post("/debug/process-all/{user_id}")
async def debug_process_all_documents(user_id: str):
    """Debug endpoint: Force process all documents for a user that have no chunks"""
    try:
        # Get all documents for the user
        docs_result = supabase.table("api_documents").select("*").eq("user_id", user_id).execute()
        documents = docs_result.data
        
        processed_count = 0
        failed_count = 0
        results = []
        
        for doc in documents:
            doc_id = doc['id']
            doc_name = doc['name']
            
            # Check if document has chunks
            chunks_result = supabase.table("api_chunks").select("id").eq("doc_id", doc_id).execute()
            chunk_count = len(chunks_result.data)
            
            if chunk_count == 0:  # No chunks, needs processing
                try:
                    print(f"🔄 Force processing document: {doc_name} (ID: {doc_id})")
                    await process_document_immediately(
                        doc_id=doc_id,
                        storage_path=doc["storage_path"],
                        doc_type=doc["type"],
                        user_id=doc["user_id"],
                        filename=doc["name"]
                    )
                    processed_count += 1
                    results.append({
                        "doc_id": doc_id,
                        "name": doc_name,
                        "status": "processed"
                    })
                    print(f"✅ Successfully processed: {doc_name}")
                except Exception as e:
                    failed_count += 1
                    results.append({
                        "doc_id": doc_id,
                        "name": doc_name,
                        "status": "failed",
                        "error": str(e)
                    })
                    print(f"❌ Failed to process {doc_name}: {str(e)}")
            else:
                results.append({
                    "doc_id": doc_id,
                    "name": doc_name,
                    "status": "already_processed",
                    "chunk_count": chunk_count
                })
        
        return {
            "message": f"Processing complete: {processed_count} processed, {failed_count} failed",
            "total_documents": len(documents),
            "processed": processed_count,
            "failed": failed_count,
            "results": results
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Debug processing failed: {str(e)}")

@app.get("/analytics/{user_id}")
async def get_analytics(user_id: str):
    """Get analytics for a user's documents and queries"""
    try:
        # Get document count
        docs_result = supabase.table("api_documents").select("id").eq("user_id", user_id).execute()
        doc_count = len(docs_result.data)
        
        # Get query count
        queries_result = supabase.table("query_logs").select("id").eq("user_id", user_id).execute()
        query_count = len(queries_result.data)
        
        # Get average response time
        avg_time_result = supabase.rpc(
            "get_avg_response_time",
            {"user_id_param": user_id}
        ).execute()
        
        avg_response_time = avg_time_result.data[0]["avg_time"] if avg_time_result.data else 0
        
        return {
            "document_count": doc_count,
            "query_count": query_count,
            "avg_response_time_ms": avg_response_time
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analytics failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 