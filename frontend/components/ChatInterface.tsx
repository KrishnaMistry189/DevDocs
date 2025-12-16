'use client';

import React, { useState, useEffect, useRef } from 'react';
import { Send, FileText, MessageSquare, ThumbsUp, ThumbsDown, Upload, Mic, MicOff, Loader2, Volume2, Square } from 'lucide-react';
import toast from 'react-hot-toast';
import { api } from '../utils/api';
import { useTTSPlayer } from '../hooks/useTTSPlayer';

interface ChatInterfaceProps {
  supabase: any;
  userId: string;
  selectedDocument: any;
  documents: any[];
}

interface Message {
  id: string;
  type: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  sources?: any[];
  responseTime?: number;
}

type VoiceStatus = 'idle' | 'recording' | 'uploading' | 'transcribing' | 'ready' | 'error';

export default function ChatInterface({ supabase, userId, selectedDocument, documents }: ChatInterfaceProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [selectedDocId, setSelectedDocId] = useState<string>('');
  const messagesEndRef = useRef<HTMLDivElement>(null);
  
  // Voice recording state
  const [isRecording, setIsRecording] = useState(false);
  const [voiceStatus, setVoiceStatus] = useState<VoiceStatus>('idle');
  const [mediaRecorder, setMediaRecorder] = useState<MediaRecorder | null>(null);
  const [audioChunks, setAudioChunks] = useState<Blob[]>([]);
  const [recordedBlob, setRecordedBlob] = useState<Blob | null>(null);
  const [isBrowserSupported, setIsBrowserSupported] = useState(true);
  const mediaStreamRef = useRef<MediaStream | null>(null);
  const abortControllerRef = useRef<AbortController | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  // TTS player hook
  const ttsPlayer = useTTSPlayer();

  useEffect(() => {
    if (selectedDocument) {
      setSelectedDocId(selectedDocument.id);
    }
  }, [selectedDocument]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Check browser support for MediaRecorder
  useEffect(() => {
    if (typeof window !== 'undefined') {
      const supported = !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia && window.MediaRecorder);
      setIsBrowserSupported(supported);
    }
  }, []);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (mediaStreamRef.current) {
        mediaStreamRef.current.getTracks().forEach(track => track.stop());
      }
      if (abortControllerRef.current) {
        abortControllerRef.current.abort();
      }
    };
  }, []);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSendMessage = async () => {
    if (!inputValue.trim() || !selectedDocId) return;



    const userMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content: inputValue,
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      const data = await api.askQuestion(inputValue, selectedDocId, userId);

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: 'assistant',
        content: data.answer,
        timestamp: new Date(),
        sources: data.sources,
        responseTime: data.response_time_ms,
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Error sending message:', error);
      toast.error('Failed to get answer. Please try again.');
      
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: 'assistant',
        content: 'Sorry, I encountered an error while processing your question. Please try again.',
      timestamp: new Date(),
      };
      
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const handleFeedback = async (messageId: string, wasHelpful: boolean) => {
    const message = messages.find(m => m.id === messageId);
    if (!message) return;

    try {
      await api.submitFeedback({
        query: message.content,
        answer: message.content,
        wasHelpful,
        docId: selectedDocId,
        userId,
      });

      toast.success('Thank you for your feedback!');
    } catch (error) {
      console.error('Error submitting feedback:', error);
      toast.error('Failed to submit feedback');
    }
  };

  // Voice recording handlers
  const startRecording = async () => {
    try {
      setVoiceStatus('recording');
      
      // Request microphone permission
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaStreamRef.current = stream;
      
      // Determine MIME type based on browser support
      let mimeType = 'audio/webm';
      if (!MediaRecorder.isTypeSupported('audio/webm')) {
        if (MediaRecorder.isTypeSupported('audio/mp4')) {
          mimeType = 'audio/mp4';
        } else if (MediaRecorder.isTypeSupported('audio/ogg')) {
          mimeType = 'audio/ogg';
        } else {
          mimeType = ''; // Use browser default
        }
      }
      
      const recorder = new MediaRecorder(stream, {
        mimeType: mimeType || undefined
      });
      
      const chunks: Blob[] = [];
      
      recorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          chunks.push(event.data);
        }
      };
      
      recorder.onstop = () => {
        const blob = new Blob(chunks, { type: mimeType || 'audio/webm' });
        setRecordedBlob(blob);
        setAudioChunks([]);
        
        // Stop all tracks
        if (mediaStreamRef.current) {
          mediaStreamRef.current.getTracks().forEach(track => track.stop());
          mediaStreamRef.current = null;
        }
        
        // Automatically transcribe
        transcribeAudioBlob(blob);
      };
      
      recorder.onerror = (event) => {
        console.error('MediaRecorder error:', event);
        setVoiceStatus('error');
        toast.error('Recording error occurred');
        stopRecording();
      };
      
      setMediaRecorder(recorder);
      setAudioChunks(chunks);
      setIsRecording(true);
      recorder.start();
      
    } catch (error: any) {
      console.error('Error starting recording:', error);
      setVoiceStatus('error');
      setIsRecording(false);
      
      if (error.name === 'NotAllowedError' || error.name === 'PermissionDeniedError') {
        toast.error('Microphone permission denied. Please allow microphone access or upload an audio file instead.');
      } else if (error.name === 'NotFoundError') {
        toast.error('No microphone found. Please upload an audio file instead.');
      } else {
        toast.error('Failed to start recording. Please try uploading an audio file instead.');
      }
    }
  };

  const stopRecording = () => {
    if (mediaRecorder && isRecording) {
      mediaRecorder.stop();
      setIsRecording(false);
    }
    
    // Stop tracks immediately
    if (mediaStreamRef.current) {
      mediaStreamRef.current.getTracks().forEach(track => track.stop());
      mediaStreamRef.current = null;
    }
  };

  const transcribeAudioBlob = async (blob: Blob) => {
    try {
      setVoiceStatus('transcribing');
      
      // Create a File from the Blob
      const file = new File([blob], `recording-${Date.now()}.webm`, { type: blob.type || 'audio/webm' });
      
      // Create AbortController for cancellation
      const abortController = new AbortController();
      abortControllerRef.current = abortController;
      
      const result = await api.transcribeAudio(file, {
        language: 'en',
        model: 'gpt-4o-transcribe'
      });
      
      // Check if request was aborted
      if (abortController.signal.aborted) {
        return;
      }
      
      // Insert transcribed text into input
      setInputValue(prev => {
        const newValue = prev ? `${prev} ${result.text}` : result.text;
        return newValue;
      });
      
      setVoiceStatus('ready');
      toast.success(`Transcribed using ${result.model}`);
      
      // Reset after a moment
      setTimeout(() => {
        setVoiceStatus('idle');
        setRecordedBlob(null);
      }, 2000);
      
    } catch (error: any) {
      // Check if request was aborted
      if (error.name === 'AbortError' || abortControllerRef.current?.signal.aborted) {
        setVoiceStatus('idle');
        return;
      }
      
      console.error('Error transcribing audio:', error);
      setVoiceStatus('error');
      
      const errorMessage = error.message || 'Failed to transcribe audio';
      toast.error(errorMessage);
      
      // Keep the recorded blob available for retry
      // User can try again by clicking record or upload
    } finally {
      abortControllerRef.current = null;
    }
  };

  const handleUploadAudio = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;
    
    // Validate file type
    const allowedTypes = ['audio/webm', 'audio/wav', 'audio/mpeg', 'audio/mp3', 'audio/mp4', 'audio/x-m4a', 'audio/ogg'];
    const fileType = file.type || '';
    const fileName = file.name.toLowerCase();
    const hasValidExtension = ['.webm', '.wav', '.mp3', '.mpeg', '.mp4', '.m4a', '.ogg'].some(ext => fileName.endsWith(ext));
    
    if (!allowedTypes.includes(fileType) && !hasValidExtension) {
      toast.error('Unsupported file type. Please use audio files (webm, wav, mp3, mp4, m4a, ogg)');
      return;
    }
    
    // Validate file size (25MB max)
    const maxSize = 25 * 1024 * 1024; // 25MB
    if (file.size > maxSize) {
      toast.error('File too large. Maximum size is 25MB');
      return;
    }
    
    if (file.size === 0) {
      toast.error('Empty file not allowed');
      return;
    }
    
    try {
      setVoiceStatus('transcribing');
      setRecordedBlob(file);
      
      // Create AbortController for cancellation
      const abortController = new AbortController();
      abortControllerRef.current = abortController;
      
      const result = await api.transcribeAudio(file, {
        language: 'en',
        model: 'gpt-4o-transcribe'
      });
      
      // Check if request was aborted
      if (abortController.signal.aborted) {
        return;
      }
      
      // Insert transcribed text into input
      setInputValue(prev => {
        const newValue = prev ? `${prev} ${result.text}` : result.text;
        return newValue;
      });
      
      setVoiceStatus('ready');
      toast.success(`Transcribed using ${result.model}`);
      
      // Reset after a moment
      setTimeout(() => {
        setVoiceStatus('idle');
        setRecordedBlob(null);
      }, 2000);
      
    } catch (error: any) {
      // Check if request was aborted
      if (error.name === 'AbortError' || abortControllerRef.current?.signal.aborted) {
        setVoiceStatus('idle');
        return;
      }
      
      console.error('Error transcribing audio:', error);
      setVoiceStatus('error');
      
      const errorMessage = error.message || 'Failed to transcribe audio';
      toast.error(errorMessage);
    } finally {
      abortControllerRef.current = null;
      // Reset file input
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    }
  };

  const cancelTranscription = () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
    }
    setVoiceStatus('idle');
    toast('Transcription cancelled');
  };

  // Handle TTS play/stop
  const handleReadAloud = (messageId: string, text: string, role: 'user' | 'assistant') => {
    ttsPlayer.play(messageId, text, { voice: 'alloy', speed: 1.0 });
  };

  if (!selectedDocument && documents.length > 0) {
    return (
      <div className="p-6">
        <div className="max-w-2xl mx-auto text-center">
          <FileText size={64} className="text-gray-400 mx-auto mb-4" />
          <h2 className="text-2xl font-bold text-gray-900 mb-2">Select a Document</h2>
          <p className="text-gray-600 mb-6">
            Choose a document from your library to start asking questions
          </p>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {documents.slice(0, 4).map((doc) => (
              <button
                key={doc.id}
                onClick={() => setSelectedDocId(doc.id)}
                className="p-4 border border-gray-200 rounded-lg hover:border-blue-300 hover:bg-blue-50 transition-colors text-left"
              >
                <div className="font-medium text-gray-900">{doc.name}</div>
                <div className="text-sm text-gray-500">{doc.type}</div>
              </button>
            ))}
          </div>
        </div>
      </div>
    );
  }

  if (documents.length === 0) {
    return (
      <div className="p-6">
        <div className="max-w-2xl mx-auto text-center">
          <Upload size={64} className="text-gray-400 mx-auto mb-4" />
          <h2 className="text-2xl font-bold text-gray-900 mb-2">No Documents Yet</h2>
          <p className="text-gray-600 mb-6">
            Upload some documents first to start asking questions
          </p>
          <button
            onClick={() => window.location.href = '/upload'}
            className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
          >
            Upload Documents
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-[calc(100vh-200px)]">
      {/* Header */}
      <div className="bg-white border-b px-6 py-4">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-xl font-semibold text-gray-900">Chat</h2>
            {selectedDocument && (
              <p className="text-sm text-gray-600">
                {selectedDocument.name} • {selectedDocument.type}
              </p>
            )}
          </div>
          <select
            value={selectedDocId}
            onChange={(e) => setSelectedDocId(e.target.value)}
            className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-gray-900 bg-white"
          >
            <option value="">Select Document</option>
            {documents.map((doc) => (
              <option key={doc.id} value={doc.id}>
                {doc.name}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-6 space-y-4">
        {messages.length === 0 ? (
          <div className="text-center text-gray-500 mt-8">
            <MessageSquare size={48} className="mx-auto mb-4 text-gray-300" />
            <p>Start asking questions about your document</p>
          </div>
        ) : (
          messages.map((message) => (
            <div
              key={message.id}
              className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-3xl rounded-lg px-4 py-3 ${
                  message.type === 'user'
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-100 text-gray-900'
                }`}
              >
                {/* Message header with read aloud button */}
                <div className="flex items-start justify-between gap-3 mb-2">
                  <div className="flex-1 whitespace-pre-wrap">{message.content}</div>
                  <button
                    onClick={() => handleReadAloud(message.id, message.content, message.type)}
                    disabled={ttsPlayer.isLoading(message.id)}
                    className={`flex-shrink-0 p-1.5 rounded transition-colors ${
                      message.type === 'user'
                        ? 'hover:bg-blue-700 disabled:opacity-50'
                        : 'hover:bg-gray-200 disabled:opacity-50'
                    }`}
                    title={
                      ttsPlayer.isPlaying(message.id)
                        ? 'Stop reading'
                        : ttsPlayer.isLoading(message.id)
                        ? 'Generating audio...'
                        : message.type === 'user'
                        ? 'Read question aloud'
                        : 'Read answer aloud'
                    }
                    aria-label={
                      message.type === 'user' ? 'Read question aloud' : 'Read answer aloud'
                    }
                  >
                    {ttsPlayer.isLoading(message.id) ? (
                      <Loader2 size={16} className="animate-spin" />
                    ) : ttsPlayer.isPlaying(message.id) ? (
                      <Square size={16} />
                    ) : (
                      <Volume2 size={16} />
                    )}
                  </button>
                </div>
                
                {message.type === 'assistant' && message.sources && message.sources.length > 0 && (
                  <div className="mt-3 pt-3 border-t border-gray-200">
                    <div className="text-sm font-medium mb-2">Sources:</div>
                    <div className="space-y-1">
                      {message.sources.slice(0, 3).map((source: any, index: number) => (
                        <div key={index} className="text-xs bg-gray-200 rounded px-2 py-1">
                          {source.content.substring(0, 100)}...
                        </div>
                      ))}
                    </div>
                  </div>
                )}
                
                {message.type === 'assistant' && (
                  <div className="flex items-center justify-between mt-3 pt-3 border-t border-gray-200">
                    <div className="flex gap-2">
                      <button
                        onClick={() => handleFeedback(message.id, true)}
                        className="p-1 hover:bg-gray-200 rounded"
                        title="Helpful"
                      >
                        <ThumbsUp size={16} />
                      </button>
                      <button
                        onClick={() => handleFeedback(message.id, false)}
                        className="p-1 hover:bg-gray-200 rounded"
                        title="Not helpful"
                      >
                        <ThumbsDown size={16} />
                      </button>
                    </div>
                    {message.responseTime && (
                      <span className="text-xs text-gray-500">
                        {message.responseTime}ms
                      </span>
                    )}
                  </div>
                )}
              </div>
            </div>
          ))
        )}
        
        {isLoading && (
          <div className="flex justify-start">
            <div className="bg-gray-100 rounded-lg px-4 py-3">
              <div className="flex items-center gap-2">
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-gray-600"></div>
                <span className="text-gray-600">Thinking...</span>
              </div>
            </div>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="bg-white border-t px-6 py-4">
        {/* Voice status indicator */}
        {(voiceStatus !== 'idle' && voiceStatus !== 'ready') && (
          <div className="mb-2 flex items-center justify-between text-sm">
            <div className="flex items-center gap-2 text-gray-600">
              {voiceStatus === 'recording' && (
                <>
                  <div className="h-2 w-2 bg-red-500 rounded-full animate-pulse"></div>
                  <span>Recording...</span>
                </>
              )}
              {voiceStatus === 'uploading' && (
                <>
                  <Loader2 size={14} className="animate-spin" />
                  <span>Uploading...</span>
                </>
              )}
              {voiceStatus === 'transcribing' && (
                <>
                  <Loader2 size={14} className="animate-spin" />
                  <span>Transcribing...</span>
                </>
              )}
              {voiceStatus === 'error' && (
                <>
                  <span className="text-red-600">Error occurred</span>
                </>
              )}
            </div>
            {(voiceStatus === 'transcribing' || voiceStatus === 'uploading') && (
              <button
                onClick={cancelTranscription}
                className="text-xs text-gray-500 hover:text-gray-700 underline"
              >
                Cancel
              </button>
            )}
          </div>
        )}
        
        <div className="flex gap-2">
          {/* Voice recording button */}
          {isBrowserSupported ? (
            <button
              onClick={isRecording ? stopRecording : startRecording}
              disabled={!selectedDocId || isLoading || voiceStatus === 'transcribing' || voiceStatus === 'uploading'}
              className={`px-4 py-3 rounded-lg transition-colors ${
                isRecording
                  ? 'bg-red-600 text-white hover:bg-red-700'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              } disabled:opacity-50 disabled:cursor-not-allowed`}
              title={isRecording ? 'Stop recording' : 'Start voice recording'}
            >
              {isRecording ? <MicOff size={20} /> : <Mic size={20} />}
            </button>
          ) : (
            <div className="relative" title="Voice recording not supported. Use upload instead.">
              <button
                disabled
                className="px-4 py-3 rounded-lg bg-gray-100 text-gray-400 cursor-not-allowed"
              >
                <Mic size={20} />
              </button>
            </div>
          )}
          
          {/* Upload audio file button */}
          <button
            onClick={() => fileInputRef.current?.click()}
            disabled={!selectedDocId || isLoading || voiceStatus === 'transcribing' || voiceStatus === 'uploading'}
            className="px-4 py-3 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            title="Upload audio file"
          >
            <Upload size={20} />
          </button>
          <input
            ref={fileInputRef}
            type="file"
            accept="audio/*"
            onChange={handleUploadAudio}
            className="hidden"
          />
          
          <div className="flex-1">
            <textarea
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Ask a question about your document..."
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none text-gray-900 bg-white placeholder-gray-500"
              rows={1}
              disabled={!selectedDocId || isLoading}
            />
          </div>
          <button
            onClick={handleSendMessage}
            disabled={!inputValue.trim() || !selectedDocId || isLoading}
            className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            <Send size={20} />
          </button>
        </div>
        
        {!isBrowserSupported && (
          <p className="mt-2 text-xs text-gray-500">
            Voice recording not supported in this browser. Please use the upload button to upload an audio file.
          </p>
        )}
      </div>
    </div>
  );
} 