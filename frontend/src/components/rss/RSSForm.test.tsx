import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { debounce } from './debounce';

describe('debounce', () => {
  beforeEach(() => {
    vi.useFakeTimers();
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it('应该延迟执行函数', () => {
    const mockFn = vi.fn();
    const debouncedFn = debounce(mockFn, 100);

    debouncedFn();
    expect(mockFn).not.toHaveBeenCalled();

    vi.advanceTimersByTime(50);
    expect(mockFn).not.toHaveBeenCalled();

    vi.advanceTimersByTime(50);
    expect(mockFn).toHaveBeenCalledTimes(1);
  });

  it('应该只执行最后一次调用', () => {
    const mockFn = vi.fn();
    const debouncedFn = debounce(mockFn, 100);

    debouncedFn();
    debouncedFn();
    debouncedFn();

    expect(mockFn).not.toHaveBeenCalled();

    vi.advanceTimersByTime(100);
    expect(mockFn).toHaveBeenCalledTimes(1);
  });

  it('应该传递正确的参数', () => {
    const mockFn = vi.fn();
    const debouncedFn = debounce(mockFn, 100);

    debouncedFn('test', 123);

    vi.advanceTimersByTime(100);
    expect(mockFn).toHaveBeenCalledWith('test', 123);
  });

  it('应该保持正确的this上下文', () => {
    const context = { value: 42 };
    const mockFn = vi.fn(function (this: typeof context) {
      return this.value;
    });
    const debouncedFn = debounce(mockFn.bind(context), 100);

    debouncedFn();
    vi.advanceTimersByTime(100);

    expect(mockFn).toHaveBeenCalled();
    expect(mockFn.mock.results[0].value).toBe(42);
  });
});
