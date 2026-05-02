import React from 'react';
import { RSSFeed } from '../../types';
import { Button, Spinner } from '../common';

interface RSSListProps {
  feeds: RSSFeed[];
  isLoading?: boolean;
  onEdit: (feed: RSSFeed) => void;
  onDelete: (feedId: number) => void;
  onToggleActive: (feedId: number, isActive: boolean) => void;
  isDeletingId?: number | null;
}

export const RSSList: React.FC<RSSListProps> = ({
  feeds,
  isLoading = false,
  onEdit,
  onDelete,
  onToggleActive,
  isDeletingId = null,
}) => {
  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-12">
        <Spinner size="lg" />
      </div>
    );
  }

  if (feeds.length === 0) {
    return (
      <div className="text-center py-12">
        <div className="w-16 h-16 mx-auto mb-4 bg-gray-100 rounded-full flex items-center justify-center">
          <svg className="w-8 h-8 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
          </svg>
        </div>
        <h3 className="text-lg font-medium text-gray-900 mb-1">暂无RSS订阅源</h3>
        <p className="text-gray-500">点击上方"添加RSS源"按钮开始添加</p>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {feeds.map((feed) => (
        <div
          key={feed.id}
          className={`
            bg-white rounded-lg border shadow-sm p-4 transition-all duration-200
            ${feed.is_active ? 'border-gray-200' : 'border-gray-100 opacity-60'}
          `}
        >
          <div className="flex items-start justify-between gap-4">
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2 mb-1">
                <h4 className="font-medium text-gray-900 truncate">{feed.name}</h4>
                <span
                  className={`
                    inline-flex items-center px-2 py-0.5 rounded text-xs font-medium
                    ${feed.is_active
                      ? 'bg-green-100 text-green-800'
                      : 'bg-gray-100 text-gray-600'
                    }
                  `}
                >
                  {feed.is_active ? '已启用' : '已禁用'}
                </span>
              </div>
              <a
                href={feed.url}
                target="_blank"
                rel="noopener noreferrer"
                className="text-sm text-blue-600 hover:text-blue-800 truncate block"
              >
                {feed.url}
              </a>
              {feed.description && (
                <p className="text-sm text-gray-500 mt-1 line-clamp-2">
                  {feed.description}
                </p>
              )}
            </div>
            
            <div className="flex items-center gap-2 flex-shrink-0">
              <Button
                variant="secondary"
                size="sm"
                onClick={() => onToggleActive(feed.id, !feed.is_active)}
              >
                {feed.is_active ? '禁用' : '启用'}
              </Button>
              <Button
                variant="secondary"
                size="sm"
                onClick={() => onEdit(feed)}
              >
                编辑
              </Button>
              <Button
                variant="danger"
                size="sm"
                onClick={() => onDelete(feed.id)}
                disabled={isDeletingId === feed.id}
              >
                {isDeletingId === feed.id ? (
                  <span className="flex items-center gap-1">
                    <Spinner size="sm" />
                  </span>
                ) : (
                  '删除'
                )}
              </Button>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
};
