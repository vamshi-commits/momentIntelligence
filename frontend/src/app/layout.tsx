import type { Metadata } from 'next';
import './globals.css';
import Navbar from '@/components/navbar';

export const metadata: Metadata = {
  title: 'Moment Intelligence - AI Movement Analysis Platform',
  description:
    'Enterprise-grade AI-powered movement analysis platform using MediaPipe pose estimation, computer vision, and biomechanical analytics.',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="bg-[#090d16] text-slate-100 flex flex-col min-h-screen">
        <Navbar />
        <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-8">{children}</main>
        <footer className="border-t border-slate-800/60 py-6 text-center text-xs text-slate-500">
          <p>© 2026 Moment Intelligence. Powered by MediaPipe & FastAPI Computer Vision Engine.</p>
        </footer>
      </body>
    </html>
  );
}
