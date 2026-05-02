import React, { useState, useEffect } from 'react';
import { UserSettings, EmailFrequency, EmailDay, EMAIL_DAY_LABELS, EMAIL_FREQUENCY_LABELS, EMAIL_DAYS } from '../../types';
import { Select, Button, Spinner } from '../common';

interface EmailSettingsProps {
  settings: UserSettings | null;
  onSave: (data: Partial<UserSettings>) => Promise<void>;
  isLoading?: boolean;
  isSaving?: boolean;
  error?: string | null;
}

export const EmailSettings: React.FC<EmailSettingsProps> = ({
  settings,
  onSave,
  isLoading = false,
  isSaving = false,
  error = null,
}) => {
  const [frequency, setFrequency] = useState<EmailFrequency>('weekly');
  const [time, setTime] = useState('09:00');
  const [day, setDay] = useState<EmailDay>('monday');
  const [saveSuccess, setSaveSuccess] = useState(false);

  useEffect(() => {
    if (settings) {
      setFrequency(settings.email_frequency as EmailFrequency);
      setTime(settings.email_time);
      setDay(settings.email_day as EmailDay);
    }
  }, [settings]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaveSuccess(false);
    
    const data: Partial<UserSettings> = {
      email_frequency: frequency,
      email_time: time,
      email_day: day,
    };
    
    await onSave(data);
    setSaveSuccess(true);
    setTimeout(() => setSaveSuccess(false), 3000);
  };

  const timeOptions = Array.from({ length: 24 }, (_, hour) => {
    return [
      { value: `${hour.toString().padStart(2, '0')}:00`, label: `${hour.toString().padStart(2, '0')}:00` },
      { value: `${hour.toString().padStart(2, '0')}:30`, label: `${hour.toString().padStart(2, '0')}:30` },
    ];
  }).flat();

  const dayOptions = EMAIL_DAYS.map((d) => ({
    value: d,
    label: EMAIL_DAY_LABELS[d],
  }));

  const frequencyOptions: { value: EmailFrequency; label: string }[] = [
    { value: 'daily', label: EMAIL_FREQUENCY_LABELS['daily'] },
    { value: 'weekly', label: EMAIL_FREQUENCY_LABELS['weekly'] },
  ];

  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-8">
        <Spinner size="lg" />
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">邮件发送设置</h3>
      
      {error && (
        <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-md text-red-700 text-sm">
          {error}
        </div>
      )}
      
      {saveSuccess && (
        <div className="mb-4 p-3 bg-green-50 border border-green-200 rounded-md text-green-700 text-sm">
          设置已保存！
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              发送频率
            </label>
            <Select
              value={frequency}
              onChange={(e) => setFrequency(e.target.value as EmailFrequency)}
              options={frequencyOptions}
              disabled={isSaving}
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              发送时间
            </label>
            <Select
              value={time}
              onChange={(e) => setTime(e.target.value)}
              options={timeOptions}
              disabled={isSaving}
            />
          </div>
        </div>

        {frequency === 'weekly' && (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              发送日期（每周）
            </label>
            <div className="flex flex-wrap gap-2">
              {dayOptions.map((option) => (
                <button
                  key={option.value}
                  type="button"
                  onClick={() => setDay(option.value as EmailDay)}
                  disabled={isSaving}
                  className={`
                    px-4 py-2 rounded-lg border-2 transition-all duration-200
                    ${day === option.value
                      ? 'border-blue-600 bg-blue-50 text-blue-700 font-medium'
                      : 'border-gray-200 bg-white text-gray-700 hover:border-gray-300 hover:bg-gray-50'
                    }
                    ${isSaving ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}
                  `}
                >
                  {option.label}
                </button>
              ))}
            </div>
          </div>
        )}

        <div className="pt-2">
          <div className="bg-gray-50 rounded-lg p-4 text-sm text-gray-600">
            <p className="font-medium text-gray-700 mb-1">当前设置预览：</p>
            <p>
              {frequency === 'daily'
                ? `每天 ${time} 发送`
                : `每周${EMAIL_DAY_LABELS[day]} ${time} 发送`}
            </p>
          </div>
        </div>

        <div className="flex justify-end pt-2">
          <Button type="submit" disabled={isSaving}>
            {isSaving ? (
              <span className="flex items-center gap-2">
                <Spinner size="sm" />
                保存中...
              </span>
            ) : (
              '保存设置'
            )}
          </Button>
        </div>
      </form>
    </div>
  );
};
