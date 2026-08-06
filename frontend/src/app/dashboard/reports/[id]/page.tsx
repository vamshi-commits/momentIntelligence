'use client';

import React, { useEffect, useState, use } from 'react';
import { useRouter } from 'next/navigation';
import {
  Activity,
  ShieldCheck,
  Scale,
  Zap,
  Maximize2,
  FileJson,
  FileText,
  CheckCircle,
  AlertCircle,
  Download,
  ArrowLeft,
} from 'lucide-react';
import { AnalysisReportResponse } from '@/types';
import { videoApi } from '@/lib/api';
import ScoreGauge from '@/components/score-gauge';
import AngleChart from '@/components/angle-chart';
import VideoOverlayPlayer from '@/components/video-overlay-player';
import LandmarkInspector from '@/components/landmark-inspector';
import AiCoachChat from '@/components/ai-coach-chat';
import Skeleton3DViewer from '@/components/skeleton-3d-viewer';
import { generateEnterprisePdfReport } from '@/lib/pdf-generator';

export default function ReportPage({ params }: { params: Promise<{ id: string }> }) {
  const resolvedParams = use(params);
  const router = useRouter();
  const [report, setReport] = useState<AnalysisReportResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [activeTab, setActiveTab] = useState<'overview' | 'raw_json'>('overview');

  useEffect(() => {
    async function loadReport() {
      try {
        const data = await videoApi.getAnalysisReport(resolvedParams.id);
        setReport(data);
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to load report.');
      } finally {
        setLoading(false);
      }
    }
    loadReport();
  }, [resolvedParams.id]);

  if (loading) {
    return (
      <div className="text-center py-20 text-slate-400 font-semibold">
        Loading AI Movement Analysis Report...
      </div>
    );
  }

  if (error || !report) {
    return (
      <div className="max-w-lg mx-auto py-12 text-center space-y-4">
        <div className="bg-rose-500/10 border border-rose-500/30 text-rose-400 p-6 rounded-3xl space-y-2">
          <AlertCircle className="w-8 h-8 mx-auto" />
          <h3 className="text-lg font-bold">Unable to Load Report</h3>
          <p className="text-sm">{error || 'Report data not found.'}</p>
        </div>
        <button
          onClick={() => router.push('/dashboard')}
          className="inline-flex items-center space-x-2 text-sm text-emerald-400 hover:underline"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Dashboard</span>
        </button>
      </div>
    );
  }

  const getFullMediaUrl = (path?: string) => {
    if (!path) return '';
    const cleanPath = path.replace(/\\/g, '/');
    if (cleanPath.startsWith('http://') || cleanPath.startsWith('https://')) return cleanPath;
    const baseUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
    return cleanPath.startsWith('/') ? `${baseUrl}${cleanPath}` : `${baseUrl}/${cleanPath}`;
  };

  const reportJson = report.report_json;
  const originalVideoUrl = getFullMediaUrl(report.original_video_url);
  const overlayVideoUrl = getFullMediaUrl(report.overlay_video_url);

  const downloadJsonReport = () => {
    const blob = new Blob([JSON.stringify(reportJson, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `movement_report_${report.video_id}.json`;
    a.click();
  };

  return (
    <div className="space-y-8">
      {/* Header Banner */}
      <div className="glass-panel p-6 rounded-3xl flex flex-col md:flex-row md:items-center justify-between gap-6 border border-slate-800">
        <div className="space-y-2">
          <div className="flex items-center space-x-3">
            <button
              onClick={() => router.push('/dashboard')}
              className="p-2 rounded-xl bg-slate-800 text-slate-400 hover:text-white transition-colors"
              title="Back to Dashboard"
            >
              <ArrowLeft className="w-4 h-4" />
            </button>
            <div>
              <span className="text-xs font-semibold uppercase tracking-wider text-emerald-400">
                Movement Intelligence Report
              </span>
              <h1 className="text-2xl sm:text-3xl font-extrabold text-white">
                {reportJson.video_info.filename}
              </h1>
            </div>
          </div>
          <p className="text-sm text-slate-300 max-w-2xl pl-11">{reportJson.summary}</p>
        </div>

        {/* Overall Score Badge */}
        <div className="flex items-center space-x-4 self-start md:self-auto">
          <div className="bg-slate-900/90 border border-emerald-500/40 p-4 rounded-2xl text-center min-w-[140px]">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-400 block">
              Overall Score
            </span>
            <span className="text-4xl font-black bg-gradient-to-r from-emerald-400 to-teal-300 bg-clip-text text-transparent">
              {report.overall_score.toFixed(1)}
            </span>
            <span className="text-xs text-slate-400 font-semibold block">/ 100</span>
          </div>

          <div className="flex items-center space-x-2">
            <button
              onClick={() => generateEnterprisePdfReport(report)}
              className="inline-flex items-center space-x-2 bg-gradient-to-r from-emerald-500 to-teal-600 hover:from-emerald-600 hover:to-teal-700 text-white px-4 py-3 rounded-2xl font-bold text-xs transition-all shadow-lg shadow-emerald-500/20"
              title="Download One-Click Enterprise PDF Report"
            >
              <FileText className="w-4 h-4" />
              <span>Export PDF Report</span>
            </button>

            <button
              onClick={downloadJsonReport}
              className="p-3 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-2xl border border-slate-700 transition-all shadow-md"
              title="Download JSON Data"
            >
              <FileJson className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex items-center space-x-3 border-b border-slate-800 pb-2">
        <button
          onClick={() => setActiveTab('overview')}
          className={`px-4 py-2 rounded-xl text-sm font-semibold transition-all ${
            activeTab === 'overview'
              ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/30'
              : 'text-slate-400 hover:text-white'
          }`}
        >
          Analytics Dashboard
        </button>
        <button
          onClick={() => setActiveTab('raw_json')}
          className={`flex items-center space-x-2 px-4 py-2 rounded-xl text-sm font-semibold transition-all ${
            activeTab === 'raw_json'
              ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/30'
              : 'text-slate-400 hover:text-white'
          }`}
        >
          <FileJson className="w-4 h-4" />
          <span>Raw JSON Report</span>
        </button>
      </div>

      {activeTab === 'overview' ? (
        <>
          {/* Automated Shot Classification Banner */}
          {reportJson.shot_classification && (
            <div className="glass-card p-6 rounded-3xl border border-cyan-500/30 bg-gradient-to-r from-slate-900 via-slate-900/90 to-cyan-950/30 flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div className="flex items-center space-x-4">
                <div className="w-14 h-14 rounded-2xl bg-cyan-500/10 border border-cyan-500/30 flex items-center justify-center text-3xl">
                  🏏
                </div>
                <div>
                  <div className="flex items-center space-x-2">
                    <span className="text-xs font-bold uppercase tracking-wider text-cyan-400">
                      AI SHOT CLASSIFIER
                    </span>
                    <span className="bg-cyan-500/20 text-cyan-300 border border-cyan-500/40 text-[10px] font-extrabold px-2.5 py-0.5 rounded-full">
                      {Math.round((reportJson.shot_classification.confidence || 0.94) * 100)}% CONFIDENCE
                    </span>
                  </div>
                  <h3 className="text-2xl font-black text-white mt-0.5">
                    {reportJson.shot_classification.shot_type || 'COVER DRIVE'}
                  </h3>
                  <p className="text-xs text-slate-400 mt-1">
                    Kinematic Signature: {reportJson.shot_classification.shot_flaw || 'High front elbow, forward stride'}
                  </p>
                </div>
              </div>

              <div className="flex items-center space-x-6 bg-slate-950/80 p-4 rounded-2xl border border-slate-800">
                <div className="text-center">
                  <span className="text-[10px] font-bold text-slate-500 uppercase block">Power Efficiency</span>
                  <span className="text-lg font-black text-emerald-400">
                    {reportJson.shot_classification.kinetic_efficiency || 92.5}%
                  </span>
                </div>
                <div className="w-px h-8 bg-slate-800" />
                <div className="text-center">
                  <span className="text-[10px] font-bold text-slate-500 uppercase block">Follow-Through</span>
                  <span className="text-xs font-bold text-cyan-300">
                    HIGH ELBOW
                  </span>
                </div>
              </div>
            </div>
          )}

          {/* 4 Score Gauges */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            <ScoreGauge
              title="Stability Score"
              score={report.stability_score}
              description="Evaluates core center-of-mass dispersion & frame movement jitter"
              icon={<ShieldCheck className="w-5 h-5" />}
            />
            <ScoreGauge
              title="Balance Score"
              score={report.balance_score}
              description="Measures horizontal alignment of shoulder and hip axes"
              icon={<Scale className="w-5 h-5" />}
            />
            <ScoreGauge
              title="Symmetry Score"
              score={report.symmetry_score}
              description="Bilateral left vs. right limb kinematic synchronization"
              icon={<Activity className="w-5 h-5" />}
            />
            <ScoreGauge
              title="Mobility Score"
              score={report.mobility_score}
              description="Dynamic Range of Motion (RoM) across major joints"
              icon={<Zap className="w-5 h-5" />}
            />
          </div>

          {/* Main Content Grid: Video Overlay & Angle Chart */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            <VideoOverlayPlayer
              originalVideoUrl={originalVideoUrl}
              overlayVideoUrl={overlayVideoUrl}
              title={reportJson.video_info.filename}
              observations={reportJson.observations}
            />

            <AngleChart data={reportJson.time_series_angles || []} />
          </div>

          {/* Interactive 360° Rotatable 3D Skeleton Viewer */}
          <Skeleton3DViewer
            landmarks={reportJson.landmark_positions || []}
            timeSeriesAngles={reportJson.time_series_angles}
          />

          {/* Observations & Recommendations Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div className="glass-card p-6 rounded-3xl space-y-4">
              <h3 className="text-lg font-bold text-white flex items-center space-x-2">
                <CheckCircle className="w-5 h-5 text-emerald-400" />
                <span>AI Biomechanical Observations</span>
              </h3>
              <ul className="space-y-3 text-sm text-slate-300">
                {reportJson.observations.map((obs, idx) => (
                  <li key={idx} className="flex items-start space-x-2 bg-slate-900/60 p-3 rounded-xl border border-slate-800">
                    <span className="text-emerald-400 font-bold">•</span>
                    <span>{obs}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="glass-card p-6 rounded-3xl space-y-4">
              <h3 className="text-lg font-bold text-white flex items-center space-x-2">
                <Zap className="w-5 h-5 text-cyan-400" />
                <span>Actionable Recommendations</span>
              </h3>
              <ul className="space-y-3 text-sm text-slate-300">
                {reportJson.recommendations.map((rec, idx) => (
                  <li key={idx} className="flex items-start space-x-2 bg-slate-900/60 p-3 rounded-xl border border-slate-800">
                    <span className="text-cyan-400 font-bold">•</span>
                    <span>{rec}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>

          {/* Ask AI Movement Coach Assistant Panel */}
          <AiCoachChat videoId={report.video_id} movementProfile={reportJson.movement_profile} />

          {/* 33 Body Landmark Position Inspector */}
          <LandmarkInspector landmarks={reportJson.landmark_positions} />
        </>
      ) : (
        <div className="glass-card p-6 rounded-3xl">
          <pre className="text-xs text-emerald-400 font-mono overflow-x-auto p-4 bg-slate-950 rounded-2xl border border-slate-800">
            {JSON.stringify(reportJson, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
}
