import Link from 'next/link';
import { Activity, ShieldCheck, Zap, BarChart3, Video, Cpu, ArrowRight } from 'lucide-react';

export default function Home() {
  return (
    <div className="space-y-20 py-8">
      {/* Hero Section */}
      <section className="text-center space-y-6 max-w-4xl mx-auto pt-12">
        <div className="inline-flex items-center space-x-2 bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 px-4 py-1.5 rounded-full text-xs font-semibold uppercase tracking-wider">
          <Activity className="w-4 h-4" />
          <span>AI Movement Analysis Platform</span>
        </div>

        <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight text-white leading-tight">
          Precision Human Movement Intelligence from <span className="bg-gradient-to-r from-emerald-400 via-teal-300 to-cyan-400 bg-clip-text text-transparent">Any Video</span>
        </h1>

        <p className="text-lg text-slate-400 max-w-2xl mx-auto leading-relaxed">
          Analyze general human movement, ergonomics, athletic kinematics, and clinical biomechanics using 33 3D body landmark pose estimation and vector mathematics.
        </p>

        <div className="flex flex-col sm:flex-row items-center justify-center gap-4 pt-4">
          <Link
            href="/dashboard/upload"
            className="w-full sm:w-auto inline-flex items-center justify-center space-x-2 bg-gradient-to-r from-emerald-500 to-teal-600 hover:from-emerald-600 hover:to-teal-700 text-white px-8 py-3.5 rounded-xl font-semibold text-base transition-all shadow-lg shadow-emerald-500/25 hover:shadow-emerald-500/40"
          >
            <span>Analyze Video Now</span>
            <ArrowRight className="w-5 h-5" />
          </Link>

          <Link
            href="/register"
            className="w-full sm:w-auto inline-flex items-center justify-center bg-slate-800/80 hover:bg-slate-800 text-slate-200 border border-slate-700 px-8 py-3.5 rounded-xl font-semibold text-base transition-all"
          >
            <span>Create Free Account</span>
          </Link>
        </div>
      </section>

      {/* Feature Cards Grid */}
      <section className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="glass-card p-6 rounded-2xl space-y-4">
          <div className="w-12 h-12 rounded-xl bg-emerald-500/10 border border-emerald-500/30 flex items-center justify-center text-emerald-400">
            <Cpu className="w-6 h-6" />
          </div>
          <h3 className="text-xl font-bold text-white">MediaPipe 33 Keypoint Tracking</h3>
          <p className="text-sm text-slate-400 leading-relaxed">
            Extract 3D spatial landmarks for elbows, knees, hips, and shoulders frame-by-frame with sub-pixel precision.
          </p>
        </div>

        <div className="glass-card p-6 rounded-2xl space-y-4">
          <div className="w-12 h-12 rounded-xl bg-cyan-500/10 border border-cyan-500/30 flex items-center justify-center text-cyan-400">
            <BarChart3 className="w-6 h-6" />
          </div>
          <h3 className="text-xl font-bold text-white">Vector Math Kinematics</h3>
          <p className="text-sm text-slate-400 leading-relaxed">
            Compute real-time 3D joint angles, center-of-mass dispersion, postural tilt, and movement symmetry trajectories.
          </p>
        </div>

        <div className="glass-card p-6 rounded-2xl space-y-4">
          <div className="w-12 h-12 rounded-xl bg-teal-500/10 border border-teal-500/30 flex items-center justify-center text-teal-400">
            <ShieldCheck className="w-6 h-6" />
          </div>
          <h3 className="text-xl font-bold text-white">4-Factor Movement Analytics</h3>
          <p className="text-sm text-slate-400 leading-relaxed">
            Generates standardized Stability, Balance, Symmetry, and Mobility scores with automated AI recommendations.
          </p>
        </div>
      </section>

      {/* Architecture Pipeline Section */}
      <section className="glass-panel p-8 sm:p-12 rounded-3xl space-y-8">
        <div className="text-center max-w-2xl mx-auto space-y-2">
          <span className="text-xs font-semibold uppercase tracking-wider text-emerald-400">
            Pipeline Architecture
          </span>
          <h2 className="text-2xl sm:text-3xl font-bold text-white">End-to-End Movement Intelligence Engine</h2>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-5 gap-4 text-center">
          {[
            { step: '01', title: 'Video Upload', desc: 'MP4 / MOV / AVI' },
            { step: '02', title: 'MediaPipe Pose', desc: '33 Body Landmarks' },
            { step: '03', title: 'Vector Math', desc: 'Joint Angles (°)' },
            { step: '04', title: 'Movement Scores', desc: '4-Metric Scores' },
            { step: '05', title: 'AI JSON Report', desc: 'Visual Overlay & Tips' },
          ].map((item, idx) => (
            <div key={idx} className="bg-slate-900/60 border border-slate-800 p-5 rounded-2xl space-y-2 relative">
              <span className="text-xs font-mono font-bold text-emerald-400">{item.step}</span>
              <h4 className="font-bold text-white text-sm">{item.title}</h4>
              <p className="text-xs text-slate-400">{item.desc}</p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
