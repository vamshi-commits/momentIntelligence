'use client';

import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { Activity, Upload, LogOut, User as UserIcon } from 'lucide-react';
import { useEffect, useState } from 'react';
import { User } from '@/types';
import { authApi } from '@/lib/api';

export default function Navbar() {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (token) {
      authApi.getMe().then(setUser).catch(() => {
        localStorage.removeItem('token');
        setUser(null);
      });
    }
  }, []);

  const handleLogout = () => {
    localStorage.removeItem('token');
    setUser(null);
    router.push('/login');
  };

  return (
    <header className="sticky top-0 z-50 glass-panel border-b border-border/40 px-6 py-4">
      <div className="max-w-7xl mx-auto flex items-center justify-between">
        <Link href="/" className="flex items-center space-x-3 group">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-emerald-500 to-cyan-500 flex items-center justify-center shadow-lg shadow-emerald-500/20 group-hover:scale-105 transition-transform">
            <Activity className="w-6 h-6 text-white" />
          </div>
          <div>
            <span className="font-bold text-xl tracking-tight text-white group-hover:text-emerald-400 transition-colors">
              MOMENT
            </span>
            <span className="text-xs font-semibold uppercase tracking-wider text-emerald-400 block -mt-1">
              Intelligence
            </span>
          </div>
        </Link>

        <nav className="flex items-center space-x-6">
          {user ? (
            <>
              <Link
                href="/dashboard"
                className="text-sm font-medium text-slate-300 hover:text-white transition-colors"
              >
                Dashboard
              </Link>

              <Link
                href="/dashboard/compare"
                className="text-sm font-medium text-slate-300 hover:text-cyan-400 transition-colors flex items-center space-x-1.5"
              >
                <span>Dual Compare</span>
              </Link>

              <Link
                href="/dashboard/multi-angle"
                className="text-sm font-medium text-slate-300 hover:text-cyan-400 transition-colors flex items-center space-x-1.5"
              >
                <span>Multi-Angle Fusion</span>
              </Link>

              <Link
                href="/dashboard/live"
                className="text-sm font-medium text-slate-300 hover:text-emerald-400 transition-colors flex items-center space-x-1.5"
              >
                <span>Live Camera</span>
              </Link>

              <Link
                href="/dashboard/upload"
                className="inline-flex items-center space-x-2 bg-gradient-to-r from-emerald-500 to-teal-600 hover:from-emerald-600 hover:to-teal-700 text-white px-4 py-2 rounded-lg text-sm font-medium transition-all shadow-md shadow-emerald-500/20 hover:shadow-emerald-500/30"
              >
                <Upload className="w-4 h-4" />
                <span>Upload Video</span>
              </Link>

              <div className="flex items-center space-x-3 pl-4 border-l border-slate-800">
                <div className="w-8 h-8 rounded-full bg-slate-800 border border-slate-700 flex items-center justify-center text-slate-300">
                  <UserIcon className="w-4 h-4" />
                </div>
                <span className="text-sm font-medium text-slate-200 hidden sm:inline">
                  {user.full_name}
                </span>
                <button
                  onClick={handleLogout}
                  className="text-slate-400 hover:text-red-400 transition-colors p-1.5 rounded-lg hover:bg-slate-800/50"
                  title="Logout"
                >
                  <LogOut className="w-4 h-4" />
                </button>
              </div>
            </>
          ) : (
            <div className="flex items-center space-x-4">
              <Link
                href="/login"
                className="text-sm font-medium text-slate-300 hover:text-white transition-colors px-3 py-2"
              >
                Sign In
              </Link>
              <Link
                href="/register"
                className="bg-emerald-500 hover:bg-emerald-600 text-white px-4 py-2 rounded-lg text-sm font-medium transition-all shadow-md shadow-emerald-500/20"
              >
                Get Started
              </Link>
            </div>
          )}
        </nav>
      </div>
    </header>
  );
}
