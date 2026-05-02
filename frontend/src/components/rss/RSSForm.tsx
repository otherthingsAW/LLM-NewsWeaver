import React, { useState, useCallback, useEffect } from 'react';
import { RSSFeed } from '../../types';
import { Input, Button, Spinner } from '../common';

interface RSSFormProps {
  initialData?: RSSFeed | null;
  onSubmit: (data: { name: string; url: string; description?: string; is_active: boolean }) => Promise<void>;
  onCancel?: () => void;
  isLoading?: boolean;
  error?: string | null;
}

export const RSSForm: React.FC<RSSFormProps> = ({
  initialData = null,
  onSubmit,
  onCancel,
  isLoading = false,
  error = null,
}) => {
  const [name, setName] = useState(initialData?.name || '');
  const [url, setUrl] = useState(initialData?.url || '');
  const [description, setDescription] = useState(initialData?.description || '');
  const [isActive, setIsActive] = useState(initialData?.is_active ?? true);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [touched, setTouched] = useState<Record<string, boolean>>({});

  const validate = useCallback(() => {
    const newErrors: Record<string, string> = {};
    
    if (!name.trim()) {
      newErrors.name = '名称不能为空';
    } else if (name.length > 100) {
      newErrors.name = '名称不能超过100个字符';
    }
    
    if (!url.trim()) {
      newErrors.url = 'URL不能为空';
    } else if (url.length > 500) {
      newErrors.url = 'URL不能超过500个字符';
    } else {
      try {
        new URL(url);
      } catch {
        newErrors.url = '请输入有效的URL';
      }
    }
    
    if (description && description.length > 500) {
      newErrors.description = '描述不能超过500个字符';
    }
    
    return newErrors;
  }, [name, url, description]);

  useEffect(() => {
    if (touched.name || touched.url || touched.description) {
      const newErrors = validate();
      setErrors(newErrors);
    }
  }, [name, url, description, validate, touched]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    const newErrors = validate();
    setErrors(newErrors);
    setTouched({ name: true, url: true, description: true });
    
    if (Object.keys(newErrors).length > 0) {
      return;
    }
    
    await onSubmit({
      name: name.trim(),
      url: url.trim(),
      description: description.trim() || undefined,
      is_active: isActive,
    });
  };

  const handleBlur = (field: string) => {
    setTouched((prev) => ({ ...prev, [field]: true }));
  };

  const isEditMode = !!initialData;

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {error && (
        <div className="p-3 bg-red-50 border border-red-200 rounded-md text-red-700 text-sm">
          {error}
        </div>
      )}

      <div>
        <label htmlFor="rssName" className="block text-sm font-medium text-gray-700 mb-1">
          名称 <span className="text-red-500">*</span>
        </label>
        <Input
          id="rssName"
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          onBlur={() => handleBlur('name')}
          placeholder="输入RSS源名称"
          error={touched.name ? errors.name : undefined}
          disabled={isLoading}
        />
      </div>

      <div>
        <label htmlFor="rssUrl" className="block text-sm font-medium text-gray-700 mb-1">
          URL <span className="text-red-500">*</span>
        </label>
        <Input
          id="rssUrl"
          type="url"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          onBlur={() => handleBlur('url')}
          placeholder="https://example.com/feed"
          error={touched.url ? errors.url : undefined}
          disabled={isLoading}
        />
      </div>

      <div>
        <label htmlFor="rssDescription" className="block text-sm font-medium text-gray-700 mb-1">
          描述
        </label>
        <Input
          id="rssDescription"
          type="text"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          onBlur={() => handleBlur('description')}
          placeholder="可选描述"
          error={touched.description ? errors.description : undefined}
          disabled={isLoading}
        />
      </div>

      <div className="flex items-center">
        <input
          type="checkbox"
          id="isActive"
          checked={isActive}
          onChange={(e) => setIsActive(e.target.checked)}
          disabled={isLoading}
          className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
        />
        <label htmlFor="isActive" className="ml-2 text-sm text-gray-700">
          启用此RSS源
        </label>
      </div>

      <div className="flex gap-3 pt-2">
        <Button type="submit" disabled={isLoading}>
          {isLoading ? (
            <span className="flex items-center gap-2">
              <Spinner size="sm" />
              {isEditMode ? '保存中...' : '添加中...'}
            </span>
          ) : (
            isEditMode ? '保存更改' : '添加RSS源'
          )}
        </Button>
        {onCancel && (
          <Button type="button" variant="secondary" onClick={onCancel} disabled={isLoading}>
            取消
          </Button>
        )}
      </div>
    </form>
  );
};
