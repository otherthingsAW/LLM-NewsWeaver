import { apiClient } from './api';
import { UserSettings, ApiResponse } from '../types';

export const settingsService = {
  get: async (): Promise<ApiResponse<UserSettings>> => {
    return apiClient.get<UserSettings>('/settings');
  },

  update: async (data: Partial<UserSettings>): Promise<ApiResponse<UserSettings>> => {
    return apiClient.put<UserSettings>('/settings', data);
  },
};
