import { useState, useRef, useEffect, useCallback } from 'react';
import { api } from '../utils/api';
import toast from 'react-hot-toast';

type TTSStatus = 'idle' | 'loading' | 'playing' | 'error';

interface TTSCache {
  [key: string]: string; // object URL
}

export const useTTSPlayer = () => {
  const [currentMessageId, setCurrentMessageId] = useState<string | null>(null);
  const [status, setStatus] = useState<TTSStatus>('idle');
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const abortControllerRef = useRef<AbortController | null>(null);
  const cacheRef = useRef<TTSCache>({});
  const objectUrlsRef = useRef<Set<string>>(new Set());

  // Cleanup function for object URLs
  const cleanupObjectUrl = useCallback((url: string) => {
    if (objectUrlsRef.current.has(url)) {
      URL.revokeObjectURL(url);
      objectUrlsRef.current.delete(url);
    }
  }, []);

  // Cleanup all resources on unmount
  useEffect(() => {
    return () => {
      // Stop and cleanup audio
      if (audioRef.current) {
        audioRef.current.pause();
        audioRef.current.src = '';
      }

      // Abort any in-flight requests
      if (abortControllerRef.current) {
        abortControllerRef.current.abort();
      }

      // Revoke all object URLs
      objectUrlsRef.current.forEach(url => {
        URL.revokeObjectURL(url);
      });
      objectUrlsRef.current.clear();
    };
  }, []);

  // Generate cache key
  const getCacheKey = useCallback((text: string, voice: string = 'alloy', speed: number = 1.0, format: string = 'mp3'): string => {
    // Simple hash for cache key
    const combined = `${text}|${voice}|${speed}|${format}`;
    return btoa(combined.substring(0, 100)); // Use base64 of first 100 chars as key
  }, []);

  // Stop current playback
  const stop = useCallback(() => {
    if (audioRef.current) {
      audioRef.current.pause();
      audioRef.current.currentTime = 0;
    }

    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
    }

    setCurrentMessageId(null);
    setStatus('idle');
  }, []);

  // Play TTS for a message
  const play = useCallback(async (
    messageId: string,
    text: string,
    options?: {
      voice?: 'alloy' | 'echo' | 'fable' | 'onyx' | 'nova' | 'shimmer';
      speed?: number;
      format?: 'mp3' | 'wav';
    }
  ) => {
    const voice = options?.voice || 'alloy';
    const speed = options?.speed || 1.0;
    const format = options?.format || 'mp3';

    // If already playing this message, stop it
    if (currentMessageId === messageId && status === 'playing') {
      stop();
      return;
    }

    // Stop any existing playback
    stop();

    // Start new playback
    setCurrentMessageId(messageId);
    setStatus('loading');

    try {
      const cacheKey = getCacheKey(text, voice, speed, format);
      let audioUrl: string;

      // Check cache first
      if (cacheRef.current[cacheKey]) {
        audioUrl = cacheRef.current[cacheKey];
        console.log('🔊 Using cached TTS audio');
      } else {
        // Create abort controller for this request
        const abortController = new AbortController();
        abortControllerRef.current = abortController;

        // Fetch audio from API
        const blob = await api.textToSpeech(text, { voice, speed, format }, abortController.signal);

        // Check if aborted
        if (abortController.signal.aborted) {
          return;
        }

        // Create object URL
        audioUrl = URL.createObjectURL(blob);
        objectUrlsRef.current.add(audioUrl);
        
        // Cache it
        cacheRef.current[cacheKey] = audioUrl;
      }

      // Create or reuse audio element
      if (!audioRef.current) {
        audioRef.current = new Audio();
      }

      const audio = audioRef.current;
      audio.src = audioUrl;

      // Set up event listeners
      audio.onended = () => {
        setCurrentMessageId(null);
        setStatus('idle');
      };

      audio.onerror = (e) => {
        console.error('Audio playback error:', e);
        setStatus('error');
        toast.error('Failed to play audio');
        setCurrentMessageId(null);
      };

      audio.onplay = () => {
        setStatus('playing');
      };

      // Play audio
      await audio.play();

    } catch (error: any) {
      // Check if it was aborted
      if (error.name === 'AbortError' || abortControllerRef.current?.signal.aborted) {
        setStatus('idle');
        setCurrentMessageId(null);
        return;
      }

      console.error('TTS error:', error);
      setStatus('error');
      setCurrentMessageId(null);
      
      const errorMessage = error.message || 'Failed to generate speech';
      toast.error(errorMessage);
    } finally {
      abortControllerRef.current = null;
    }
  }, [currentMessageId, status, stop, getCacheKey]);

  // Check if a specific message is playing
  const isPlaying = useCallback((messageId: string): boolean => {
    return currentMessageId === messageId && status === 'playing';
  }, [currentMessageId, status]);

  // Check if a specific message is loading
  const isLoading = useCallback((messageId: string): boolean => {
    return currentMessageId === messageId && status === 'loading';
  }, [currentMessageId, status]);

  return {
    play,
    stop,
    isPlaying,
    isLoading,
    currentMessageId,
    status,
  };
};



