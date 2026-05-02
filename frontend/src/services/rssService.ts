import { apiClient } from './api';
import { RSSFeed, ApiResponse } from '../types';

export const rssService = {
  getAll: async (): Promise<ApiResponse<RSSFeed[]>> => {
    return apiClient.get<RSSFeed[]>('/rss');
  },

  search: async (query: string): Promise<ApiResponse<RSSFeed[]>> => {
    return apiClient.get<RSSFeed[]>(`/rss/search?q=${encodeURIComponent(query)}`);
  },

  getById: async (id: number): Promise<ApiResponse<RSSFeed>> => {
    return apiClient.get<RSSFeed>(`/rss/${id}`);
  },

  create: async (data: { name: string; url: string; description?: string }): Promise<ApiResponse<RSSFeed>> => {
    return apiClient.post<RSSFeed>('/rss', data);
  },

  update: async (id: number, data: Partial<{ name: string; url: string; description: string; is_active: boolean }>): Promise<ApiResponse<RSSFeed>> => {
    return apiClient.put<RSSFeed>(`/rss/${id}`, data);
  },

  delete: async (id: number): Promise<ApiResponse<void>> => {
    return apiClient.delete<void>(`/rss/${id}`);
  },
};
