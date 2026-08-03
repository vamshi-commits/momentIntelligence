'use client';

import React, { useEffect, useState } from 'react';
import { Columns, ArrowLeftRight, Video as VideoIcon, CheckCircle2 } from 'lucide-react';
import { videoApi } from '@/lib/api';
import { Video, AnalysisReportResponse } from '@/types';
import DualVideoPlayer from '@/components/dual-video-player';

export default function ComparePage() {
  const [videos, setVideos] = useState<Video[]>([]);
  const [selectedA, setSelectedA] = useState<string>('');
  const [selectedB, setSelectedB] = useState<string>('');

  const [reportA, setReportA] = useState<AnalysisReportResponse | null>(null);
  const [reportB, setReportB] = useState<AnalysisReportResponse | null>(null);

  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadVideos() {
      try {
        const data = await videoApi.listVideos();
        const completed = data.filter((v) => v.status === 'COMPLETED');
        setVideos(completed);

        if (completed.length >= 2) {
          setSelectedA(completed[0].id);
          setSelectedB(completed[1].id);
        } else if (completed.length === 1) {
          setSelectedA(completed[0].id);
        }
      } catch (err) {
        console.error('Failed to load videos for comparison', err);
      } finally {
        setLoading(false);
      }
    }
    loadVideos();
  }, []);

  useEffect(() => {
    async function fetchReportA() {
      if (!selectedA) return;
      try {
        const rep = await videoApi.getAnalysisReport(selectedA);
        setReportA(rep);
      } catch (err) {
        console.error('Failed to load report A', err);
      }
    }
    fetchReportA();
  }, [selectedA]);

  useEffect(() => {
    async function fetchReportB() {
      if (!selectedB) return;
      try {
        const rep = await videoApi.getAnalysisReport(selectedB);
        setReportB(rep);
      } catch (err) {
        console.error('Failed to load report B', err);
      }
    }
    fetchReportB();
  }, [selectedB]);

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-3">
            <div className="p-3 rounded-2xl bg-cyan-500/10 border border-cyan-500/30 text-cyan-400">
              <Columns className="w-6 h-6" />
            </div>
            <div>
              <h1 className="text-2xl font-black text-white tracking-tight">Pro Coach Dual Video Comparison</h1>
              <p className="text-xs text-slate-400">
                Synchronized side-by-side frame playback, slow-motion controls & kinematic score delta metrics
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Video Selection Selectors */}
      <div className="glass-card p-6 rounded-3xl grid grid-cols-1 md:grid-cols-2 gap-6 border border-slate-800">
        <div className="space-y-2">
          <label className="text-xs font-bold text-slate-400 uppercase tracking-wider flex items-center space-x-2">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-400" />
            <span>Select Primary Video (Video A / Baseline)</span>
          </label>
          <select
            value={selectedA}
            onChange={(e) => setSelectedA(e.target.value)}
            className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-2.5 text-xs text-white focus:outline-none focus:border-emerald-500"
          >
            <option value="">-- Choose Video A --</option>
            {videos.map((v) => (
              <option key={v.id} value={v.id}>
                {v.original_filename} (ID: {v.id.substring(0, 8)})
              </option>
            ))}
          </select>
        </div>

        <div className="space-y-2">
          <label className="text-xs font-bold text-slate-400 uppercase tracking-wider flex items-center space-x-2">
            <span className="w-2.5 h-2.5 rounded-full bg-cyan-400" />
            <span>Select Secondary Video (Video B / Target)</span>
          </label>
          <select
            value={selectedB}
            onChange={(e) => setSelectedB(e.target.value)}
            className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-2.5 text-xs text-white focus:outline-none focus:border-cyan-500"
          >
            <option value="">-- Choose Video B --</option>
            {videos.map((v) => (
              <option key={v.id} value={v.id}>
                {v.original_filename} (ID: {v.id.substring(0, 8)})
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Synchronized Dual Video Player Viewport */}
      {selectedA && selectedB && reportA && reportB ? (
        <DualVideoPlayer
          videoA={{
            title: reportA.report_json.video_info.filename || 'Video A',
            videoUrl: reportA.overlay_video_url || reportA.original_video_url || '',
            scores: {
              stability_score: reportA.stability_score,
              balance_score: reportA.balance_score,
              symmetry_score: reportA.symmetry_score,
              mobility_score: reportA.mobility_score,
              overall_score: reportA.overall_score,
            },
          }}
          videoB={{
            title: reportB.report_json.video_info.filename || 'Video B',
            videoUrl: reportB.overlay_video_url || reportB.original_video_url || '',
            scores: {
              stability_score: reportB.stability_score,
              balance_score: reportB.balance_score,
              symmetry_score: reportB.symmetry_score,
              mobility_score: reportB.mobility_score,
              overall_score: reportB.overall_score,
            },
          }}
        />
      ) : (
        <div className="glass-card p-12 text-center rounded-3xl space-y-4 border border-slate-800">
          <ArrowLeftRight className="w-12 h-12 text-slate-600 mx-auto" />
          <div className="space-y-1">
            <h3 className="text-lg font-bold text-white">Select Two Videos to Compare</h3>
            <p className="text-xs text-slate-400 max-w-md mx-auto">
              Please choose two completed videos from the dropdown selectors above to launch synchronized side-by-side dual video playback.
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
