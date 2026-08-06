import axios from 'axios';
import { AuthResponse, User, Video, AnalysisReportResponse } from '@/types';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

export const api = axios.create({
  baseURL: API_BASE,
});

// Add auth token header interceptor
api.interceptors.request.use((config) => {
  if (typeof window !== 'undefined') {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  }
  return config;
});

export const authApi = {
  login: async (email: string, password: string): Promise<AuthResponse> => {
    const params = new URLSearchParams();
    params.append('username', email);
    params.append('password', password);
    const response = await api.post('/auth/login', params, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    });
    return response.data;
  },

  register: async (email: string, password: string, fullName: string): Promise<User> => {
    const response = await api.post('/auth/register', {
      email,
      password,
      full_name: fullName,
    });
    return response.data;
  },

  getMe: async (): Promise<User> => {
    const response = await api.get('/auth/me');
    return response.data;
  },
};

export const videoApi = {
  uploadVideo: async (file: File, movementProfile: string = 'GENERAL'): Promise<Video> => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('movement_profile', movementProfile);
    const response = await api.post('/videos/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return response.data;
  },

  uploadMultiAngleVideos: async (
    frontFile: File,
    sideFile: File,
    movementProfile: string = 'GENERAL'
  ): Promise<{ front_video_id: string; side_video_id: string; message: string }> => {
    const formData = new FormData();
    formData.append('front_file', frontFile);
    formData.append('side_file', sideFile);
    formData.append('movement_profile', movementProfile);
    const response = await api.post('/videos/upload-multi-angle', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return response.data;
  },

  listVideos: async (): Promise<Video[]> => {
    const response = await api.get('/videos/');
    return response.data;
  },

  getVideo: async (videoId: string): Promise<Video> => {
    const response = await api.get(`/videos/${videoId}`);
    return response.data;
  },

  getAnalysisReport: async (videoId: string): Promise<AnalysisReportResponse> => {
    const response = await api.get(`/analysis/${videoId}/report`);
    return response.data;
  },

  askAiCoach: async (videoId: string, message: string): Promise<{ reply: string; suggested_drills: string[] }> => {
    const response = await api.post(`/analysis/${videoId}/chat`, { message });
    return response.data;
  },
};
