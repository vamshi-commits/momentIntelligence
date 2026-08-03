'use client';

import React from 'react';
import LiveCameraAnalyzer from '@/components/live-camera-analyzer';

export default function LiveCameraPage() {
  return (
    <div className="max-w-5xl mx-auto space-y-6">
      <LiveCameraAnalyzer movementProfile="GENERAL" />
    </div>
  );
}
