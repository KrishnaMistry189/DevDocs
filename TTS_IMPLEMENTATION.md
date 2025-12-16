# Text-to-Speech (TTS) Implementation Guide

## Overview

The DevDocs AI chatbot includes a **Read Aloud** feature that uses OpenAI's Text-to-Speech API to convert both user questions and assistant answers into natural-sounding speech.

---

## Architecture

### Backend: FastAPI Endpoint

**Endpoint:** `POST /api/tts`

**Request Schema:**
```json
{
  "text": "string (required, max 5000 chars)",
  "voice": "alloy|echo|fable|onyx|nova|shimmer (default: alloy)",
  "format": "mp3|wav (default: mp3)",
  "speed": "float 0.25-4.0 (default: 1.0)"
}
```

**Response:** Raw audio bytes with headers:
- `Content-Type`: `audio/mpeg` or `audio/wav`
- `X-TTS-Model`: Model used (e.g., `tts-1`)
- `X-TTS-Voice`: Voice used
- `X-TTS-Latency-Ms`: Processing time

**Implementation:** `backend/api.py`
- Pydantic model `TTSRequest` with validators
- Helper function `synthesize_speech()` for OpenAI API calls
- Error handling with timeout (30s)
- Security: No API key leakage in errors

---

### Frontend: React Components & Hooks

**Files:**
- `frontend/components/ChatInterface.tsx` - UI with 🔊 buttons
- `frontend/hooks/useTTSPlayer.ts` - Audio playback controller
- `frontend/utils/api.ts` - API client function

**Key Features:**
1. **Read Aloud Button:** 🔊 icon appears on every message (user & assistant)
2. **Visual States:**
   - Idle: 🔊 Volume2 icon
   - Loading: Spinner animation
   - Playing: ⏹ Square icon (stop)
3. **Single Audio Controller:** Only one message plays at a time
4. **Session-based Caching:** Reduces API calls for repeated messages
5. **Abort Controller:** Cancel in-flight TTS requests

---

## Usage in Chat UI

### User Flow

1. User or assistant message appears in chat
2. User clicks 🔊 button next to any message
3. System:
   - Checks cache for existing audio
   - If not cached, calls `/api/tts`
   - Creates audio element and plays
   - Shows "playing" state (stop icon)
4. If user clicks another 🔊 button:
   - Current audio stops
   - New audio starts
5. When finished, icon returns to idle state

### Accessibility

- **Keyboard Accessible:** Buttons are focusable and activatable via Enter/Space
- **ARIA Labels:**
  - User messages: "Read question aloud"
  - Assistant messages: "Read answer aloud"
- **Hover Tooltips:** Contextual help text

---

## Implementation Details

### Backend: `synthesize_speech()` Helper

```python
def synthesize_speech(text: str, voice: str, fmt: str, speed: float) -> bytes:
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"), timeout=30.0)
    tts_model = os.getenv("OPENAI_TTS_MODEL", "tts-1")
    
    response = client.audio.speech.create(
        model=tts_model,
        voice=voice,
        input=text,
        response_format=fmt,
        speed=speed
    )
    
    return response.content
```

### Frontend: `useTTSPlayer` Hook

**State:**
- `currentMessageId`: ID of message currently playing
- `status`: 'idle' | 'loading' | 'playing' | 'error'
- `audioRef`: Reusable HTMLAudioElement
- `abortControllerRef`: Request cancellation
- `cacheRef`: Session-level object URL cache

**Functions:**
- `play(messageId, text, options)`: Start TTS for a message
- `stop()`: Stop current playback and abort requests
- `isPlaying(messageId)`: Check if message is playing
- `isLoading(messageId)`: Check if message is loading

**Cleanup:**
- Revokes object URLs on unmount
- Stops audio on unmount
- Aborts pending requests on unmount

---

## Configuration

### Environment Variables

**Backend (`backend/env.example`):**
```bash
OPENAI_API_KEY=your_openai_api_key
OPENAI_TTS_MODEL=tts-1  # or tts-1-hd for higher quality
MAX_TTS_CHARS=5000
```

**Frontend (`frontend/env.example`):**
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Voice Options

OpenAI provides 6 voices with different characteristics:
- **alloy** - Neutral, balanced (default)
- **echo** - Friendly, warm
- **fable** - Expressive, storytelling
- **onyx** - Deep, authoritative
- **nova** - Youthful, energetic
- **shimmer** - Soft, gentle

---

## Error Handling

### Backend Errors

| Error | Status | Message |
|-------|--------|---------|
| Empty text | 400/422 | "Text cannot be empty" |
| Text too long | 422 | "Text exceeds maximum length of N characters" |
| Invalid voice | 422 | "Voice must be one of: alloy, echo, ..." |
| Invalid format | 422 | "Format must be one of: mp3, wav" |
| OpenAI failure | 500 | "Speech synthesis failed: [sanitized error]" |

