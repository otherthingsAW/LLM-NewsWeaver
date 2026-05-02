import { describe, it, expect, vi, beforeEach } from 'vitest';
import { apiClient } from './api';

describe('apiClient', () => {
  const mockFetch = vi.fn();
  
  beforeEach(() => {
    vi.stubGlobal('fetch', mockFetch);
    mockFetch.mockClear();
  });

  describe('get', () => {
    it('应该发送GET请求并返回数据', async () => {
      const mockData = { success: true, data: { id: 1, name: 'Test' } };
      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: async () => mockData,
      });

      const result = await apiClient.get('/test');
      
      expect(mockFetch).toHaveBeenCalledWith(
        'http://localhost:5000/api/test',
        expect.objectContaining({
          method: 'GET',
          headers: expect.objectContaining({
            'Content-Type': 'application/json',
          }),
        })
      );
      expect(result).toEqual(mockData);
    });

    it('应该处理错误响应', async () => {
      const errorResponse = { success: false, error: 'Not Found' };
      mockFetch.mockResolvedValueOnce({
        ok: false,
        json: async () => errorResponse,
      });

      const result = await apiClient.get('/test');
      
      expect(result).toEqual(errorResponse);
    });

    it('应该处理网络错误', async () => {
      const networkError = new Error('Network error');
      mockFetch.mockRejectedValueOnce(networkError);

      const result = await apiClient.get('/test');
      
      expect(result).toEqual({
        success: false,
        error: '请求失败，请检查网络连接',
      });
    });
  });

  describe('post', () => {
    it('应该发送POST请求并返回数据', async () => {
      const requestBody = { name: 'Test Item' };
      const mockData = { success: true, data: { id: 1, ...requestBody } };
      
      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: async () => mockData,
      });

      const result = await apiClient.post('/test', requestBody);
      
      expect(mockFetch).toHaveBeenCalledWith(
        'http://localhost:5000/api/test',
        expect.objectContaining({
          method: 'POST',
          body: JSON.stringify(requestBody),
        })
      );
      expect(result).toEqual(mockData);
    });
  });

  describe('put', () => {
    it('应该发送PUT请求并返回数据', async () => {
      const requestBody = { name: 'Updated Item' };
      const mockData = { success: true, data: { id: 1, ...requestBody } };
      
      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: async () => mockData,
      });

      const result = await apiClient.put('/test/1', requestBody);
      
      expect(mockFetch).toHaveBeenCalledWith(
        'http://localhost:5000/api/test/1',
        expect.objectContaining({
          method: 'PUT',
          body: JSON.stringify(requestBody),
        })
      );
      expect(result).toEqual(mockData);
    });
  });

  describe('delete', () => {
    it('应该发送DELETE请求并返回数据', async () => {
      const mockData = { success: true, message: 'Deleted successfully' };
      
      mockFetch.mockResolvedValueOnce({
        ok: true,
        json: async () => mockData,
      });

      const result = await apiClient.delete('/test/1');
      
      expect(mockFetch).toHaveBeenCalledWith(
        'http://localhost:5000/api/test/1',
        expect.objectContaining({
          method: 'DELETE',
        })
      );
      expect(result).toEqual(mockData);
    });
  });
});
