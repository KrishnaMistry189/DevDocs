# TTS (Text-to-Speech) Implementation Test Guide

## ✅ Fixed Issues

1. **Import Error Fixed**: Added missing `useTTSPlayer` import and `Volume2`, `Square` icons to `ChatInterface.tsx`
2. **Toast Error Fixed**: Replaced `toast.info()` with `toast()` for proper react-hot-toast compatibility
3. **Build Verified**: Frontend builds successfully with no TypeScript errors
4. **Backend Tests Passed**: All 15 TTS backend tests passed successfully

## 🧪 End-to-End Testing Steps

### Prerequisites
- ✅ Backend server running on `http://localhost:8000`
- ✅ Frontend server running on `http://localhost:3000`
- ✅ OpenAI API key configured in backend `.env`
- ✅ At least one document uploaded to the system

### Test 1: Basic TTS Functionality

1. **Navigate to Application**
   - Open browser to `http://localhost:3000`
   - Login if required
   - Navigate to chat interface

2. **Select a Document**
   - Choose a document from your library
   - Ensure document is fully processed

3. **Send a Question**
   - Type a question: "What is this document about?"
   - Click Send button
   - Wait for the assistant's response

4. **Test Read Aloud - User Message**
   - Locate the Volume2 icon button on your question message (right side)
   - Click the Volume2 icon
   - Expected: 
     - Button shows Loader2 (spinning) while generating audio
     - Audio plays automatically when ready
     - Button changes to Square icon while playing
     - Button returns to Volume2 when finished

5. **Test Read Aloud - Assistant Message**
   - Locate the Volume2 icon button on the assistant's response
   - Click the Volume2 icon
   - Expected: Same behavior as step 4

6. **Test Stop Playback**
   - Click Volume2 to start playback
   - While playing (Square icon visible), click again
   - Expected: Audio stops immediately, button returns to Volume2

### Test 2: TTS Caching

1. **Play Same Message Twice**
   - Click Volume2 on a message
   - Wait for it to finish
   - Click Volume2 again on the same message
   - Expected:
     - Second playback should start almost immediately (cached)
     - Console should show: "🔊 Using cached TTS audio"

### Test 3: Multiple Messages

1. **Create Multiple Messages**
   - Send several questions and get responses
   - Try playing different messages
   - Expected:
     - Each message should have its own play button
     - Playing a new message should stop the previous one
     - Each message plays independently

### Test 4: Long Text

1. **Test Long Response**
   - Ask a question that generates a long response
   - Click the Volume2 icon
   - Expected:
     - Audio generation might take longer (loader visible)
     - Full text should be read aloud
     - Backend logs should show character count

### Test 5: Voice Recording Integration

1. **Record a Question**
   - Click the Mic button
   - Speak a question
   - Click Stop (MicOff button)
   - Wait for transcription
   - Send the transcribed question
   - Try reading the response aloud
   - Expected: Full voice-to-text-to-voice loop works

### Test 6: Error Handling

1. **Network Error Simulation**
   - Open browser DevTools (F12)
   - Go to Network tab
   - Set "Offline" mode
   - Try to play a new message (not cached)
   - Expected:
     - Error toast appears
     - Button returns to normal state
     - Other functionality continues to work

2. **API Key Error** (Optional - requires backend config change)
   - Remove OpenAI API key from backend
   - Restart backend
   - Try TTS
   - Expected: Error message displayed

## 🔍 Verification Checklist

### Frontend Components
- [x] `useTTSPlayer` hook imported correctly
- [x] `Volume2` and `Square` icons imported
- [x] No TypeScript compilation errors
- [x] Build succeeds without errors
- [x] toast.info replaced with toast

### Backend Components
- [x] `/api/tts` endpoint exists
- [x] All 15 TTS tests pass
- [x] Environment variables configured
- [x] OpenAI TTS model configured

### Integration
- [x] Frontend API function `textToSpeech` exists
- [x] Proper error handling
- [x] Abort controller for cancellation
- [x] Audio caching implemented
- [x] Object URL cleanup on unmount

## 🎯 Expected Behavior Summary

### Normal Operation
1. Click Volume2 → Loader2 (generating) → Square (playing) → Volume2 (idle)
2. Cached audio plays immediately
3. Clicking while playing stops the audio
4. Only one audio plays at a time

### Error Cases
1. Network errors show toast and return to idle
2. Invalid text shows appropriate error
3. Aborted requests don't show errors

## 📊 Backend Test Results

```
============================= test session starts =============================
test_tts.py::TestTTSEndpoint::test_tts_success PASSED                    [  6%]
test_tts.py::TestTTSEndpoint::test_tts_empty_text PASSED                 [ 13%]
test_tts.py::TestTTSEndpoint::test_tts_text_too_long PASSED              [ 20%]
test_tts.py::TestTTSEndpoint::test_tts_invalid_voice PASSED              [ 26%]
test_tts.py::TestTTSEndpoint::test_tts_invalid_format PASSED             [ 33%]
test_tts.py::TestTTSEndpoint::test_tts_invalid_speed_too_low PASSED      [ 40%]
test_tts.py::TestTTSEndpoint::test_tts_invalid_speed_too_high PASSED     [ 46%]
test_tts.py::TestTTSEndpoint::test_tts_wav_format PASSED                 [ 53%]
test_tts.py::TestTTSEndpoint::test_tts_different_voices PASSED           [ 60%]
test_tts.py::TestTTSEndpoint::test_tts_speed_variations PASSED           [ 66%]
test_tts.py::TestTTSEndpoint::test_tts_openai_error PASSED               [ 73%]
test_tts.py::TestTTSEndpoint::test_tts_missing_required_field PASSED     [ 80%]
test_tts.py::TestTTSEndpoint::test_tts_default_values PASSED             [ 86%]
test_tts.py::TestTTSEndpoint::test_tts_latency_header PASSED             [ 93%]
test_tts.py::TestTTSEndpoint::test_tts_unicode_text PASSED               [100%]

======================= 15 passed in 3.48s ========================
```

## 🚀 Quick Start Testing

**Fastest way to test:**

1. Ensure both servers are running (backend on :8000, frontend on :3000)
2. Open `http://localhost:3000` in your browser
3. Navigate to a document chat
4. Ask a question
5. Click the Volume2 icon on the response
6. Listen for audio playback

**Expected: Audio plays the response text using OpenAI's TTS service**

## 🐛 Troubleshooting

### Issue: "useTTSPlayer is not defined"
**Status**: ✅ FIXED
**Solution**: Import added to ChatInterface.tsx

### Issue: TypeScript build error with toast.info
**Status**: ✅ FIXED
**Solution**: Changed to toast()

### Issue: No audio plays
**Possible causes**:
- Check browser console for errors
- Verify OpenAI API key is set
- Check backend logs for TTS errors
- Ensure browser audio is not muted

### Issue: Audio plays but stops immediately
**Possible causes**:
- Browser autoplay policy blocking
- Check if other audio is playing
- Try user-initiated click (not programmatic)

## 📝 Notes

- TTS uses OpenAI's `tts-1` model by default
- Default voice is "alloy"
- Audio is cached per message to avoid redundant API calls
- Object URLs are properly cleaned up to prevent memory leaks
- AbortController allows cancellation of in-flight requests
- Max text length is 5000 characters (configurable)



