#!/usr/bin/env python3
"""
Unit tests for audio transcription endpoint
Tests validation, error handling, and OpenAI integration (mocked)
"""

import os
import sys
import pytest
from unittest.mock import Mock, patch, MagicMock
from io import BytesIO
import tempfile

# Add the current directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fastapi.testclient import TestClient
from api import app

client = TestClient(app)

# Mock audio file data
MOCK_AUDIO_DATA = b"fake audio data for testing"
VALID_AUDIO_FILE = ("audio.webm", BytesIO(MOCK_AUDIO_DATA), "audio/webm")
LARGE_AUDIO_FILE = ("audio.webm", BytesIO(b"x" * (26 * 1024 * 1024)), "audio/webm")  # 26MB
EMPTY_FILE = ("audio.webm", BytesIO(b""), "audio/webm")
INVALID_FILE = ("document.pdf", BytesIO(MOCK_AUDIO_DATA), "application/pdf")


class TestTranscriptionEndpoint:
    """Test cases for /api/transcribe endpoint"""
    
    def test_missing_file(self):
        """Test that missing file returns 422"""
        response = client.post("/api/transcribe")
        assert response.status_code == 422
    
    def test_empty_file(self):
        """Test that empty file returns 400"""
        files = {"file": EMPTY_FILE}
        response = client.post("/api/transcribe", files=files)
        assert response.status_code == 400
        assert "empty" in response.json()["detail"].lower()
    
    def test_invalid_content_type(self):
        """Test that invalid file type returns 415"""
        files = {"file": INVALID_FILE}
        response = client.post("/api/transcribe", files=files)
        assert response.status_code == 415
        assert "unsupported" in response.json()["detail"].lower()
    
    @patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"})
    @patch("api.OpenAI")
    def test_file_too_large(self, mock_openai_class):
        """Test that file exceeding size limit returns 413"""
        files = {"file": LARGE_AUDIO_FILE}
        response = client.post("/api/transcribe", files=files)
        assert response.status_code == 413
        assert "too large" in response.json()["detail"].lower()
    
    @patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"})
    @patch("api.OpenAI")
    def test_successful_transcription_gpt4o(self, mock_openai_class):
        """Test successful transcription with gpt-4o-transcribe"""
        # Mock OpenAI client
        mock_client = MagicMock()
        mock_openai_class.return_value = mock_client
        
        # Mock transcription response
        mock_transcript = Mock()
        mock_transcript.text = "This is a test transcription"
        mock_client.audio.transcriptions.create.return_value = mock_transcript
        
        files = {"file": VALID_AUDIO_FILE}
        response = client.post("/api/transcribe", files=files)
        
        assert response.status_code == 200
        data = response.json()
        assert data["text"] == "This is a test transcription"
        assert data["model"] == "gpt-4o-transcribe"
        assert "duration_ms" in data
    
    @patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"})
    @patch("api.OpenAI")
    def test_fallback_to_whisper(self, mock_openai_class):
        """Test fallback to whisper-1 when gpt-4o-transcribe fails"""
        # Mock OpenAI client
        mock_client = MagicMock()
        mock_openai_class.return_value = mock_client
        
        # Mock gpt-4o-transcribe failure, then whisper-1 success
        mock_transcript = Mock()
        mock_transcript.text = "Whisper transcription"
        
        def side_effect(*args, **kwargs):
            if kwargs.get("model") == "gpt-4o-transcribe":
                raise Exception("Model not found")
            return mock_transcript
        
        mock_client.audio.transcriptions.create.side_effect = side_effect
        
        files = {"file": VALID_AUDIO_FILE}
        response = client.post("/api/transcribe", files=files)
        
        assert response.status_code == 200
        data = response.json()
        assert data["text"] == "Whisper transcription"
        assert data["model"] == "whisper-1"
    
    @patch.dict(os.environ, {"OPENAI_API_KEY": ""})
    def test_missing_api_key(self):
        """Test that missing API key returns 500"""
        files = {"file": VALID_AUDIO_FILE}
        response = client.post("/api/transcribe", files=files)
        assert response.status_code == 500
        assert "not configured" in response.json()["detail"].lower() or "failed" in response.json()["detail"].lower()
    
    @patch.dict(os.environ, {"OPENAI_API_KEY": "test-key", "MAX_AUDIO_UPLOAD_MB": "10"})
    @patch("api.OpenAI")
    def test_custom_max_size(self, mock_openai_class):
        """Test that custom MAX_AUDIO_UPLOAD_MB is respected"""
        # Create 11MB file
        large_file = ("audio.webm", BytesIO(b"x" * (11 * 1024 * 1024)), "audio/webm")
        files = {"file": large_file}
        response = client.post("/api/transcribe", files=files)
        assert response.status_code == 413


if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v"])





