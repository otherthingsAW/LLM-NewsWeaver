import React, { useState, useEffect, useCallback } from 'react';
import { RSSFeed } from '../../types';
import { rssService } from '../../services/rssService';
import { RSSList } from './RSSList';
import { RSSForm } from './RSSForm';
import { Modal } from '../common';
import { Button, Spinner } from '../common';
import { debounce } from '../../utils';

export const RSSManager: React.FC = () => {
  const [feeds, setFeeds] = useState<RSSFeed[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [isDeletingId, setIsDeletingId] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [filteredFeeds, setFilteredFeeds] = useState<RSSFeed[]>([]);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingFeed, setEditingFeed] = useState<RSSFeed | null>(null);
  const [formError, setFormError] = useState<string | null>(null);

  const fetchFeeds = async () => {
    setIsLoading(true);
    setError(null);
    
    try {
      const response = await rssService.getAll();
      if (response.success && response.data) {
        setFeeds(response.data);
        setFilteredFeeds(response.data);
      } else {
        setError(response.error || '加载RSS源失败');
      }
    } catch (err) {
      setError('加载RSS源时发生错误');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchFeeds();
  }, []);

  const handleSearch = useCallback(
    debounce((term: string) => {
      const filtered = feeds.filter(
        (feed) =>
          feed.name.toLowerCase().includes(term.toLowerCase()) ||
          feed.url.toLowerCase().includes(term.toLowerCase())
      );
      setFilteredFeeds(filtered);
    }, 300),
    [feeds]
  );

  useEffect(() => {
    handleSearch(searchTerm);
  }, [searchTerm, handleSearch]);

  const handleAddClick = () => {
    setEditingFeed(null);
    setFormError(null);
    setIsModalOpen(true);
  };

  const handleEditClick = (feed: RSSFeed) => {
    setEditingFeed(feed);
    setFormError(null);
    setIsModalOpen(true);
  };

  const handleCloseModal = () => {
    setIsModalOpen(false);
    setEditingFeed(null);
    setFormError(null);
  };

  const handleSubmit = async (data: {
    name: string;
    url: string;
    description?: string;
    is_active: boolean;
  }) => {
    setIsSaving(true);
    setFormError(null);
    
    try {
      let response;
      
      if (editingFeed) {
        response = await rssService.update(editingFeed.id, data);
      } else {
        response = await rssService.create(data);
      }
      
      if (response.success) {
        handleCloseModal();
        fetchFeeds();
      } else {
        setFormError(response.error || '保存失败');
      }
    } catch (err) {
      setFormError('保存时发生错误');
    } finally {
      setIsSaving(false);
    }
  };

  const handleDelete = async (feedId: number) => {
    if (!window.confirm('确定要删除这个RSS源吗？')) {
      return;
    }
    
    setIsDeletingId(feedId);
    
    try {
      const response = await rssService.delete(feedId);
      if (response.success) {
        fetchFeeds();
      } else {
        setError(response.error || '删除失败');
      }
    } catch (err) {
      setError('删除时发生错误');
    } finally {
      setIsDeletingId(null);
    }
  };

  const handleToggleActive = async (feedId: number, isActive: boolean) => {
    const feed = feeds.find((f) => f.id === feedId);
    if (!feed) return;
    
    try {
      const response = await rssService.update(feedId, { is_active: isActive });
      if (response.success) {
        fetchFeeds();
      }
    } catch (err) {
      // Ignore error, will be reflected in next fetch
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row gap-4 justify-between items-start sm:items-center">
        <div className="relative flex-1 max-w-md w-full">
          <svg
            className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
            />
          </svg>
          <input
            type="text"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            placeholder="搜索RSS源..."
            className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition-all"
          />
        </div>
        <Button onClick={handleAddClick}>
          添加RSS源
        </Button>
      </div>

      {error && (
        <div className="p-3 bg-red-50 border border-red-200 rounded-md text-red-700 text-sm">
          {error}
        </div>
      )}

      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">
          RSS 订阅源
          <span className="ml-2 text-sm font-normal text-gray-500">
            ({filteredFeeds.length} 个)
          </span>
        </h3>
        <RSSList
          feeds={filteredFeeds}
          isLoading={isLoading}
          onEdit={handleEditClick}
          onDelete={handleDelete}
          onToggleActive={handleToggleActive}
          isDeletingId={isDeletingId}
        />
      </div>

      <Modal
        isOpen={isModalOpen}
        onClose={handleCloseModal}
        title={editingFeed ? '编辑RSS源' : '添加RSS源'}
      >
        <RSSForm
          initialData={editingFeed}
          onSubmit={handleSubmit}
          onCancel={handleCloseModal}
          isLoading={isSaving}
          error={formError}
        />
      </Modal>
    </div>
  );
};
