import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { RSSForm } from './RSSForm';

describe('RSSForm', () => {
  const mockOnSubmit = vi.fn();
  const mockOnCancel = vi.fn();

  beforeEach(() => {
    mockOnSubmit.mockClear();
    mockOnCancel.mockClear();
  });

  describe('表单渲染', () => {
    it('应该渲染所有必要的表单字段', () => {
      render(<RSSForm onSubmit={mockOnSubmit} />);

      expect(screen.getByLabelText(/名称/i)).toBeInTheDocument();
      expect(screen.getByLabelText(/URL/i)).toBeInTheDocument();
      expect(screen.getByLabelText(/描述/i)).toBeInTheDocument();
      expect(screen.getByLabelText(/启用此RSS源/i)).toBeInTheDocument();
    });

    it('编辑模式下应该显示初始数据', () => {
      const initialData = {
        id: 1,
        name: '测试RSS',
        url: 'https://example.com/feed.xml',
        description: '这是一个测试RSS源',
        is_active: true,
        created_at: '2024-01-01T00:00:00Z',
      };

      render(<RSSForm initialData={initialData} onSubmit={mockOnSubmit} />);

      expect(screen.getByDisplayValue('测试RSS')).toBeInTheDocument();
      expect(screen.getByDisplayValue('https://example.com/feed.xml')).toBeInTheDocument();
      expect(screen.getByDisplayValue('这是一个测试RSS源')).toBeInTheDocument();
      expect(screen.getByLabelText(/启用此RSS源/i)).toBeChecked();
    });

    it('编辑模式下禁用的源应该显示未选中', () => {
      const initialData = {
        id: 1,
        name: '测试RSS',
        url: 'https://example.com/feed.xml',
        is_active: false,
        created_at: '2024-01-01T00:00:00Z',
      };

      render(<RSSForm initialData={initialData} onSubmit={mockOnSubmit} />);

      expect(screen.getByLabelText(/启用此RSS源/i)).not.toBeChecked();
    });
  });

  describe('表单验证 - 必填项', () => {
    it('提交空表单应该显示名称和URL必填错误', async () => {
      render(<RSSForm onSubmit={mockOnSubmit} />);

      fireEvent.click(screen.getByRole('button', { name: /添加RSS源/i }));

      await waitFor(() => {
        expect(screen.getByText('名称不能为空')).toBeInTheDocument();
        expect(screen.getByText('URL不能为空')).toBeInTheDocument();
      });

      expect(mockOnSubmit).not.toHaveBeenCalled();
    });

    it('输入有效数据后错误应该消失', async () => {
      render(<RSSForm onSubmit={mockOnSubmit} />);

      fireEvent.click(screen.getByRole('button', { name: /添加RSS源/i }));

      await waitFor(() => {
        expect(screen.getByText('名称不能为空')).toBeInTheDocument();
      });

      const nameInput = screen.getByLabelText(/名称/i);
      fireEvent.change(nameInput, { target: { value: '测试RSS' } });
      fireEvent.blur(nameInput);

      await waitFor(() => {
        expect(screen.queryByText('名称不能为空')).not.toBeInTheDocument();
      });
    });
  });

  describe('表单验证 - URL格式', () => {
    it('输入无效的URL应该显示错误', async () => {
      render(<RSSForm onSubmit={mockOnSubmit} />);

      const urlInput = screen.getByLabelText(/URL/i);
      fireEvent.change(urlInput, { target: { value: 'invalid-url' } });
      fireEvent.blur(urlInput);

      await waitFor(() => {
        expect(screen.getByText('请输入有效的URL')).toBeInTheDocument();
      });
    });

    it('输入有效的URL不应该显示错误', async () => {
      render(<RSSForm onSubmit={mockOnSubmit} />);

      const urlInput = screen.getByLabelText(/URL/i);
      fireEvent.change(urlInput, { target: { value: 'https://example.com/feed.xml' } });
      fireEvent.blur(urlInput);

      await waitFor(() => {
        expect(screen.queryByText('请输入有效的URL')).not.toBeInTheDocument();
      });
    });
  });

  describe('表单验证 - 字符长度限制', () => {
    it('名称超过100字符应该显示错误', async () => {
      render(<RSSForm onSubmit={mockOnSubmit} />);

      const longName = 'A'.repeat(101);
      const nameInput = screen.getByLabelText(/名称/i);
      fireEvent.change(nameInput, { target: { value: longName } });
      fireEvent.blur(nameInput);

      await waitFor(() => {
        expect(screen.getByText('名称不能超过100个字符')).toBeInTheDocument();
      });
    });

    it('URL超过500字符应该显示错误', async () => {
      render(<RSSForm onSubmit={mockOnSubmit} />);

      const longUrl = 'https://example.com/' + 'a'.repeat(500);
      const urlInput = screen.getByLabelText(/URL/i);
      fireEvent.change(urlInput, { target: { value: longUrl } });
      fireEvent.blur(urlInput);

      await waitFor(() => {
        expect(screen.getByText('URL不能超过500个字符')).toBeInTheDocument();
      });
    });
  });

  describe('表单提交', () => {
    it('有效表单应该调用onSubmit', async () => {
      render(<RSSForm onSubmit={mockOnSubmit} />);

      fireEvent.change(screen.getByLabelText(/名称/i), { target: { value: '测试RSS' } });
      fireEvent.change(screen.getByLabelText(/URL/i), { target: { value: 'https://example.com/feed.xml' } });

      fireEvent.click(screen.getByRole('button', { name: /添加RSS源/i }));

      await waitFor(() => {
        expect(mockOnSubmit).toHaveBeenCalledWith({
          name: '测试RSS',
          url: 'https://example.com/feed.xml',
          description: undefined,
          is_active: true,
        });
      });
    });

    it('编辑模式下应该使用initialData的is_active值', async () => {
      const initialData = {
        id: 1,
        name: '测试RSS',
        url: 'https://example.com/feed.xml',
        is_active: false,
        created_at: '2024-01-01T00:00:00Z',
      };

      render(<RSSForm initialData={initialData} onSubmit={mockOnSubmit} />);

      fireEvent.click(screen.getByRole('button', { name: /保存更改/i }));

      await waitFor(() => {
        expect(mockOnSubmit).toHaveBeenCalledWith(
          expect.objectContaining({ is_active: false })
        );
      });
    });

    it('应该在提交时去除首尾空格', async () => {
      render(<RSSForm onSubmit={mockOnSubmit} />);

      fireEvent.change(screen.getByLabelText(/名称/i), { target: { value: '  测试 RSS  ' } });
      fireEvent.change(screen.getByLabelText(/URL/i), { target: { value: '  https://example.com/feed.xml  ' } });

      fireEvent.click(screen.getByRole('button', { name: /添加RSS源/i }));

      await waitFor(() => {
        expect(mockOnSubmit).toHaveBeenCalledWith({
          name: '测试 RSS',
          url: 'https://example.com/feed.xml',
          description: undefined,
          is_active: true,
        });
      });
    });
  });

  describe('取消按钮', () => {
    it('应该显示取消按钮当提供onCancel时', () => {
      render(<RSSForm onSubmit={mockOnSubmit} onCancel={mockOnCancel} />);

      expect(screen.getByRole('button', { name: /取消/i })).toBeInTheDocument();
    });

    it('点击取消应该调用onCancel', async () => {
      render(<RSSForm onSubmit={mockOnSubmit} onCancel={mockOnCancel} />);

      fireEvent.click(screen.getByRole('button', { name: /取消/i }));

      await waitFor(() => {
        expect(mockOnCancel).toHaveBeenCalled();
      });
    });
  });

  describe('加载状态', () => {
    it('加载时所有输入框应该禁用', () => {
      render(<RSSForm onSubmit={mockOnSubmit} isLoading={true} />);

      expect(screen.getByLabelText(/名称/i)).toBeDisabled();
      expect(screen.getByLabelText(/URL/i)).toBeDisabled();
      expect(screen.getByLabelText(/描述/i)).toBeDisabled();
      expect(screen.getByLabelText(/启用此RSS源/i)).toBeDisabled();
    });

    it('加载时提交按钮应该禁用', () => {
      render(<RSSForm onSubmit={mockOnSubmit} isLoading={true} />);

      const submitButton = screen.getByRole('button', { name: /添加中.../i });
      expect(submitButton).toBeDisabled();
    });

    it('加载时应该显示加载状态文本', () => {
      render(<RSSForm onSubmit={mockOnSubmit} isLoading={true} />);

      expect(screen.getByText(/添加中.../i)).toBeInTheDocument();
    });

    it('编辑模式加载时应该显示保存中', () => {
      const initialData = {
        id: 1,
        name: '测试RSS',
        url: 'https://example.com/feed.xml',
        is_active: true,
        created_at: '2024-01-01T00:00:00Z',
      };

      render(<RSSForm initialData={initialData} onSubmit={mockOnSubmit} isLoading={true} />);

      expect(screen.getByText(/保存中.../i)).toBeInTheDocument();
    });
  });

  describe('错误显示', () => {
    it('应该显示API错误信息', () => {
      render(<RSSForm onSubmit={mockOnSubmit} error="API请求失败" />);

      expect(screen.getByText('API请求失败')).toBeInTheDocument();
    });
  });
});
