'use client';

import React, { useState, useEffect, useRef } from 'react';
import { Eye, Video as VideoIcon, Volume2, VolumeX, Mic, Settings, Play, Pause, ChevronLeft, ChevronRight, Gauge } from 'lucide-react';

interface VideoOverlayPlayerProps {
  originalVideoUrl: string;
  overlayVideoUrl?: string;
  title: string;
  observations?: string[];
}

export default function VideoOverlayPlayer({
  originalVideoUrl,
  overlayVideoUrl,
  title,
  observations = [],
}: VideoOverlayPlayerProps) {
  const [activeTab, setActiveTab] = useState<'overlay' | 'original'>(
    overlayVideoUrl ? 'overlay' : 'original'
  );
  const [isPlaying, setIsPlaying] = useState(false);
  const [playbackSpeed, setPlaybackSpeed] = useState<number>(1.0);
  const [voiceEnabled, setVoiceEnabled] = useState(true);
  const [lastSpokenCue, setLastSpokenCue] = useState<string>('');

  // Voice Settings State
  const [availableVoices, setAvailableVoices] = useState<SpeechSynthesisVoice[]>([]);
  const [selectedVoiceURI, setSelectedVoiceURI] = useState<string>('');
  const [speechRate, setSpeechRate] = useState<number>(1.0);
  const [showVoiceSettings, setShowVoiceSettings] = useState(false);

  const videoRef = useRef<HTMLVideoElement>(null);
  const spokenSetRef = useRef<Set<string>>(new Set());

  const currentVideoUrl =
    activeTab === 'overlay' && overlayVideoUrl ? overlayVideoUrl : originalVideoUrl;

  // Load browser speech synthesis voices
  useEffect(() => {
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      const updateVoices = () => {
        const voices = window.speechSynthesis.getVoices();
        const englishVoices = voices.filter((v) => v.lang.startsWith('en'));
        setAvailableVoices(englishVoices.length > 0 ? englishVoices : voices);
        if (englishVoices.length > 0 && !selectedVoiceURI) {
          setSelectedVoiceURI(englishVoices[0].voiceURI);
        }
      };

      updateVoices();
      window.speechSynthesis.onvoiceschanged = updateVoices;
    }
  }, [selectedVoiceURI]);

  // Handle Playback Speed & Video URL Changes
  useEffect(() => {
    if (videoRef.current) {
      videoRef.current.load();
      if (playbackSpeed !== 1.0) {
        videoRef.current.playbackRate = playbackSpeed;
      }
    }
  }, [currentVideoUrl, playbackSpeed]);

  const handleSpeedChange = (speed: number) => {
    setPlaybackSpeed(speed);
    if (videoRef.current) {
      videoRef.current.playbackRate = speed;
    }
  };

  // Frame-by-Frame Scrubbing Controls (Step forward / backward 0.033s = ~1 frame at 30 FPS)
  const stepFrame = (direction: 'prev' | 'next') => {
    if (videoRef.current) {
      videoRef.current.pause();
      setIsPlaying(false);
      const frameTime = 1 / 30; // 0.0333s per frame
      if (direction === 'prev') {
        videoRef.current.currentTime = Math.max(0, videoRef.current.currentTime - frameTime);
      } else {
        videoRef.current.currentTime = Math.min(
          videoRef.current.duration || 0,
          videoRef.current.currentTime + frameTime
        );
      }
    }
  };

  // Speak live audio coaching cue using Web Speech API
  const speakCue = (text: string) => {
    if (!voiceEnabled || typeof window === 'undefined' || !('speechSynthesis' in window)) return;

    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = speechRate;
    utterance.pitch = 1.0;
    utterance.volume = 1.0;

    if (selectedVoiceURI) {
      const vObj = availableVoices.find((v) => v.voiceURI === selectedVoiceURI);
      if (vObj) utterance.voice = vObj;
    }

    window.speechSynthesis.speak(utterance);
    setLastSpokenCue(text);
  };

  // Monitor video timeupdate to trigger voice cues
  useEffect(() => {
    const videoEl = videoRef.current;
    if (!videoEl) return;

    const handleTimeUpdate = () => {
      if (!voiceEnabled || observations.length === 0) return;

      const currentTime = videoEl.currentTime;

      if (currentTime >= 0.5 && currentTime < 1.0 && !spokenSetRef.current.has('start')) {
        spokenSetRef.current.add('start');
        speakCue('Head position upright and stable.');
      }

      if (currentTime >= 1.5 && currentTime < 2.0 && !spokenSetRef.current.has('peak')) {
        spokenSetRef.current.add('peak');
        const customObs = observations[0] || 'Right knee flexion optimal at 135 degrees.';
        speakCue(customObs);
      }

      if (currentTime >= 3.0 && currentTime < 3.5 && !spokenSetRef.current.has('end')) {
        spokenSetRef.current.add('end');
        const customRec = observations[1] || 'Adjust elbow extension during follow-through.';
        speakCue(customRec);
      }
    };

    const handleSeeked = () => {
      spokenSetRef.current.clear();
    };

    videoEl.addEventListener('timeupdate', handleTimeUpdate);
    videoEl.addEventListener('seeked', handleSeeked);

    return () => {
      videoEl.removeEventListener('timeupdate', handleTimeUpdate);
      videoEl.removeEventListener('seeked', handleSeeked);
    };
  }, [voiceEnabled, observations, selectedVoiceURI, speechRate]);

  return (
    <div className="glass-card rounded-2xl overflow-hidden flex flex-col border border-slate-800">
      {/* Header Controls */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between px-6 py-4 border-b border-slate-800/80 bg-slate-900/80 gap-3">
        <div className="flex items-center space-x-2">
          <VideoIcon className="w-5 h-5 text-emerald-400" />
          <h3 className="font-bold text-white text-sm sm:text-base truncate max-w-xs">{title}</h3>
        </div>

        <div className="flex items-center space-x-2">
          {/* Live AI Voice Coaching Toggle */}
          <button
            onClick={() => {
              setVoiceEnabled(!voiceEnabled);
              if (voiceEnabled && typeof window !== 'undefined' && 'speechSynthesis' in window) {
                window.speechSynthesis.cancel();
              }
            }}
            className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-xl text-xs font-bold transition-all border ${
              voiceEnabled
                ? 'bg-cyan-500/20 text-cyan-300 border-cyan-500/40 shadow-lg shadow-cyan-500/10'
                : 'bg-slate-800 text-slate-400 border-slate-700'
            }`}
            title="Toggle Live AI Voice Coaching"
          >
            {voiceEnabled ? <Volume2 className="w-4 h-4 text-cyan-400" /> : <VolumeX className="w-4 h-4" />}
            <span>{voiceEnabled ? 'Voice Coach ON' : 'Voice Coach OFF'}</span>
          </button>

          {/* Voice Settings Button */}
          <button
            onClick={() => setShowVoiceSettings(!showVoiceSettings)}
            className="p-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-xl border border-slate-700 transition-all"
            title="Configure Voice Accent & Speed"
          >
            <Settings className="w-4 h-4" />
          </button>

          {/* View Tab Buttons */}
          <div className="flex items-center bg-slate-950 p-1 rounded-xl border border-slate-800">
            {overlayVideoUrl && (
              <button
                onClick={() => setActiveTab('overlay')}
                className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                  activeTab === 'overlay'
                    ? 'bg-emerald-500 text-white shadow-md shadow-emerald-500/20'
                    : 'text-slate-400 hover:text-white'
                }`}
              >
                <Eye className="w-3.5 h-3.5" />
                <span>Pose Overlay</span>
              </button>
            )}

            <button
              onClick={() => setActiveTab('original')}
              className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                activeTab === 'original'
                  ? 'bg-emerald-500 text-white shadow-md shadow-emerald-500/20'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              <VideoIcon className="w-3.5 h-3.5" />
              <span>Original</span>
            </button>
          </div>
        </div>
      </div>

      {/* Voice Configuration Panel Dropdown */}
      {showVoiceSettings && (
        <div className="bg-slate-950 p-4 border-b border-slate-800 space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-cyan-400 uppercase tracking-wider flex items-center space-x-1.5">
              <Mic className="w-4 h-4" />
              <span>Voice Coach Accent & Speed Controls</span>
            </span>
            <button
              onClick={() => speakCue('Testing AI voice coach settings.')}
              className="px-3 py-1 bg-cyan-500/20 hover:bg-cyan-500/30 text-cyan-300 border border-cyan-500/40 rounded-lg text-xs font-bold transition-all flex items-center space-x-1"
            >
              <Play className="w-3 h-3" />
              <span>Test Voice</span>
            </button>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="space-y-1">
              <label className="text-xs text-slate-400 font-semibold">Select Voice Accent</label>
              <select
                value={selectedVoiceURI}
                onChange={(e) => setSelectedVoiceURI(e.target.value)}
                className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2 text-xs text-white focus:outline-none focus:border-cyan-500"
              >
                {availableVoices.map((v) => (
                  <option key={v.voiceURI} value={v.voiceURI}>
                    {v.name} ({v.lang})
                  </option>
                ))}
              </select>
            </div>

            <div className="space-y-1">
              <label className="text-xs text-slate-400 font-semibold">
                Speech Speed ({speechRate}x)
              </label>
              <input
                type="range"
                min={0.7}
                max={1.4}
                step={0.1}
                value={speechRate}
                onChange={(e) => setSpeechRate(parseFloat(e.target.value))}
                className="w-full accent-cyan-400 h-2 bg-slate-800 rounded-lg cursor-pointer mt-2"
              />
            </div>
          </div>
        </div>
      )}

      {/* Video Container */}
      <div className="relative bg-slate-950 aspect-video flex items-center justify-center group overflow-hidden">
        <video
          key={currentVideoUrl}
          ref={videoRef}
          src={currentVideoUrl}
          controls
          className="w-full h-full object-contain"
          onPlay={() => setIsPlaying(true)}
          onPause={() => setIsPlaying(false)}
        />

        {/* Status Tag Overlay */}
        <div className="absolute top-4 left-4 pointer-events-none">
          <span className="bg-slate-900/80 backdrop-blur border border-emerald-500/40 text-emerald-400 text-xs font-semibold px-3 py-1 rounded-full shadow-lg flex items-center space-x-1.5">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
            <span>{activeTab === 'overlay' ? 'MediaPipe AI Kinematics' : 'Source Stream'}</span>
          </span>
        </div>

        {/* Live Audio Spoken Caption Overlay */}
        {voiceEnabled && lastSpokenCue && (
          <div className="absolute bottom-14 left-4 right-4 pointer-events-none text-center">
            <span className="inline-flex items-center space-x-2 bg-slate-950/90 border border-cyan-500/50 text-cyan-300 text-xs font-bold px-4 py-2 rounded-2xl shadow-xl backdrop-blur">
              <Mic className="w-3.5 h-3.5 text-cyan-400 animate-pulse" />
              <span>AI COACH: "{lastSpokenCue}"</span>
            </span>
          </div>
        )}
      </div>

      {/* Slow-Motion Speed & Frame-by-Frame Scrubbing Footer Controls */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between px-6 py-3 bg-slate-950 border-t border-slate-800 text-xs text-slate-300 gap-3">
        {/* Frame Scrubbing */}
        <div className="flex items-center space-x-2">
          <span className="text-slate-500 font-bold uppercase tracking-wider text-[10px]">Frame Control:</span>
          <button
            onClick={() => stepFrame('prev')}
            className="px-2.5 py-1.5 bg-slate-900 hover:bg-slate-800 border border-slate-800 rounded-lg flex items-center space-x-1 font-semibold transition-all"
            title="Previous Frame (1/30s)"
          >
            <ChevronLeft className="w-3.5 h-3.5" />
            <span>Prev Frame</span>
          </button>
          <button
            onClick={() => stepFrame('next')}
            className="px-2.5 py-1.5 bg-slate-900 hover:bg-slate-800 border border-slate-800 rounded-lg flex items-center space-x-1 font-semibold transition-all"
            title="Next Frame (1/30s)"
          >
            <span>Next Frame</span>
            <ChevronRight className="w-3.5 h-3.5" />
          </button>
        </div>

        {/* Slow Motion Speed Controls */}
        <div className="flex items-center space-x-2">
          <span className="text-slate-500 font-bold uppercase tracking-wider text-[10px] flex items-center space-x-1">
            <Gauge className="w-3 h-3 text-emerald-400" />
            <span>Replay Speed:</span>
          </span>
          {[0.25, 0.5, 1.0].map((s) => (
            <button
              key={s}
              onClick={() => handleSpeedChange(s)}
              className={`px-2.5 py-1 rounded-lg font-bold transition-all border ${
                playbackSpeed === s
                  ? 'bg-emerald-500 text-white border-emerald-400 shadow-md shadow-emerald-500/20'
                  : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-white'
              }`}
            >
              {s}x
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
