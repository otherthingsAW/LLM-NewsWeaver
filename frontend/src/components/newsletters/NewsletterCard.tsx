import React from 'react';
import { Newsletter } from '../../types';

interface NewsletterCardProps {
  newsletter: Newsletter;
  onClick?: () => void;
}

export const NewsletterCard: React.FC<NewsletterCardProps> = ({ newsletter, onClick }) => {
  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('zh-CN', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
    });
  };

  return (
    <div
      onClick={onClick}
      className={`
        bg-white rounded-lg border border-gray-200 overflow-hidden
        transition-all duration-200 shadow-sm
        ${onClick ? 'cursor-pointer hover:shadow-md hover:border-blue-300' : ''}
      `}
    >
      {newsletter.cover_image && (
        <div className="relative h-40 overflow-hidden bg-gray-100">
          <img
            src={newsletter.cover_image}
            alt={newsletter.title}
            className="w-full h-full object-cover"
            onError={(e) => {
              (e.target as HTMLImageElement).style.display = 'none';
            }}
          />
        </div>
      )}
      
      <div className="p-4">
        <h4 className="font-semibold text-gray-900 text-sm mb-2 line-clamp-2">
          {newsletter.title}
        </h4>
        
        <p className="text-gray-600 text-xs mb-3 line-clamp-3">
          {newsletter.summary}
        </p>
        
        <div className="flex items-center justify-between text-xs text-gray-500">
          <span className="flex items-center gap-1">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            {newsletter.article_count} 篇文章
          </span>
          
          <span>{formatDate(newsletter.created_at)}</span>
        </div>
      </div>
    </div>
  );
};
