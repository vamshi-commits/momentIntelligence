'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { Video as VideoIcon, Upload, ArrowRight, CheckCircle2, Clock, AlertTriangle, RefreshCw, Activity, TrendingUp } from 'lucide-react';
import { Video } from '@/types';
import { videoApi } from '@/lib/api';
import TrendAnalytics from '@/components/trend-analytics';

export default function DashboardPage() {
  const router = useRouter();
  const [videos, setVideos] = useState<Video[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<'videos' | 'analytics'>('videos');

  const fetchVideos = async () => {
    try {
      const data = await videoApi.listVideos();
      setVideos(data);
    } catch (err: any) {
      console.error(err);
      if (err.response?.status === 401) {
        localStorage.removeItem('token');
        router.push('/login');
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchVideos();
    const interval = setInterval(fetchVideos, 5000);
    return () => clearInterval(interval);
  }, []);

  const getStatusBadge = (status: Video['status']) => {
    switch (status) {
      case 'COMPLETED':
        return (
          <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
            <CheckCircle2 className="w-3.5 h-3.5" />
            <span>Analyzed</span>
          </span>
        );
      case 'PROCESSING':
        return (
          <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 animate-pulse">
            <RefreshCw className="w-3.5 h-3.5 animate-spin" />
            <span>Processing AI...</span>
          </span>
        );
      case 'FAILED':
        return (
          <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-rose-500/10 text-rose-400 border border-rose-500/30">
            <AlertTriangle className="w-3.5 h-3.5" />
            <span>Failed</span>
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-slate-800 text-slate-400 border border-slate-700">
            <Clock className="w-3.5 h-3.5" />
            <span>Queued</span>
          </span>
        );
    }
  };

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800 pb-6">
        <div>
          <h1 className="text-3xl font-black text-white tracking-tight">Movement Analysis Dashboard</h1>
          <p className="text-sm text-slate-400 mt-1">
            View uploaded movement recordings, AI processing status, and historical progress trends
          </p>
        </div>

        <Link
          href="/dashboard/upload"
          className="inline-flex items-center justify-center space-x-2 bg-gradient-to-r from-emerald-500 to-teal-600 hover:from-emerald-600 hover:to-teal-700 text-white px-5 py-2.5 rounded-xl font-semibold text-sm transition-all shadow-md shadow-emerald-500/20"
        >
          <Upload className="w-4 h-4" />
          <span>Upload Video</span>
        </Link>
      </div>

      {/* Navigation Tabs */}
      <div className="flex items-center space-x-3 border-b border-slate-800 pb-2">
        <button
          onClick={() => setActiveTab('videos')}
          className={`px-4 py-2 rounded-xl text-sm font-semibold transition-all flex items-center space-x-2 ${
            activeTab === 'videos'
              ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/30'
              : 'text-slate-400 hover:text-white'
          }`}
        >
          <VideoIcon className="w-4 h-4" />
          <span>Uploaded Videos ({videos.length})</span>
        </button>

        <button
          onClick={() => setActiveTab('analytics')}
          className={`px-4 py-2 rounded-xl text-sm font-semibold transition-all flex items-center space-x-2 ${
            activeTab === 'analytics'
              ? 'bg-cyan-500/10 text-cyan-400 border border-cyan-500/30'
              : 'text-slate-400 hover:text-white'
          }`}
        >
          <TrendingUp className="w-4 h-4" />
          <span>Historical Progress & Trends</span>
        </button>
      </div>

      {/* Main Tab View */}
      {activeTab === 'analytics' ? (
        <TrendAnalytics videos={videos} />
      ) : loading ? (
        <div className="text-center py-12 text-slate-400">Loading videos...</div>
      ) : videos.length === 0 ? (
        <div className="glass-card p-12 rounded-3xl text-center space-y-4 max-w-lg mx-auto">
          <div className="w-16 h-16 rounded-2xl bg-slate-800 border border-slate-700 flex items-center justify-center mx-auto text-slate-400">
            <VideoIcon className="w-8 h-8" />
          </div>
          <h3 className="text-lg font-bold text-white">No Videos Uploaded Yet</h3>
          <p className="text-sm text-slate-400">
            Upload your first video (MP4, MOV, AVI) to run MediaPipe pose estimation and extract dynamic joint angles & scores.
          </p>
          <Link
            href="/dashboard/upload"
            className="inline-flex items-center space-x-2 bg-emerald-500 hover:bg-emerald-600 text-white px-5 py-2.5 rounded-xl font-semibold text-sm transition-all shadow-md shadow-emerald-500/20"
          >
            <Upload className="w-4 h-4" />
            <span>Upload First Video</span>
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {videos.map((video) => (
            <div
              key={video.id}
              className="glass-card p-6 rounded-2xl flex flex-col justify-between space-y-4 hover:border-emerald-500/40 transition-all group"
            >
              <div className="space-y-3">
                <div className="flex items-start justify-between gap-2">
                  <span className="font-semibold text-white text-base truncate" title={video.original_filename}>
                    {video.original_filename}
                  </span>
                  {getStatusBadge(video.status)}
                </div>

                <div className="grid grid-cols-2 gap-2 text-xs text-slate-400 bg-slate-900/60 p-3 rounded-xl border border-slate-800">
                  <div>
                    <span className="block text-slate-500">Profile / Duration</span>
                    <span className="font-semibold text-slate-200">
                      [{video.movement_profile || 'GENERAL'}] {video.duration ? `${video.duration.toFixed(1)}s` : '--'}
                    </span>
                  </div>
                  <div>
                    <span className="block text-slate-500">FPS / Resolution</span>
                    <span className="font-semibold text-slate-200">
                      {video.fps ? `${Math.round(video.fps)} FPS` : '--'}
                    </span>
                  </div>
                </div>
              </div>

              <div className="pt-2 border-t border-slate-800/80 flex items-center justify-between">
                <span className="text-xs text-slate-500">
                  {new Date(video.created_at).toLocaleDateString()}
                </span>

                {video.status === 'COMPLETED' ? (
                  <Link
                    href={`/dashboard/reports/${video.id}`}
                    className="inline-flex items-center space-x-1.5 text-xs font-bold text-emerald-400 hover:text-emerald-300 transition-colors group-hover:translate-x-1 transition-transform"
                  >
                    <span>View Analysis Report</span>
                    <ArrowRight className="w-4 h-4" />
                  </Link>
                ) : (
                  <span className="text-xs text-slate-500 italic">Processing video...</span>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
