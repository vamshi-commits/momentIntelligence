import axios from 'axios';
import { AnalysisReport } from '../types';

// API Configuration (Computer Wi-Fi IP for Physical Mobile Device RMX2151)
export const API_BASE_URL = 'http://192.168.31.60:8000/api/v1';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 45000,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const setAuthToken = (token: string | null) => {
  if (token) {
    apiClient.defaults.headers.common['Authorization'] = `Bearer ${token}`;
  } else {
    delete apiClient.defaults.headers.common['Authorization'];
  }
};

export const registerUser = async (email: string, password: string, fullName: string) => {
  const response = await apiClient.post('/auth/register', {
    email,
    password,
    full_name: fullName,
  });
  return response.data;
};

export const loginUser = async (email: string, password: string) => {
  const params = new URLSearchParams();
  params.append('username', email);
  params.append('password', password);
  const response = await apiClient.post('/auth/login', params, {
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
  });
  if (response.data?.access_token) {
    setAuthToken(response.data.access_token);
  }
  return response.data;
};

export const getOverlayVideoUrl = (overlayPath: string): string => {
  if (!overlayPath) return '';
  if (overlayPath.startsWith('http://') || overlayPath.startsWith('https://')) {
    return overlayPath;
  }
  const cleanPath = overlayPath.startsWith('/') ? overlayPath : `/${overlayPath}`;
  const host = API_BASE_URL.replace('/api/v1', '');
  return `${host}${cleanPath}`;
};

export const uploadVideoForAnalysis = async (
  videoUri: string,
  movementProfile: string = 'CRICKET',
  onProgress?: (percentage: number) => void
): Promise<{ id?: string; video_id?: string; report_id?: string; overlay_video_path?: string }> => {
  const formData = new FormData();
  
  const filename = videoUri.split('/').pop() || 'cricket_shot.mp4';
  const match = /\.(\w+)$/.exec(filename);
  const type = match ? `video/${match[1]}` : 'video/mp4';

  // @ts-ignore: FormData in React Native accepts uri/name/type object
  formData.append('file', {
    uri: videoUri,
    name: filename,
    type: type,
  });

  formData.append('movement_profile', movementProfile);

  const response = await apiClient.post('/videos/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
    onUploadProgress: (progressEvent: any) => {
      if (progressEvent.total && onProgress) {
        const percent = Math.round((progressEvent.loaded * 100) / progressEvent.total);
        onProgress(percent);
      }
    },
  });

  return response.data;
};

export const getAnalysisReport = async (videoId: string): Promise<AnalysisReport> => {
  const response = await apiClient.get(`/analysis/${videoId}`);
  return response.data;
};

export const pollForAnalysisResult = async (
  videoId: string,
  maxAttempts: number = 30,
  intervalMs: number = 1500
): Promise<AnalysisReport> => {
  for (let i = 0; i < maxAttempts; i++) {
    try {
      const report = await getAnalysisReport(videoId);
      if (report && (report.overlay_video_url || report.overlay_video_path || report.overall_score)) {
        return report;
      }
    } catch (e) {
      // Continue polling until completed
    }
    await new Promise((resolve) => setTimeout(resolve, intervalMs));
  }
  return await getAnalysisReport(videoId);
};

export const askAiCoach = async (videoId: string, message: string): Promise<string> => {
  const response = await apiClient.post(`/analysis/${videoId}/chat`, { message });
  return response.data.response;
};
