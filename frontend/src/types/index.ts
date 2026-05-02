export interface RSSFeed {
  id: number;
  name: string;
  url: string;
  description?: string;
  is_active: boolean;
  created_at: string;
  updated_at?: string;
}

export interface UserSettings {
  id: number;
  email_frequency: 'daily' | 'weekly';
  email_time: string;
  email_day: string;
  created_at: string;
  updated_at?: string;
}

export interface Newsletter {
  id: number;
  title: string;
  summary: string;
  cover_image?: string;
  created_at: string;
  sent_at?: string;
  article_count: number;
}

export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
  message?: string;
}

export interface PaginatedResponse<T> extends ApiResponse<T[]> {
  pagination: {
    has_more: boolean;
    count: number;
    per_page: number;
    order: 'asc' | 'desc';
    cursor?: number;
    next_cursor?: number;
    page?: number;
    total?: number;
    total_pages?: number;
  };
}

export type EmailFrequency = 'daily' | 'weekly';
export type EmailDay = 'monday' | 'tuesday' | 'wednesday' | 'thursday' | 'friday' | 'saturday' | 'sunday';

export const EMAIL_DAYS: EmailDay[] = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'];

export const EMAIL_DAY_LABELS: Record<EmailDay, string> = {
  monday: '周一',
  tuesday: '周二',
  wednesday: '周三',
  thursday: '周四',
  friday: '周五',
  saturday: '周六',
  sunday: '周日',
};

export const EMAIL_FREQUENCY_LABELS: Record<EmailFrequency, string> = {
  daily: '每日',
  weekly: '每周',
};
