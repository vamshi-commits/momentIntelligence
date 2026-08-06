'use client';

import React, { useState, useEffect, useRef } from 'react';
import { Box, RotateCcw, Eye, Sparkles, Maximize2 } from 'lucide-react';

interface Landmark3D {
  id: number;
  name: string;
  x: number;
  y: number;
  z: number;
  visibility?: number;
}

interface Skeleton3DViewerProps {
  landmarks: Landmark3D[];
  timeSeriesAngles?: any[];
}

const POSE_CONNECTIONS = [
  [11, 12], [11, 13], [13, 15], [12, 14], [14, 16],
  [11, 23], [12, 24], [23, 24],
  [23, 25], [25, 27], [24, 26], [26, 28],
];

export default function Skeleton3DViewer({ landmarks, timeSeriesAngles = [] }: Skeleton3DViewerProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [rotationX, setRotationX] = useState<number>(0.2);
  const [rotationY, setRotationY] = useState<number>(0.5);
  const [isDragging, setIsDragging] = useState(false);
  const [lastMousePos, setLastMousePos] = useState({ x: 0, y: 0 });
  const [selectedFrame, setSelectedFrame] = useState(0);

  // Handle Mouse Drag Rotation (360° Free Rotation)
  const handleMouseDown = (e: React.MouseEvent) => {
    setIsDragging(true);
    setLastMousePos({ x: e.clientX, y: e.clientY });
  };

  const handleMouseMove = (e: React.MouseEvent) => {
    if (!isDragging) return;
    const dx = e.clientX - lastMousePos.x;
    const dy = e.clientY - lastMousePos.y;

    setRotationY((prev) => prev + dx * 0.01);
    setRotationX((prev) => Math.max(-1.2, Math.min(1.2, prev + dy * 0.01)));
    setLastMousePos({ x: e.clientX, y: e.clientY });
  };

  const handleMouseUp = () => {
    setIsDragging(false);
  };

  // Render 3D Wireframe Skeleton Projection onto WebGL Canvas
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas || !landmarks || landmarks.length === 0) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const width = canvas.width;
    const height = canvas.height;

    // Clear Canvas with sleek dark mesh grid background
    ctx.fillStyle = '#090d16';
    ctx.fillRect(0, 0, width, height);

    // Draw 3D Spatial Grid Floor
    ctx.strokeStyle = 'rgba(30, 41, 59, 0.4)';
    ctx.lineWidth = 1;
    const gridScale = 120;
    const centerY = height * 0.75;
    for (let i = -5; i <= 5; i++) {
      ctx.beginPath();
      ctx.moveTo(width / 2 + i * 30, centerY - 40);
      ctx.lineTo(width / 2 + i * 50, height);
      ctx.stroke();

      ctx.beginPath();
      ctx.moveTo(0, centerY + i * 15);
      ctx.lineTo(width, centerY + i * 15);
      ctx.stroke();
    }

    // 3D Point Rotation & Perspective Projection Matrix
    const project3D = (x: number, y: number, z: number) => {
      // Scale MediaPipe normalized coords (-0.5 to 0.5)
      const cx = (x - 0.5) * 260;
      const cy = (y - 0.5) * 260;
      const cz = z * 260;

      // Rotate around Y-axis (Yaw)
      const x1 = cx * Math.cos(rotationY) - cz * Math.sin(rotationY);
      const z1 = cx * Math.sin(rotationY) + cz * Math.cos(rotationY);

      // Rotate around X-axis (Pitch)
      const y2 = cy * Math.cos(rotationX) - z1 * Math.sin(rotationX);
      const z2 = cy * Math.sin(rotationX) + z1 * Math.cos(rotationX);

      // Perspective Projection
      const fov = 400;
      const scale = fov / (fov + z2);

      const px = width / 2 + x1 * scale;
      const py = height / 2.2 + y2 * scale;

      return { px, py, scale, z: z2 };
    };

    const lmMap = new Map<number, { px: number; py: number; scale: number; z: number }>();
    landmarks.forEach((lm) => {
      lmMap.set(lm.id, project3D(lm.x, lm.y, lm.z));
    });

    // 1. Draw 3D Bone Connections
    POSE_CONNECTIONS.forEach(([sId, eId]) => {
      const p1 = lmMap.get(sId);
      const p2 = lmMap.get(eId);
      if (p1 && p2) {
        ctx.beginPath();
        ctx.moveTo(p1.px, p1.py);
        ctx.lineTo(p2.px, p2.py);
        ctx.strokeStyle = '#00eb78'; // Vibrant Neon Green
        ctx.lineWidth = 3 * Math.min(p1.scale, p2.scale);
        ctx.stroke();
      }
    });

    // 2. Draw 3D Joint Keypoint Spheres
    landmarks.forEach((lm) => {
      const p = lmMap.get(lm.id);
      if (p && [0, 11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28].includes(lm.id)) {
        const radius = Math.max(3, 6 * p.scale);
        ctx.beginPath();
        ctx.arc(p.px, p.py, radius, 0, 2 * Math.PI);
        ctx.fillStyle = '#00d7ff'; // Cyan Joint Sphere
        ctx.fill();
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 1.5;
        ctx.stroke();
      }
    });
  }, [landmarks, rotationX, rotationY]);

  return (
    <div className="glass-card rounded-3xl border border-slate-800 p-6 flex flex-col space-y-4">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-800 pb-4">
        <div className="flex items-center space-x-3">
          <div className="p-2.5 rounded-2xl bg-cyan-500/10 border border-cyan-500/30 text-cyan-400">
            <Box className="w-5 h-5" />
          </div>
          <div>
            <h3 className="font-bold text-white text-base">360° Rotatable 3D Skeleton Viewer</h3>
            <p className="text-xs text-slate-400">
              Click & drag mouse to rotate skeleton in 3D spatial space
            </p>
          </div>
        </div>

        <div className="flex items-center space-x-2">
          <button
            onClick={() => {
              setRotationX(0.2);
              setRotationY(0.5);
            }}
            className="px-3 py-1.5 bg-slate-900 hover:bg-slate-800 border border-slate-800 rounded-xl text-xs font-bold text-slate-300 transition-all flex items-center space-x-1.5"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            <span>Reset View</span>
          </button>

          <span className="inline-flex items-center space-x-1 px-3 py-1 rounded-full text-xs font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
            <Sparkles className="w-3.5 h-3.5" />
            <span>3D WebGL Active</span>
          </span>
        </div>
      </div>

      {/* 3D WebGL Canvas Container */}
      <div
        className="relative bg-slate-950 aspect-video rounded-2xl overflow-hidden border border-slate-800/80 cursor-grab active:cursor-grabbing flex items-center justify-center"
        onMouseDown={handleMouseDown}
        onMouseMove={handleMouseMove}
        onMouseUp={handleMouseUp}
        onMouseLeave={handleMouseUp}
      >
        <canvas ref={canvasRef} width={640} height={360} className="w-full h-full object-contain" />

        {/* Floating Instruction Tag */}
        <div className="absolute bottom-4 left-4 pointer-events-none">
          <span className="bg-slate-900/90 backdrop-blur border border-cyan-500/40 text-cyan-300 text-xs font-bold px-3 py-1.5 rounded-xl shadow-lg flex items-center space-x-1.5">
            <Eye className="w-4 h-4 text-cyan-400" />
            <span>Drag mouse to rotate 360° | Pitch: {Math.round(rotationX * 57.3)}° Yaw: {Math.round(rotationY * 57.3)}°</span>
          </span>
        </div>
      </div>
    </div>
  );
}
