'use client';

import React, { useState } from 'react';
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  CartesianGrid,
} from 'recharts';
import { JointAngleSample } from '@/types';

interface AngleChartProps {
  data: JointAngleSample[];
}

const JOINTS = [
  { key: 'left_knee', label: 'Left Knee', color: '#10b981' },
  { key: 'right_knee', label: 'Right Knee', color: '#3b82f6' },
  { key: 'left_elbow', label: 'Left Elbow', color: '#f59e0b' },
  { key: 'right_elbow', label: 'Right Elbow', color: '#ec4899' },
  { key: 'left_hip', label: 'Left Hip', color: '#8b5cf6' },
  { key: 'right_hip', label: 'Right Hip', color: '#06b6d4' },
];

export default function AngleChart({ data }: AngleChartProps) {
  const [selectedJoints, setSelectedJoints] = useState<string[]>([
    'left_knee',
    'right_knee',
    'left_elbow',
    'right_elbow',
  ]);

  const toggleJoint = (key: string) => {
    setSelectedJoints((prev) =>
      prev.includes(key) ? prev.filter((j) => j !== key) : [...prev, key]
    );
  };

  return (
    <div className="glass-card p-6 rounded-2xl">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-6">
        <div>
          <h3 className="text-lg font-bold text-white">Joint Angle Dynamics</h3>
          <p className="text-xs text-slate-400">
            Time-series joint angles in degrees (°) recorded across video duration
          </p>
        </div>

        {/* Joint Filter Buttons */}
        <div className="flex flex-wrap gap-2">
          {JOINTS.map((joint) => {
            const active = selectedJoints.includes(joint.key);
            return (
              <button
                key={joint.key}
                onClick={() => toggleJoint(joint.key)}
                className={`px-3 py-1 rounded-full text-xs font-semibold transition-all border flex items-center space-x-1.5 ${
                  active
                    ? 'bg-slate-800 text-white border-slate-600'
                    : 'bg-slate-900/50 text-slate-500 border-slate-800 hover:text-slate-300'
                }`}
              >
                <span
                  className="w-2.5 h-2.5 rounded-full inline-block"
                  style={{ backgroundColor: joint.color }}
                />
                <span>{joint.label}</span>
              </button>
            );
          })}
        </div>
      </div>

      <div className="h-80 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data} margin={{ top: 10, right: 20, left: -10, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
            <XAxis
              dataKey="timestamp_sec"
              stroke="#64748b"
              tickFormatter={(val) => `${val}s`}
              style={{ fontSize: '12px' }}
            />
            <YAxis stroke="#64748b" unit="°" domain={[0, 180]} style={{ fontSize: '12px' }} />
            <Tooltip
              contentStyle={{
                backgroundColor: '#0f172a',
                borderColor: '#1e293b',
                borderRadius: '0.75rem',
                color: '#fff',
                fontSize: '12px',
              }}
              formatter={(value: any, name: any) => [
                `${Number(value).toFixed(1)}°`,
                JOINTS.find((j) => j.key === name)?.label || name,
              ]}
              labelFormatter={(label) => `Time: ${label}s`}
            />
            <Legend
              formatter={(value) => JOINTS.find((j) => j.key === value)?.label || value}
            />

            {JOINTS.map((joint) =>
              selectedJoints.includes(joint.key) ? (
                <Line
                  key={joint.key}
                  type="monotone"
                  dataKey={joint.key}
                  stroke={joint.color}
                  strokeWidth={2}
                  dot={false}
                  activeDot={{ r: 5 }}
                />
              ) : null
            )}
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
