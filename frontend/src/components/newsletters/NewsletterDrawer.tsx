import React, { useState, useEffect, useRef, useCallback } from 'react';
import { Newsletter } from '../../types';
import { newsletterService } from '../../services/newsletterService';
import { Drawer } from './Drawer';
import { NewsletterCard } from './NewsletterCard';
import { Spinner } from '../common';

interface NewsletterDrawerProps {
  isOpen: boolean;
  onClose: () => void;
}

export const NewsletterDrawer: React.FC<NewsletterDrawerProps> = ({ isOpen, onClose }) => {
  const [newsletters, setNewsletters] = useState<Newsletter[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isLoadingMore, setIsLoadingMore] = useState(false);
  const [hasMore, setHasMore] = useState(true);
  const [nextCursor, setNextCursor] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [selectedNewsletter, setSelectedNewsletter] = useState<Newsletter | null>(null);
  
  const observerTarget = useRef<HTMLDivElement>(null);
  const observerRef = useRef<IntersectionObserver | null>(null);

  const fetchNewsletters = useCallback(async (cursor?: number) => {
    const isInitialLoad = !cursor;
    
    if (isInitialLoad) {
      setIsLoading(true);
    } else {
      setIsLoadingMore(true);
    }
    
    setError(null);
    
    try {
      const response = await newsletterService.getAll({
        cursor,
        per_page: 10,
        order: 'desc',
      });
      
      if (response.success && response.data) {
        if (isInitialLoad) {
          setNewsletters(response.data);
        } else {
          setNewsletters((prev) => [...prev, ...response.data!]);
        }
        
        setHasMore(response.pagination.has_more);
        setNextCursor(response.pagination.next_cursor || null);
      } else {
        setError(response.error || '加载历史简报失败');
      }
    } catch (err) {
      setError('加载历史简报时发生错误');
    } finally {
      setIsLoading(false);
      setIsLoadingMore(false);
    }
  }, []);

  useEffect(() => {
    if (isOpen) {
      setNewsletters([]);
      setNextCursor(null);
      setHasMore(true);
      setSelectedNewsletter(null);
      fetchNewsletters();
    }
  }, [isOpen, fetchNewsletters]);

  const loadMore = useCallback(() => {
    if (!isLoadingMore && hasMore && nextCursor) {
      fetchNewsletters(nextCursor);
    }
  }, [isLoadingMore, hasMore, nextCursor, fetchNewsletters]);

  useEffect(() => {
    if (!observerTarget.current || !isOpen) return;

    observerRef.current = new IntersectionObserver(
      (entries) => {
        if (entries[0].isIntersecting) {
          loadMore();
        }
      },
      { threshold: 0.1, rootMargin: '100px' }
    );

    observerRef.current.observe(observerTarget.current);

    return () => {
      if (observerRef.current) {
        observerRef.current.disconnect();
      }
    };
  }, [loadMore, isOpen]);

  const handleNewsletterClick = (newsletter: Newsletter) => {
    setSelectedNewsletter(newsletter);
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('zh-CN', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  return (
    <>
      <Drawer isOpen={isOpen} onClose={onClose} title="历史简报">
        <div className="p-4">
          {error && (
            <div className="p-3 bg-red-50 border border-red-200 rounded-md text-red-700 text-sm mb-4">
              {error}
              <button
                onClick={() => fetchNewsletters()}
                className="ml-2 underline hover:no-underline"
              >
                重试
              </button>
            </div>
          )}

          {isLoading && newsletters.length === 0 ? (
            <div className="flex items-center justify-center py-12">
              <Spinner size="lg" />
            </div>
          ) : newsletters.length === 0 ? (
            <div className="text-center py-12">
              <div className="w-16 h-16 mx-auto mb-4 bg-gray-100 rounded-full flex items-center justify-center">
                <svg className="w-8 h-8 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
                </svg>
              </div>
              <h3 className="text-lg font-medium text-gray-900 mb-1">暂无历史简报</h3>
              <p className="text-gray-500">历史简报将在发送后显示在这里</p>
            </div>
          ) : (
            <div className="space-y-4">
              <p className="text-sm text-gray-500 mb-2">
                共加载 {newsletters.length} 期简报
              </p>
              
              {newsletters.map((newsletter) => (
                <NewsletterCard
                  key={newsletter.id}
                  newsletter={newsletter}
                  onClick={() => handleNewsletterClick(newsletter)}
                />
              ))}
              
              {isLoadingMore && (
                <div className="flex items-center justify-center py-4">
                  <Spinner size="sm" />
                  <span className="ml-2 text-sm text-gray-500">加载更多...</span>
                </div>
              )}
              
              {!hasMore && newsletters.length > 0 && (
                <p className="text-center text-sm text-gray-400 py-4">
                  已加载全部简报
                </p>
              )}
              
              <div ref={observerTarget} className="h-1" />
            </div>
          )}
        </div>
      </Drawer>

      {selectedNewsletter && (
        <Drawer
          isOpen={true}
          onClose={() => setSelectedNewsletter(null)}
          title={selectedNewsletter.title}
        >
          <div className="p-4">
            {selectedNewsletter.cover_image && (
              <div className="mb-4 rounded-lg overflow-hidden">
                <img
                  src={selectedNewsletter.cover_image}
                  alt={selectedNewsletter.title}
                  className="w-full h-auto"
                  onError={(e) => {
                    (e.target as HTMLImageElement).style.display = 'none';
                  }}
                />
              </div>
            )}
            
            <div className="flex items-center gap-4 text-sm text-gray-500 mb-4">
              <span className="flex items-center gap-1">
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                </svg>
                {formatDate(selectedNewsletter.created_at)}
              </span>
              <span className="flex items-center gap-1">
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
                {selectedNewsletter.article_count} 篇文章
              </span>
            </div>
            
            <div className="bg-gray-50 rounded-lg p-4">
              <h4 className="font-medium text-gray-900 mb-2">摘要</h4>
              <p className="text-gray-700 leading-relaxed">
                {selectedNewsletter.summary}
              </p>
            </div>
            
            {selectedNewsletter.sent_at && (
              <p className="text-sm text-gray-400 mt-4">
                发送时间: {formatDate(selectedNewsletter.sent_at)}
              </p>
            )}
          </div>
        </Drawer>
      )}
    </>
  );
};
