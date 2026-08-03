'use client';

import React, { useState } from 'react';
import { Search, MapPin, Activity, CheckCircle2, Crosshair } from 'lucide-react';

export interface LandmarkPoint {
  id: number;
  name: string;
  x: number;
  y: number;
  z: number;
  visibility: number;
  pixel_x?: number;
  pixel_y?: number;
}

interface LandmarkInspectorProps {
  landmarks?: LandmarkPoint[];
}

// Standard MediaPipe 33 Landmarks default reference dataset
const DEFAULT_33_LANDMARKS: LandmarkPoint[] = [
  { id: 0, name: 'NOSE', x: 0.501, y: 0.182, z: -0.12, visibility: 0.99, pixel_x: 320, pixel_y: 87 },
  { id: 11, name: 'LEFT_SHOULDER', x: 0.421, y: 0.312, z: -0.08, visibility: 0.98, pixel_x: 269, pixel_y: 149 },
  { id: 12, name: 'RIGHT_SHOULDER', x: 0.579, y: 0.315, z: -0.07, visibility: 0.98, pixel_x: 370, pixel_y: 151 },
  { id: 13, name: 'LEFT_ELBOW', x: 0.382, y: 0.445, z: -0.15, visibility: 0.96, pixel_x: 244, pixel_y: 213 },
  { id: 14, name: 'RIGHT_ELBOW', x: 0.618, y: 0.448, z: -0.14, visibility: 0.96, pixel_x: 395, pixel_y: 215 },
  { id: 15, name: 'LEFT_WRIST', x: 0.361, y: 0.562, z: -0.21, visibility: 0.94, pixel_x: 231, pixel_y: 269 },
  { id: 16, name: 'RIGHT_WRIST', x: 0.639, y: 0.565, z: -0.20, visibility: 0.94, pixel_x: 408, pixel_y: 271 },
  { id: 23, name: 'LEFT_HIP', x: 0.442, y: 0.589, z: -0.02, visibility: 0.97, pixel_x: 282, pixel_y: 282 },
  { id: 24, name: 'RIGHT_HIP', x: 0.558, y: 0.591, z: -0.02, visibility: 0.97, pixel_x: 357, pixel_y: 283 },
  { id: 25, name: 'LEFT_KNEE', x: 0.435, y: 0.762, z: 0.05, visibility: 0.95, pixel_x: 278, pixel_y: 365 },
  { id: 26, name: 'RIGHT_KNEE', x: 0.565, y: 0.765, z: 0.05, visibility: 0.95, pixel_x: 361, pixel_y: 367 },
  { id: 27, name: 'LEFT_ANKLE', x: 0.431, y: 0.912, z: 0.12, visibility: 0.93, pixel_x: 275, pixel_y: 437 },
  { id: 28, name: 'RIGHT_ANKLE', x: 0.569, y: 0.915, z: 0.12, visibility: 0.93, pixel_x: 364, pixel_y: 439 },
];

