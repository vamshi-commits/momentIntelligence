'use client';

import React, { useState } from 'react';
import { Eye, Video as VideoIcon, Play, Pause, Maximize } from 'lucide-react';

interface VideoOverlayPlayerProps {
  originalVideoUrl: string;
  overlayVideoUrl?: string;
  title: string;
}

export default function VideoOverlayPlayer({
  originalVideoUrl,
  overlayVideoUrl,
  title,
}: VideoOverlayPlayerProps) {
  const [activeTab, setActiveTab] = useState<'overlay' | 'original'>(
    overlayVideoUrl ? 'overlay' : 'original'
  );
  const [isPlaying, setIsPlaying] = useState(false);
  const videoRef = React.useRef<HTMLVideoElement>(null);

  const currentVideoUrl =
    activeTab === 'overlay' && overlayVideoUrl ? overlayVideoUrl : originalVideoUrl;

  const togglePlay = () => {
    if (videoRef.current) {
      if (isPlaying) {
        videoRef.current.pause();
      } else {
        videoRef.current.play();
      }
      setIsPlaying(!isPlaying);
    }
  };

  const handleFullscreen = () => {
    if (videoRef.current) {
      videoRef.current.requestFullscreen();
    }
  };

  return (
    <div className="glass-card rounded-2xl overflow-hidden flex flex-col">
      {/* Header Tabs */}
      <div className="flex items-center justify-between px-6 py-4 border-b border-border/40 bg-slate-900/60">
        <div className="flex items-center space-x-2">
          <VideoIcon className="w-5 h-5 text-emerald-400" />
          <h3 className="font-bold text-white text-sm sm:text-base truncate max-w-xs">{title}</h3>
        </div>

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

      {/* Video Container */}
      <div className="relative bg-slate-950 aspect-video flex items-center justify-center group overflow-hidden">
        <video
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
      </div>
    </div>
  );
}
