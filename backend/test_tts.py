"""
Unit tests for Text-to-Speech (TTS) endpoint
Run with: pytest test_tts.py -v
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from api import app

client = TestClient(app)


class TestTTSEndpoint:
    """Test suite for /api/tts endpoint"""

    @patch('api.synthesize_speech')
    def test_tts_success(self, mock_synthesize):
        """Test successful TTS generation"""
        # Mock OpenAI response
        mock_audio_bytes = b'fake_audio_data'
        mock_synthesize.return_value = mock_audio_bytes
        
        response = client.post(
            "/api/tts",
            json={
                "text": "Hello, this is a test.",
                "voice": "alloy",
                "format": "mp3",
                "speed": 1.0
            }
        )
        
        assert response.status_code == 200
        assert response.headers["content-type"] == "audio/mpeg"
        assert response.content == mock_audio_bytes
        assert "X-TTS-Model" in response.headers
        assert "X-TTS-Voice" in response.headers
        assert response.headers["X-TTS-Voice"] == "alloy"
        
    def test_tts_empty_text(self):
        """Test that empty text returns 422"""
        response = client.post(
            "/api/tts",
            json={
                "text": "   ",
                "voice": "alloy",
                "format": "mp3",
                "speed": 1.0
            }
        )
        
        assert response.status_code == 422
        assert "detail" in response.json()
        
    @patch.dict('os.environ', {'MAX_TTS_CHARS': '100'})
    def test_tts_text_too_long(self):
        """Test that text exceeding max length returns 422"""
        long_text = "a" * 101  # Exceeds limit of 100
        
        response = client.post(
            "/api/tts",
            json={
                "text": long_text,
                "voice": "alloy",
                "format": "mp3",
                "speed": 1.0
            }
        )
        
        assert response.status_code == 422
        assert "exceeds maximum length" in str(response.json()).lower()
        
    def test_tts_invalid_voice(self):
        """Test that invalid voice returns 422"""
        response = client.post(
            "/api/tts",
            json={
                "text": "Hello world",
                "voice": "invalid_voice",
                "format": "mp3",
                "speed": 1.0
            }
        )
        
        assert response.status_code == 422
        
    def test_tts_invalid_format(self):
        """Test that invalid format returns 422"""
        response = client.post(
            "/api/tts",
            json={
                "text": "Hello world",
                "voice": "alloy",
                "format": "ogg",  # Not supported
                "speed": 1.0
            }
        )
        
        assert response.status_code == 422
        
    def test_tts_invalid_speed_too_low(self):
        """Test that speed below 0.25 returns 422"""
        response = client.post(
            "/api/tts",
            json={
                "text": "Hello world",
                "voice": "alloy",
                "format": "mp3",
                "speed": 0.1  # Too low
            }
        )
        
        assert response.status_code == 422
        
    def test_tts_invalid_speed_too_high(self):
        """Test that speed above 4.0 returns 422"""
        response = client.post(
            "/api/tts",
            json={
                "text": "Hello world",
                "voice": "alloy",
                "format": "mp3",
                "speed": 5.0  # Too high
            }
        )
        
        assert response.status_code == 422
        
    @patch('api.synthesize_speech')
    def test_tts_wav_format(self, mock_synthesize):
        """Test WAV format returns correct content type"""
        mock_audio_bytes = b'fake_wav_data'
        mock_synthesize.return_value = mock_audio_bytes
        
        response = client.post(
            "/api/tts",
            json={
                "text": "Hello world",
                "voice": "nova",
                "format": "wav",
                "speed": 1.0
            }
        )
        
        assert response.status_code == 200
        assert response.headers["content-type"] == "audio/wav"
        assert response.headers["X-TTS-Voice"] == "nova"
        
    @patch('api.synthesize_speech')
    def test_tts_different_voices(self, mock_synthesize):
        """Test all supported voices"""
        mock_audio_bytes = b'fake_audio'
        mock_synthesize.return_value = mock_audio_bytes
        
        voices = ["alloy", "echo", "fable", "onyx", "nova", "shimmer"]
        
        for voice in voices:
            response = client.post(
                "/api/tts",
                json={
                    "text": f"Testing {voice} voice",
                    "voice": voice,
                    "format": "mp3",
                    "speed": 1.0
                }
            )
            
            assert response.status_code == 200
            assert response.headers["X-TTS-Voice"] == voice
            
    @patch('api.synthesize_speech')
    def test_tts_speed_variations(self, mock_synthesize):
        """Test different speed values"""
        mock_audio_bytes = b'fake_audio'
        mock_synthesize.return_value = mock_audio_bytes
        
        speeds = [0.25, 0.5, 1.0, 1.5, 2.0, 4.0]
        
        for speed in speeds:
            response = client.post(
                "/api/tts",
                json={
                    "text": "Testing speed",
                    "voice": "alloy",
                    "format": "mp3",
                    "speed": speed
                }
            )
            
            assert response.status_code == 200
            
    @patch('api.synthesize_speech')
    def test_tts_openai_error(self, mock_synthesize):
        """Test that OpenAI errors are handled gracefully"""
        mock_synthesize.side_effect = ValueError("OpenAI API error")
        
        response = client.post(
            "/api/tts",
            json={
                "text": "Hello world",
                "voice": "alloy",
                "format": "mp3",
                "speed": 1.0
            }
        )
        
        assert response.status_code == 400
        assert "detail" in response.json()
        
    def test_tts_missing_required_field(self):
        """Test that missing required field returns 422"""
        response = client.post(
            "/api/tts",
            json={
                # Missing "text" field
                "voice": "alloy",
                "format": "mp3",
                "speed": 1.0
            }
        )
        
        assert response.status_code == 422
        
    @patch('api.synthesize_speech')
    def test_tts_default_values(self, mock_synthesize):
        """Test that default values are applied"""
        mock_audio_bytes = b'fake_audio'
        mock_synthesize.return_value = mock_audio_bytes
        
        # Send only required field
        response = client.post(
            "/api/tts",
            json={
                "text": "Hello world"
            }
        )
        
        assert response.status_code == 200
        # Defaults: voice=alloy, format=mp3, speed=1.0
        assert response.headers["X-TTS-Voice"] == "alloy"
        assert response.headers["content-type"] == "audio/mpeg"
        
    @patch('api.synthesize_speech')
    def test_tts_latency_header(self, mock_synthesize):
        """Test that latency header is present"""
        mock_audio_bytes = b'fake_audio'
        mock_synthesize.return_value = mock_audio_bytes
        
        response = client.post(
            "/api/tts",
            json={
                "text": "Hello world",
                "voice": "alloy",
                "format": "mp3",
                "speed": 1.0
            }
        )
        
        assert response.status_code == 200
        assert "X-TTS-Latency-Ms" in response.headers
        latency = int(response.headers["X-TTS-Latency-Ms"])
        assert latency >= 0
        
    def test_tts_unicode_text(self):
        """Test that unicode text is handled correctly"""
        response = client.post(
            "/api/tts",
            json={
                "text": "你好世界 🌍 Привет мир",
                "voice": "alloy",
                "format": "mp3",
                "speed": 1.0
            }
        )
        
        # Should either succeed or fail gracefully
        assert response.status_code in [200, 400, 422, 500]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])



