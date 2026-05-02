import React, { useState, useEffect } from 'react';
import { UserSettings } from '../../types';
import { settingsService } from '../../services/settingsService';
import { EmailSettings } from './EmailSettings';

export const SettingsManager: React.FC = () => {
  const [settings, setSettings] = useState<UserSettings | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchSettings = async () => {
    setIsLoading(true);
    setError(null);
    
    try {
      const response = await settingsService.get();
      if (response.success && response.data) {
        setSettings(response.data);
      } else {
        setError(response.error || '加载设置失败');
      }
    } catch (err) {
      setError('加载设置时发生错误');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchSettings();
  }, []);

  const handleSave = async (data: Partial<UserSettings>) => {
    setIsSaving(true);
    setError(null);
    
    try {
      const response = await settingsService.update(data);
      if (response.success && response.data) {
        setSettings(response.data);
      } else {
        setError(response.error || '保存设置失败');
      }
    } catch (err) {
      setError('保存设置时发生错误');
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <EmailSettings
      settings={settings}
      onSave={handleSave}
      isLoading={isLoading}
      isSaving={isSaving}
      error={error}
    />
  );
};
