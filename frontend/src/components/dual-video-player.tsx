'use client';

import React, { useRef, useState, useEffect } from 'react';
import { Play, Pause, RotateCcw, ShieldCheck, Activity, Scale, Zap } from 'lucide-react';
import { AnalysisReportResponse } from '@/types';

interface DualVideoPlayerProps {
  videoA: {
    title: string;
    videoUrl: string;
    scores?: {
      stability_score: number;
      balance_score: number;
      symmetry_score: number;
      mobility_score: number;
      overall_score: number;
    };
  };
  videoB: {
    title: string;
    videoUrl: string;
    scores?: {
      stability_score: number;
      balance_score: number;
      symmetry_score: number;
      mobility_score: number;
      overall_score: number;
    };
  };
}

export default function DualVideoPlayer({ videoA, videoB }: DualVideoPlayerProps) {
  const playerA = useRef<HTMLVideoElement>(null);
  const playerB = useRef<HTMLVideoElement>(null);

  const [isPlaying, setIsPlaying] = useState(false);
  const [progress, setProgress] = useState(0);
  const [duration, setDuration] = useState(0);
  const [speed, setSpeed] = useState<number>(1.0);

  // Synchronize Play/Pause
  const togglePlay = () => {
    if (!playerA.current || !playerB.current) return;

    if (isPlaying) {
      playerA.current.pause();
      playerB.current.pause();
      setIsPlaying(false);
    } else {
      playerA.current.play();
      playerB.current.play();
      setIsPlaying(true);
    }
  };

  // Synchronize Seek
  const handleSeek = (e: React.ChangeEvent<HTMLInputElement>) => {
    const seekTime = parseFloat(e.target.value);
    if (playerA.current) playerA.current.currentTime = seekTime;
    if (playerB.current) playerB.current.currentTime = seekTime;
    setProgress(seekTime);
  };

  // Synchronize Speed
  const handleSpeedChange = (newSpeed: number) => {
    setSpeed(newSpeed);
    if (playerA.current) playerA.current.playbackRate = newSpeed;
    if (playerB.current) playerB.current.playbackRate = newSpeed;
  };

  // Reset to start
  const handleRestart = () => {
    if (playerA.current) playerA.current.currentTime = 0;
    if (playerB.current) playerB.current.currentTime = 0;
    setProgress(0);
  };

  // Time update listener
  useEffect(() => {
    const vidA = playerA.current;
    if (!vidA) return;

    const onTimeUpdate = () => {
      setProgress(vidA.currentTime);
      if (vidA.duration && !duration) {
        setDuration(vidA.duration);
      }
    };

    vidA.addEventListener('timeupdate', onTimeUpdate);
    return () => vidA.removeEventListener('timeupdate', onTimeUpdate);
  }, [duration]);

  return (
    <div className="space-y-6">
      {/* Side-by-Side Dual Video Viewport */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Video A Container */}
        <div className="glass-card p-4 rounded-3xl space-y-3 border border-slate-800">
          <div className="flex items-center justify-between px-2">
            <h4 className="text-sm font-bold text-white flex items-center space-x-2">
              <span className="w-2.5 h-2.5 rounded-full bg-emerald-400" />
              <span>{videoA.title}</span>
            </h4>
            {videoA.scores && (
              <span className="bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 text-xs font-bold px-3 py-1 rounded-full">
                Score: {videoA.scores.overall_score}/100
              </span>
            )}
          </div>
          <div className="relative aspect-video rounded-2xl overflow-hidden bg-black border border-slate-800/80">
            <video
              ref={playerA}
              src={videoA.videoUrl}
              className="w-full h-full object-contain"
              playsInline
            />
          </div>
        </div>

        {/* Video B Container */}
        <div className="glass-card p-4 rounded-3xl space-y-3 border border-slate-800">
          <div className="flex items-center justify-between px-2">
            <h4 className="text-sm font-bold text-white flex items-center space-x-2">
              <span className="w-2.5 h-2.5 rounded-full bg-cyan-400" />
              <span>{videoB.title}</span>
            </h4>
            {videoB.scores && (
              <span className="bg-cyan-500/20 text-cyan-300 border border-cyan-500/30 text-xs font-bold px-3 py-1 rounded-full">
                Score: {videoB.scores.overall_score}/100
              </span>
            )}
          </div>
          <div className="relative aspect-video rounded-2xl overflow-hidden bg-black border border-slate-800/80">
            <video
              ref={playerB}
              src={videoB.videoUrl}
              className="w-full h-full object-contain"
              playsInline
            />
          </div>
        </div>
      </div>

      {/* Synchronized Control Bar */}
      <div className="glass-card p-5 rounded-3xl space-y-4 border border-slate-800 bg-slate-900/90">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <button
              onClick={togglePlay}
              className="p-3 rounded-2xl bg-emerald-500 hover:bg-emerald-400 text-white font-bold transition-all shadow-lg shadow-emerald-500/20"
            >
              {isPlaying ? <Pause className="w-5 h-5" /> : <Play className="w-5 h-5 fill-white" />}
            </button>
            <button
              onClick={handleRestart}
              className="p-3 rounded-2xl bg-slate-800 hover:bg-slate-700 text-slate-300 transition-all border border-slate-700"
            >
              <RotateCcw className="w-5 h-5" />
            </button>
            <span className="text-xs font-mono text-slate-400">
              {progress.toFixed(2)}s / {duration ? duration.toFixed(2) : '0.00'}s
            </span>
          </div>

          {/* Speed Selector Buttons */}
          <div className="flex items-center space-x-1.5 bg-slate-950 p-1.5 rounded-xl border border-slate-800">
            {[0.25, 0.5, 1.0].map((s) => (
              <button
                key={s}
                onClick={() => handleSpeedChange(s)}
                className={`px-3 py-1 rounded-lg text-xs font-bold transition-all ${
                  speed === s
                    ? 'bg-emerald-500 text-white shadow-md'
                    : 'text-slate-400 hover:text-white'
                }`}
              >
                {s === 1.0 ? '1.0x (Normal)' : `${s}x (Slow-Mo)`}
              </button>
            ))}
          </div>
        </div>

        {/* Timeline Scrub Bar */}
        <input
          type="range"
          min={0}
          max={duration || 100}
          step={0.05}
          value={progress}
          onChange={handleSeek}
          className="w-full accent-emerald-400 h-2 bg-slate-800 rounded-lg cursor-pointer"
        />
      </div>

      {/* Metric Delta Comparison Card */}
      {videoA.scores && videoB.scores && (
        <div className="glass-card p-6 rounded-3xl space-y-4 border border-slate-800">
          <h3 className="text-base font-bold text-white flex items-center space-x-2">
            <Activity className="w-5 h-5 text-emerald-400" />
            <span>Kinematic Score Delta Comparison</span>
          </h3>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            <div className="bg-slate-950 p-4 rounded-2xl border border-slate-800 space-y-1">
              <span className="text-xs text-slate-400 font-semibold">Stability Delta</span>
              <div className="text-lg font-bold text-white flex items-center justify-between">
                <span>{videoA.scores.stability_score} vs {videoB.scores.stability_score}</span>
                <span className={videoB.scores.stability_score >= videoA.scores.stability_score ? 'text-emerald-400' : 'text-rose-400'}>
                  {(videoB.scores.stability_score - videoA.scores.stability_score).toFixed(1)}
                </span>
              </div>
            </div>

            <div className="bg-slate-950 p-4 rounded-2xl border border-slate-800 space-y-1">
              <span className="text-xs text-slate-400 font-semibold">Balance Delta</span>
              <div className="text-lg font-bold text-white flex items-center justify-between">
                <span>{videoA.scores.balance_score} vs {videoB.scores.balance_score}</span>
                <span className={videoB.scores.balance_score >= videoA.scores.balance_score ? 'text-emerald-400' : 'text-rose-400'}>
                  {(videoB.scores.balance_score - videoA.scores.balance_score).toFixed(1)}
                </span>
              </div>
            </div>

            <div className="bg-slate-950 p-4 rounded-2xl border border-slate-800 space-y-1">
              <span className="text-xs text-slate-400 font-semibold">Symmetry Delta</span>
              <div className="text-lg font-bold text-white flex items-center justify-between">
                <span>{videoA.scores.symmetry_score} vs {videoB.scores.symmetry_score}</span>
                <span className={videoB.scores.symmetry_score >= videoA.scores.symmetry_score ? 'text-emerald-400' : 'text-rose-400'}>
                  {(videoB.scores.symmetry_score - videoA.scores.symmetry_score).toFixed(1)}
                </span>
              </div>
            </div>

            <div className="bg-slate-950 p-4 rounded-2xl border border-slate-800 space-y-1">
              <span className="text-xs text-slate-400 font-semibold">Mobility Delta</span>
              <div className="text-lg font-bold text-white flex items-center justify-between">
                <span>{videoA.scores.mobility_score} vs {videoB.scores.mobility_score}</span>
                <span className={videoB.scores.mobility_score >= videoA.scores.mobility_score ? 'text-emerald-400' : 'text-rose-400'}>
                  {(videoB.scores.mobility_score - videoA.scores.mobility_score).toFixed(1)}
                </span>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
