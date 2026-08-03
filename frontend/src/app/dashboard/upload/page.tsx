'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import { UploadCloud, FileVideo, AlertCircle, CheckCircle, Activity, Trophy, Dumbbell, HeartPulse, HardHat } from 'lucide-react';
import { videoApi } from '@/lib/api';

const PROFILES = [
  {
    id: 'GENERAL',
    title: 'General Human Movement',
    description: 'Postural balance, stability & joint range of motion',
    icon: Activity,
    color: 'text-emerald-400 border-emerald-500/30 bg-emerald-500/10',
  },
  {
    id: 'CRICKET',
    title: 'Cricket Mode',
    description: 'Head-over-ball position, front knee extension & stance balance',
    icon: Trophy,
    color: 'text-amber-400 border-amber-500/30 bg-amber-500/10',
  },
  {
    id: 'FITNESS_SQUAT',
    title: 'Gym & Squat Mode',
    description: 'Squat depth (hip below knee crease), knee valgus & lumbar arch',
    icon: Dumbbell,
    color: 'text-cyan-400 border-cyan-500/30 bg-cyan-500/10',
  },
  {
    id: 'PHYSIOTHERAPY',
    title: 'Physiotherapy & ACL Rehab',
    description: 'Bilateral weight distribution, dynamic joint range & limp index',
    icon: HeartPulse,
    color: 'text-rose-400 border-rose-500/30 bg-rose-500/10',
  },
  {
    id: 'INDUSTRIAL_SAFETY',
    title: 'Industrial Safety (OSHA)',
    description: 'Ergonomic lifting check (waist bending vs leg squatting)',
    icon: HardHat,
    color: 'text-orange-400 border-orange-500/30 bg-orange-500/10',
  },
];

export default function UploadPage() {
  const router = useRouter();
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [movementProfile, setMovementProfile] = useState<string>('GENERAL');
  const [dragActive, setDragActive] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState('');

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      validateAndSetFile(e.dataTransfer.files[0]);
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      validateAndSetFile(e.target.files[0]);
    }
  };

  const validateAndSetFile = (file: File) => {
    setError('');
    const ext = file.name.split('.').pop()?.toLowerCase();
    if (!['mp4', 'mov', 'avi'].includes(ext || '')) {
      setError('Invalid file type. Please select an MP4, MOV, or AVI video file.');
      return;
    }
    setSelectedFile(file);
  };

  const handleUpload = async () => {
    if (!selectedFile) return;
    setUploading(true);
    setError('');

    try {
      await videoApi.uploadVideo(selectedFile, movementProfile);
      router.push('/dashboard');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to upload video.');
      setUploading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto py-8 space-y-8">
      <div>
        <h1 className="text-3xl font-black text-white tracking-tight">Upload Movement Recording</h1>
        <p className="text-sm text-slate-400 mt-1">
          Select an AI Movement Profile and upload your video in MP4, MOV, or AVI format to initiate analysis
        </p>
      </div>

      {error && (
        <div className="bg-rose-500/10 border border-rose-500/30 text-rose-400 p-4 rounded-xl text-sm flex items-center space-x-2">
          <AlertCircle className="w-5 h-5 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Movement Preset Profile Selector */}
      <div className="space-y-3">
        <label className="text-xs font-bold text-slate-400 uppercase tracking-wider">
          Select AI Movement Preset Profile
        </label>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {PROFILES.map((prof) => {
            const Icon = prof.icon;
            const isSelected = movementProfile === prof.id;
            return (
              <button
                key={prof.id}
                type="button"
                onClick={() => setMovementProfile(prof.id)}
                className={`p-4 rounded-2xl border text-left transition-all relative ${
                  isSelected
                    ? `${prof.color} ring-2 ring-emerald-400/50 shadow-lg`
                    : 'bg-slate-950/60 border-slate-800/80 hover:border-slate-700 text-slate-300'
                }`}
              >
                <div className="flex items-center space-x-2.5 mb-1.5">
                  <Icon className="w-5 h-5" />
                  <span className="font-bold text-sm text-white">{prof.title}</span>
                </div>
                <p className="text-[11px] text-slate-400 leading-relaxed">{prof.description}</p>
              </button>
            );
          })}
        </div>
      </div>

      {/* Drag & Drop Upload Zone */}
      <div
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        className={`glass-panel p-10 rounded-3xl border-2 border-dashed text-center transition-all flex flex-col items-center justify-center space-y-4 ${
          dragActive
            ? 'border-emerald-500 bg-emerald-500/10'
            : 'border-slate-700 hover:border-emerald-500/50'
        }`}
      >
        <div className="w-16 h-16 rounded-2xl bg-emerald-500/10 border border-emerald-500/30 flex items-center justify-center text-emerald-400">
          <UploadCloud className="w-8 h-8" />
        </div>

        {selectedFile ? (
          <div className="space-y-2">
            <div className="inline-flex items-center space-x-2 bg-slate-900 border border-slate-700 px-4 py-2 rounded-xl">
              <FileVideo className="w-5 h-5 text-emerald-400" />
              <span className="font-semibold text-white text-sm">{selectedFile.name}</span>
              <span className="text-xs text-slate-400">
                ({(selectedFile.size / (1024 * 1024)).toFixed(2)} MB)
              </span>
            </div>
            <p className="text-xs text-emerald-400 font-semibold flex items-center justify-center space-x-1">
              <CheckCircle className="w-3.5 h-3.5" />
              <span>Ready for [{movementProfile}] AI Processing</span>
            </p>
          </div>
        ) : (
          <div className="space-y-1">
            <p className="font-bold text-white text-base">
              Drag and drop your video file here, or{' '}
              <label className="text-emerald-400 hover:underline cursor-pointer">
                browse files
                <input
                  type="file"
                  accept=".mp4,.mov,.avi"
                  onChange={handleChange}
                  className="hidden"
                />
              </label>
            </p>
            <p className="text-xs text-slate-500">Supported Formats: MP4, MOV, AVI (Max 200MB)</p>
          </div>
        )}
      </div>

      <div className="flex items-center justify-end space-x-4">
        <button
          onClick={() => router.back()}
          className="px-5 py-2.5 rounded-xl text-sm font-semibold text-slate-400 hover:text-white transition-colors"
        >
          Cancel
        </button>

        <button
          onClick={handleUpload}
          disabled={!selectedFile || uploading}
          className="bg-gradient-to-r from-emerald-500 to-teal-600 hover:from-emerald-600 hover:to-teal-700 text-white px-6 py-2.5 rounded-xl font-semibold text-sm transition-all shadow-md shadow-emerald-500/20 disabled:opacity-50"
        >
          {uploading ? 'Processing & Uploading...' : 'Start AI Analysis'}
        </button>
      </div>
    </div>
  );
}
