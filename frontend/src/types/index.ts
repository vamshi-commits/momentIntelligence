export interface User {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Video {
  id: string;
  user_id: string;
  original_filename: string;
  file_path: string;
  file_size_bytes?: number;
  status: 'PENDING' | 'PROCESSING' | 'COMPLETED' | 'FAILED';
  movement_profile?: string;
  error_message?: string;
  duration?: number;
  fps?: number;
  total_frames?: number;
  width?: number;
  height?: number;
  created_at: string;
  updated_at: string;
}

export interface JointAngleSample {
  frame: number;
  timestamp_sec: number;
  left_elbow: number;
  right_elbow: number;
  left_knee: number;
  right_knee: number;
  left_hip: number;
  right_hip: number;
  left_shoulder: number;
  right_shoulder: number;
}

export interface MovementScores {
  stability_score: number;
  balance_score: number;
  symmetry_score: number;
  mobility_score: number;
  overall_score: number;
}

export interface JointStats {
  min: number;
  max: number;
  mean: number;
}

export interface ReportJson {
  summary: string;
  movement_profile?: string;
  video_info: {
    video_id: string;
    filename: string;
    duration_sec: number;
    total_frames: number;
    fps: number;
    resolution: string;
  };
  scores: MovementScores;
  shot_classification?: {
    shot_type: string;
    confidence: number;
    kinetic_efficiency: number;
    shot_flaw: string;
  };
  joint_statistics: Record<string, JointStats>;
  observations: string[];
  recommendations: string[];
  time_series_angles: JointAngleSample[];
  landmark_positions?: Array<{
    id: number;
    name: string;
    x: number;
    y: number;
    z: number;
    visibility: number;
    pixel_x?: number;
    pixel_y?: number;
  }>;
}

export interface AnalysisReportResponse {
  id: string;
  video_id: string;
  original_video_url?: string;
  overlay_video_url?: string;
  stability_score: number;
  balance_score: number;
  symmetry_score: number;
  mobility_score: number;
  overall_score: number;
  report_json: ReportJson;
  created_at: string;
}
