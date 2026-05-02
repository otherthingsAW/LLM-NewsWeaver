import { ApiResponse } from '../types';

const API_BASE_URL = 'http://localhost:5000/api';

export const apiClient = {
  get: async <T>(endpoint: string): Promise<ApiResponse<T>> => {
    try {
      const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      
      const data = await response.json();
      return data;
    } catch (error) {
      return {
        success: false,
        error: '请求失败，请检查网络连接',
      };
    }
  },
  
  post: async <T>(endpoint: string, body: unknown): Promise<ApiResponse<T>> => {
    try {
      const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(body),
      });
      
      const data = await response.json();
      return data;
    } catch (error) {
      return {
        success: false,
        error: '请求失败，请检查网络连接',
      };
    }
  },
  
  put: async <T>(endpoint: string, body: unknown): Promise<ApiResponse<T>> => {
    try {
      const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(body),
      });
      
      const data = await response.json();
      return data;
    } catch (error) {
      return {
        success: false,
        error: '请求失败，请检查网络连接',
      };
    }
  },
  
  delete: async <T>(endpoint: string): Promise<ApiResponse<T>> => {
    try {
      const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        method: 'DELETE',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      
      const data = await response.json();
      return data;
    } catch (error) {
      return {
        success: false,
        error: '请求失败，请检查网络连接',
      };
    }
  },
};
