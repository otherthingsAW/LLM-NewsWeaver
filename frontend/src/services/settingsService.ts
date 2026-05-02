import { apiClient } from './api';
import { UserSettings, ApiResponse, EmailFrequency, EmailDay } from '../types';

export const settingsService = {
  get: async (): Promise<ApiResponse<UserSettings>> => {
    return apiClient.get<UserSettings>('/settings');
  },

  update: async (data: {
    email_frequency?: EmailFrequency;
    email_time?: string;
    email_day?: EmailDay;
  }): Promise<ApiResponse<UserSettings>> => {
    return apiClient.put<UserSettings>('/settings', data);
  },
};
