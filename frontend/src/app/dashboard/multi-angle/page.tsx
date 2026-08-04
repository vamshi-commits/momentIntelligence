'use client';

import React, { useState } from 'react';
import { Video, Camera, Upload, Sparkles, CheckCircle, ArrowRight, Layers, Gauge } from 'lucide-react';
import { videoApi } from '@/lib/api';
import { useRouter } from 'next/navigation';

const MOVEMENT_PROFILES = [
  { id: 'CRICKET', name: 'Cricket Batting & Bowling', desc: 'Stance, head alignment, front knee flex & swing plane', icon: '🏏' },
  { id: 'FITNESS_SQUAT', name: 'Gym & Heavy Squats', desc: 'Hip crease depth, knee valgus & spinal neutrality', icon: '🏋️' },
  { id: 'PHYSIOTHERAPY', name: 'Physiotherapy & ACL Rehab', desc: 'Limb asymmetry, gait symmetry & joint RoM', icon: '🏥' },
  { id: 'GENERAL', name: 'General Human Posture', desc: 'Core stability, balance, mobility & postural sway', icon: '🏃' },
];

export default function MultiAnglePage() {
  const router = useRouter();
  const [frontFile, setFrontFile] = useState<File | null>(null);
  const [sideFile, setSideFile] = useState<File | null>(null);
  const [selectedProfile, setSelectedProfile] = useState<string>('CRICKET');
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleUpload = async () => {
    if (!frontFile || !sideFile) {
      setError('Please select both Front View and Side View video streams.');
      return;
    }

    setUploading(true);
    setError(null);

    try {
      const res = await videoApi.uploadMultiAngleVideos(frontFile, sideFile, selectedProfile);
      // Navigate to compare side-by-side route with both video IDs
      router.push(`/dashboard/compare?videoA=${res.front_video_id}&videoB=${res.side_video_id}`);
    } catch (err: any) {
      console.error('Multi-angle upload error:', err);
      setError(err.response?.data?.detail || 'Failed to upload multi-angle video streams.');
      setUploading(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto space-y-8 py-6">
      {/* Header Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-800/80 pb-6">
        <div>
          <div className="flex items-center space-x-2 text-cyan-400 text-xs font-bold uppercase tracking-wider mb-1">
            <Layers className="w-4 h-4" />
            <span>Stereoscopic 3D Dual-Camera Fusion</span>
          </div>
          <h1 className="text-3xl font-extrabold text-white">Multi-Angle Stream Fusion</h1>
          <p className="text-slate-400 text-sm mt-1">
            Upload Front + Side camera angles to compute true 3D spatial kinematics $(X, Y, Z)$
          </p>
        </div>

        <div className="flex items-center space-x-2 bg-slate-900 border border-slate-800 p-3 rounded-2xl">
          <Camera className="w-5 h-5 text-emerald-400 animate-pulse" />
          <span className="text-xs font-semibold text-slate-300">Dual-Stream Auto-Sync Ready</span>
        </div>
      </div>

      {error && (
        <div className="bg-rose-500/10 border border-rose-500/30 text-rose-400 p-4 rounded-2xl text-xs font-semibold">
          ⚠️ {error}
        </div>
      )}

      {/* Select Movement Profile */}
      <div className="space-y-3">
        <label className="text-xs font-bold uppercase tracking-wider text-slate-400">
          1. Select Biomechanical Profile
        </label>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {MOVEMENT_PROFILES.map((prof) => (
            <div
              key={prof.id}
              onClick={() => setSelectedProfile(prof.id)}
              className={`p-4 rounded-2xl border cursor-pointer transition-all ${
                selectedProfile === prof.id
                  ? 'bg-cyan-500/10 border-cyan-500/50 shadow-lg shadow-cyan-500/10'
                  : 'bg-slate-900/60 border-slate-800 hover:border-slate-700'
              }`}
            >
              <div className="text-2xl mb-2">{prof.icon}</div>
              <h4 className="font-bold text-white text-sm">{prof.name}</h4>
              <p className="text-xs text-slate-400 mt-1 leading-relaxed">{prof.desc}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Dual Video Dropzone Grid */}
      <div className="space-y-3">
        <label className="text-xs font-bold uppercase tracking-wider text-slate-400">
          2. Upload Dual Camera Stream Videos
        </label>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Front View Dropzone */}
          <div className="glass-card p-6 rounded-3xl border border-slate-800 space-y-4 flex flex-col items-center justify-center text-center relative overflow-hidden">
            <div className="p-3 bg-cyan-500/10 text-cyan-400 rounded-2xl border border-cyan-500/30">
              <Camera className="w-8 h-8" />
            </div>
            <div>
              <h3 className="font-bold text-white text-base">Camera A: Front View</h3>
              <p className="text-xs text-slate-400 mt-0.5">Captures X-axis width & Y-axis height</p>
            </div>

            {frontFile ? (
              <div className="bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 px-4 py-2 rounded-xl text-xs font-bold flex items-center space-x-2">
                <CheckCircle className="w-4 h-4" />
                <span className="truncate max-w-xs">{frontFile.name}</span>
              </div>
            ) : (
              <label className="bg-slate-900 hover:bg-slate-800 text-slate-300 border border-slate-800 px-5 py-2.5 rounded-xl text-xs font-bold cursor-pointer transition-all">
                Select Front Video
                <input
                  type="file"
                  accept="video/*"
                  className="hidden"
                  onChange={(e) => e.target.files?.[0] && setFrontFile(e.target.files[0])}
                />
              </label>
            )}
          </div>

          {/* Side View Dropzone */}
          <div className="glass-card p-6 rounded-3xl border border-slate-800 space-y-4 flex flex-col items-center justify-center text-center relative overflow-hidden">
            <div className="p-3 bg-emerald-500/10 text-emerald-400 rounded-2xl border border-emerald-500/30">
              <Video className="w-8 h-8" />
            </div>
            <div>
              <h3 className="font-bold text-white text-base">Camera B: Side View</h3>
              <p className="text-xs text-slate-400 mt-0.5">Captures Z-axis spatial depth & Y-axis height</p>
            </div>

            {sideFile ? (
              <div className="bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 px-4 py-2 rounded-xl text-xs font-bold flex items-center space-x-2">
                <CheckCircle className="w-4 h-4" />
                <span className="truncate max-w-xs">{sideFile.name}</span>
              </div>
            ) : (
              <label className="bg-slate-900 hover:bg-slate-800 text-slate-300 border border-slate-800 px-5 py-2.5 rounded-xl text-xs font-bold cursor-pointer transition-all">
                Select Side Video
                <input
                  type="file"
                  accept="video/*"
                  className="hidden"
                  onChange={(e) => e.target.files?.[0] && setSideFile(e.target.files[0])}
                />
              </label>
            )}
          </div>
        </div>
      </div>

      {/* Action Button */}
      <div className="pt-4 flex justify-end">
        <button
          onClick={handleUpload}
          disabled={!frontFile || !sideFile || uploading}
          className="bg-gradient-to-r from-cyan-500 to-teal-600 hover:from-cyan-600 hover:to-teal-700 text-white px-8 py-3.5 rounded-2xl text-sm font-bold shadow-xl shadow-cyan-500/20 disabled:opacity-50 transition-all flex items-center space-x-2"
        >
          {uploading ? (
            <>
              <Sparkles className="w-4 h-4 animate-spin" />
              <span>Processing Stereoscopic Fusion...</span>
            </>
          ) : (
            <>
              <span>Launch 3D Multi-Angle Fusion</span>
              <ArrowRight className="w-4 h-4" />
            </>
          )}
        </button>
      </div>
    </div>
  );
}
