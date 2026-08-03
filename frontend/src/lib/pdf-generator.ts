import jsPDF from 'jspdf';
import { AnalysisReportResponse } from '@/types';

export function generateEnterprisePdfReport(report: AnalysisReportResponse) {
  const doc = new jsPDF({
    orientation: 'portrait',
    unit: 'mm',
    format: 'a4',
  });

  const reportJson = report.report_json;
  const scores = reportJson.scores;
  const meta = reportJson.video_info;
  const profile = reportJson.movement_profile || 'GENERAL';

  // Primary Colors
  const primaryColor = '#10b981'; // Emerald 500
  const darkBg = '#0f172a'; // Slate 900
  const textDark = '#1e293b'; // Slate 800
  const textMuted = '#64748b'; // Slate 500

  // 1. Header Banner
  doc.setFillColor(15, 23, 42); // Dark Slate Header
  doc.rect(0, 0, 210, 38, 'F');

  doc.setTextColor(16, 185, 129); // Emerald Text
  doc.setFont('helvetica', 'bold');
  doc.setFontSize(20);
  doc.text('MOMENT INTELLIGENCE', 14, 18);

  doc.setTextColor(248, 250, 252);
  doc.setFontSize(10);
  doc.setFont('helvetica', 'normal');
  doc.text('AI Movement & Biomechanical Analysis Report', 14, 26);

  doc.setFontSize(9);
  doc.setTextColor(148, 163, 184);
  const dateStr = new Date(report.created_at).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
  doc.text(`Date: ${dateStr}`, 150, 18);
  doc.text(`Profile: [${profile}]`, 150, 26);

  // 2. Video Information Bar
  let y = 48;
  doc.setFontSize(12);
  doc.setTextColor(30, 41, 59);
  doc.setFont('helvetica', 'bold');
  doc.text('1. Executive Video Overview', 14, y);

  y += 6;
  doc.setLineWidth(0.5);
  doc.setDrawColor(226, 232, 240);
  doc.line(14, y, 196, y);

  y += 8;
  doc.setFontSize(10);
  doc.setFont('helvetica', 'normal');
  doc.setTextColor(71, 85, 105);

  doc.text(`Filename: ${meta.filename || 'recording.mp4'}`, 14, y);
  doc.text(`Duration: ${meta.duration_sec ? meta.duration_sec.toFixed(1) : 0}s`, 90, y);
  doc.text(`FPS / Resolution: ${meta.fps || 30} FPS (${meta.resolution || '1080p'})`, 140, y);

  // 3. Movement Scorecards (4 Gauges)
  y += 14;
  doc.setFontSize(12);
  doc.setTextColor(30, 41, 59);
  doc.setFont('helvetica', 'bold');
  doc.text(`2. Movement Scorecards (Overall: ${scores.overall_score}/100)`, 14, y);

  y += 6;
  doc.line(14, y, 196, y);

  y += 8;
  const cardWidth = 43;
  const cardHeight = 22;

  const scoreItems = [
    { label: 'Stability Score', val: scores.stability_score },
    { label: 'Balance Score', val: scores.balance_score },
    { label: 'Symmetry Score', val: scores.symmetry_score },
    { label: 'Mobility Score', val: scores.mobility_score },
  ];

  scoreItems.forEach((item, idx) => {
    const x = 14 + idx * 46;
    doc.setFillColor(241, 245, 249);
    doc.roundedRect(x, y, cardWidth, cardHeight, 3, 3, 'F');

    doc.setFontSize(8);
    doc.setFont('helvetica', 'bold');
    doc.setTextColor(100, 116, 139);
    doc.text(item.label.toUpperCase(), x + 4, y + 7);

    doc.setFontSize(14);
    doc.setTextColor(16, 185, 129);
    doc.text(`${item.val}/100`, x + 4, y + 17);
  });

  // 4. Biomechanical Observations & Recommendations
  y += cardHeight + 14;
  doc.setFontSize(12);
  doc.setTextColor(30, 41, 59);
  doc.setFont('helvetica', 'bold');
  doc.text('3. AI Biomechanical Observations', 14, y);

  y += 6;
  doc.line(14, y, 196, y);

  y += 8;
  doc.setFontSize(9.5);
  doc.setFont('helvetica', 'normal');
  doc.setTextColor(51, 65, 85);

  (reportJson.observations || []).forEach((obs) => {
    const lines = doc.splitTextToSize(`• ${obs}`, 180);
    doc.text(lines, 14, y);
    y += lines.length * 5 + 2;
  });

  y += 6;
  doc.setFontSize(12);
  doc.setTextColor(30, 41, 59);
  doc.setFont('helvetica', 'bold');
  doc.text('4. Actionable Corrective Recommendations', 14, y);

  y += 6;
  doc.line(14, y, 196, y);

  y += 8;
  doc.setFontSize(9.5);
  doc.setFont('helvetica', 'normal');
  doc.setTextColor(51, 65, 85);

  (reportJson.recommendations || []).forEach((rec) => {
    const lines = doc.splitTextToSize(`• ${rec}`, 180);
    doc.text(lines, 14, y);
    y += lines.length * 5 + 2;
  });

  // 5. Joint Statistics Table
  if (y > 230) {
    doc.addPage();
    y = 20;
  } else {
    y += 10;
  }

  doc.setFontSize(12);
  doc.setTextColor(30, 41, 59);
  doc.setFont('helvetica', 'bold');
  doc.text('5. Joint Kinematic Angle Range Statistics', 14, y);

  y += 6;
  doc.line(14, y, 196, y);

  y += 8;

  // Table Header
  doc.setFillColor(226, 232, 240);
  doc.rect(14, y, 182, 8, 'F');
  doc.setFontSize(9);
  doc.setFont('helvetica', 'bold');
  doc.setTextColor(30, 41, 59);
  doc.text('Joint Name', 18, y + 5.5);
  doc.text('Min Angle', 75, y + 5.5);
  doc.text('Max Angle', 115, y + 5.5);
  doc.text('Mean Angle', 155, y + 5.5);

  y += 8;
  doc.setFont('helvetica', 'normal');
  doc.setTextColor(71, 85, 105);

  const stats = reportJson.joint_statistics || {};
  Object.entries(stats).forEach(([jointKey, val], idx) => {
    const jointName = jointKey.replace('_', ' ').toUpperCase();
    if (idx % 2 === 1) {
      doc.setFillColor(248, 250, 252);
      doc.rect(14, y, 182, 7, 'F');
    }
    doc.text(jointName, 18, y + 5);
    doc.text(`${val.min}°`, 75, y + 5);
    doc.text(`${val.max}°`, 115, y + 5);
    doc.text(`${val.mean}°`, 155, y + 5);
    y += 7;
  });

  // Footer
  doc.setFontSize(8);
  doc.setTextColor(148, 163, 184);
  doc.text('Generated by Moment Intelligence AI Platform | Confidential Clinical Report', 14, 287);

  // Save PDF
  const filename = `Moment_Intelligence_Report_${meta.video_id || 'analysis'}.pdf`;
  doc.save(filename);
}