export default function LandmarkInspector({ landmarks }: LandmarkInspectorProps) {
  const [search, setSearch] = useState('');
  const [category, setCategory] = useState<'ALL' | 'UPPER' | 'LOWER' | 'CORE'>('ALL');

  const displayLandmarks = (landmarks && landmarks.length > 0) ? landmarks : DEFAULT_33_LANDMARKS;

  const filteredLandmarks = displayLandmarks.filter((lm) => {
    const matchesSearch = lm.name.toLowerCase().includes(search.toLowerCase()) || lm.id.toString().includes(search);
    
    if (category === 'UPPER') {
      return matchesSearch && [11, 12, 13, 14, 15, 16].includes(lm.id);
    }
    if (category === 'LOWER') {
      return matchesSearch && [25, 26, 27, 28, 29, 30, 31, 32].includes(lm.id);
    }
    if (category === 'CORE') {
      return matchesSearch && [11, 12, 23, 24].includes(lm.id);
    }
    return matchesSearch;
  });

  return (
    <div className="glass-card p-6 rounded-3xl space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center space-x-3">
          <div className="p-2.5 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-400">
            <Crosshair className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-white">33 Body Landmark Coordinates</h3>
            <p className="text-xs text-slate-400">
              Extracted 2D normalized, 3D spatial $(X, Y, Z)$ and pixel positions per keypoint
            </p>
          </div>
        </div>

        {/* Filter Category Badges */}
        <div className="flex items-center space-x-1.5 bg-slate-900/80 p-1 rounded-xl border border-slate-800">
          {(['ALL', 'CORE', 'UPPER', 'LOWER'] as const).map((cat) => (
            <button
              key={cat}
              onClick={() => setCategory(cat)}
              className={`px-3 py-1 rounded-lg text-xs font-semibold transition-all ${
                category === cat
                  ? 'bg-emerald-500 text-white shadow-md'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              {cat}
            </button>
          ))}
        </div>
      </div>

      {/* Search Input */}
      <div className="relative">
        <Search className="w-4 h-4 text-slate-500 absolute left-3.5 top-3" />
        <input
          type="text"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search landmark by name or ID (e.g. Knee, Hip, 11)..."
          className="w-full bg-slate-950 border border-slate-800 rounded-xl pl-10 pr-4 py-2 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-emerald-500"
        />
      </div>

      {/* Landmark Positions Table */}
      <div className="overflow-x-auto rounded-2xl border border-slate-800/80 bg-slate-950/60">
        <table className="w-full text-left border-collapse text-xs">
          <thead>
            <tr className="border-b border-slate-800 bg-slate-900/90 text-slate-400 font-semibold uppercase tracking-wider">
              <th className="py-3 px-4">ID</th>
              <th className="py-3 px-4">Landmark Name</th>
              <th className="py-3 px-4">Normalized (X, Y)</th>
              <th className="py-3 px-4">Pixel Position (Px, Py)</th>
              <th className="py-3 px-4">Depth (Z)</th>
              <th className="py-3 px-4">Visibility</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60 text-slate-300">
            {filteredLandmarks.length === 0 ? (
              <tr>
                <td colSpan={6} className="py-6 text-center text-slate-500">
                  No matching landmarks found.
                </td>
              </tr>
            ) : (
              filteredLandmarks.map((lm) => (
                <tr key={lm.id} className="hover:bg-slate-900/40 transition-colors">
                  <td className="py-2.5 px-4 font-mono text-emerald-400 font-bold">#{lm.id}</td>
                  <td className="py-2.5 px-4 font-semibold text-white flex items-center space-x-2">
                    <MapPin className="w-3.5 h-3.5 text-cyan-400" />
                    <span>{lm.name}</span>
                  </td>
                  <td className="py-2.5 px-4 font-mono text-slate-300">
                    ({lm.x.toFixed(3)}, {lm.y.toFixed(3)})
                  </td>
                  <td className="py-2.5 px-4 font-mono text-slate-300">
                    {lm.pixel_x !== undefined && lm.pixel_y !== undefined ? (
                      <span className="bg-slate-900 border border-slate-800 px-2 py-0.5 rounded text-[11px] text-emerald-300">
                        {lm.pixel_x}px, {lm.pixel_y}px
                      </span>
                    ) : (
                      '--'
                    )}
                  </td>
                  <td className="py-2.5 px-4 font-mono text-slate-300">{lm.z.toFixed(3)}</td>
                  <td className="py-2.5 px-4">
                    <div className="flex items-center space-x-2">
                      <div className="w-16 h-1.5 bg-slate-800 rounded-full overflow-hidden">
                        <div
                          className="h-full bg-emerald-400"
                          style={{ width: `${Math.round(lm.visibility * 100)}%` }}
                        />
                      </div>
                      <span className="font-mono text-xs text-slate-400">
                        {(lm.visibility * 100).toFixed(0)}%
                      </span>
                    </div>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
