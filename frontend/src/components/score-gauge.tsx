'use client';

import React from 'react';

interface ScoreGaugeProps {
  title: string;
  score: number;
  description: string;
  icon?: React.ReactNode;
}

export default function ScoreGauge({ title, score, description, icon }: ScoreGaugeProps) {
  const getScoreColor = (val: number) => {
    if (val >= 85) return 'from-emerald-400 to-teal-500 text-emerald-400 border-emerald-500/30';
    if (val >= 70) return 'from-amber-400 to-yellow-500 text-amber-400 border-amber-500/30';
    return 'from-rose-400 to-red-500 text-rose-400 border-rose-500/30';
  };

  const colorStyle = getScoreColor(score);

  return (
    <div className="glass-card p-5 rounded-2xl flex flex-col justify-between relative overflow-hidden group">
      <div className="flex items-start justify-between">
        <div>
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">
            Metric
          </span>
          <h3 className="text-lg font-bold text-white mt-0.5">{title}</h3>
        </div>
        {icon && (
          <div className="p-2.5 rounded-xl bg-slate-800/80 border border-slate-700/60 text-emerald-400">
            {icon}
          </div>
        )}
      </div>

      <div className="my-4 flex items-baseline space-x-2">
        <span className={`text-4xl font-extrabold tracking-tight bg-gradient-to-r ${colorStyle} bg-clip-text text-transparent`}>
          {score.toFixed(1)}
        </span>
        <span className="text-sm font-semibold text-slate-400">/ 100</span>
      </div>

      <div>
        <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden mb-2">
          <div
            className={`h-full bg-gradient-to-r ${colorStyle} transition-all duration-1000 ease-out`}
            style={{ width: `${Math.min(100, Math.max(0, score))}%` }}
          />
        </div>
        <p className="text-xs text-slate-400 line-clamp-2">{description}</p>
      </div>
    </div>
  );
}