### Frontend Errors

- Network errors: Toast notification
- Aborted requests: Silent cleanup
- Audio playback errors: Toast + reset state
- All errors logged to console for debugging

---

## Performance Optimizations

### 1. Client-Side Caching
- Cache key: `btoa(text + voice + speed + format)`
- Stores object URLs in memory for session duration
- Instant playback for repeated messages

### 2. Request Cancellation
- AbortController cancels in-flight requests when:
  - User clicks stop
  - User starts playing different message
  - Component unmounts

### 3. Reusable Audio Element
- Single HTMLAudioElement instance
- Reduces memory overhead
- Proper cleanup with `revokeObjectURL()`

### 4. Async Processing
- FastAPI async endpoint
- Non-blocking OpenAI API calls
- Timeout protection (30s)

---

## Testing

### Manual Test Checklist

1. **Basic Playback**
   - [ ] Click 🔊 on user message → plays audio
   - [ ] Click 🔊 on assistant message → plays audio
   - [ ] Audio matches message content

2. **Single Playback (No Overlap)**
   - [ ] Play message A
   - [ ] While A is playing, click message B
   - [ ] A stops, B starts immediately
   - [ ] No audio overlap

3. **Stop Functionality**
   - [ ] Click 🔊 to play message
   - [ ] Click same button (now showing ⏹) → audio stops
   - [ ] Button returns to 🔊 state

4. **Loading States**
   - [ ] Click 🔊 → shows spinner while generating
   - [ ] Button disabled during loading
   - [ ] Transitions to "playing" state when ready

5. **Error Cases**
   - [ ] Disconnect internet → shows error toast
   - [ ] Very long message (>5000 chars) → backend returns 413
   - [ ] Error message doesn't leak API keys

6. **Caching**
   - [ ] Play message once (observe network request)
   - [ ] Stop and play same message again
   - [ ] Second playback is instant (no network request)

7. **Navigation & Cleanup**
   - [ ] Play audio
   - [ ] Navigate away from page
   - [ ] No audio continues playing
   - [ ] No memory leaks (check DevTools)

8. **Accessibility**
   - [ ] Tab to 🔊 button → receives focus
   - [ ] Press Enter/Space → activates playback
   - [ ] Screen reader announces ARIA labels

---

## API Usage & Costs

### OpenAI TTS Pricing (as of Dec 2024)
- **tts-1**: $15 per 1M characters (~$0.000015/char)
- **tts-1-hd**: $30 per 1M characters (~$0.000030/char)

### Example Costs
- 100-word answer (~500 chars): $0.0075 (tts-1)
- 1000 messages/day: ~$7.50/day (tts-1)

### Cost Optimization
- Default `MAX_TTS_CHARS=5000` limits per-request cost
- Client-side caching reduces redundant API calls
- Use `tts-1` (standard quality) for cost efficiency
- Upgrade to `tts-1-hd` for premium audio quality

---

## Troubleshooting

### Audio doesn't play
1. Check browser console for errors
2. Verify `OPENAI_API_KEY` is set in backend
3. Test endpoint directly: `curl -X POST http://localhost:8000/api/tts -H "Content-Type: application/json" -d '{"text":"Hello world"}'`
4. Check browser autoplay policies (requires user interaction)

### "TTS failed: API key not configured"
- Set `OPENAI_API_KEY` in `backend/.env`
- Restart backend server

### Button shows but nothing happens
1. Open browser DevTools Network tab
2. Click 🔊 button
3. Look for `/api/tts` request
4. Check response status and error message

### Memory leak warnings
- Ensure `useTTSPlayer` hook cleanup runs
- Check `objectUrlsRef` is being cleared
- Verify `URL.revokeObjectURL()` is called

---

## Future Enhancements

- [ ] User-selectable voice preference (saved to profile)
- [ ] Speed control UI (slider for 0.5x - 2.0x)
- [ ] Download audio button
- [ ] Persistent cache (localStorage or IndexedDB)
- [ ] Audio visualization during playback
- [ ] Streaming audio for long responses
- [ ] Multi-language voice support
- [ ] Custom voice cloning (OpenAI future API)

---

## Resources

- [OpenAI TTS API Documentation](https://platform.openai.com/docs/guides/text-to-speech)
- [FastAPI Response Documentation](https://fastapi.tiangolo.com/advanced/custom-response/)
- [Web Audio API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Audio_API)
- [HTMLAudioElement](https://developer.mozilla.org/en-US/docs/Web/API/HTMLAudioElement)

---

*Implementation completed: December 2024*



