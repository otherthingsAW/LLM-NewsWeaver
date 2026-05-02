import { apiClient } from './api';
import { Newsletter, PaginatedResponse } from '../types';

export const newsletterService = {
  getAll: async (
    params: {
      cursor?: number;
      per_page?: number;
      order?: 'asc' | 'desc';
    } = {}
  ): Promise<PaginatedResponse<Newsletter>> => {
    const queryParams = new URLSearchParams();
    if (params.cursor !== undefined) {
      queryParams.append('cursor', params.cursor.toString());
    }
    if (params.per_page !== undefined) {
      queryParams.append('per_page', params.per_page.toString());
    }
    if (params.order) {
      queryParams.append('order', params.order);
    }
    
    const queryString = queryParams.toString();
    const endpoint = queryString ? `/newsletters?${queryString}` : '/newsletters';
    
    return apiClient.get<PaginatedResponse<Newsletter>>(endpoint);
  },

  getById: async (id: number): Promise<PaginatedResponse<Newsletter>> => {
    return apiClient.get<PaginatedResponse<Newsletter>>(`/newsletters/${id}`);
  },
};
