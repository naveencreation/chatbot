import { renderHook, act } from '@testing-library/react';
import { useChat } from '../useChat';
import * as chatApi from '../../api/chat';
import { vi } from 'vitest';

// Mock the API call
vi.mock('../../api/chat');

describe('useChat hook', () => {
  beforeEach(() => {
    sessionStorage.clear();
    vi.clearAllMocks();
  });

  it('initializes with empty state', () => {
    const { result } = renderHook(() => useChat());
    expect(result.current.messages).toEqual([]);
    expect(result.current.isLoading).toBe(false);
    expect(result.current.error).toBe(null);
  });

  it('handles sending a message successfully', async () => {
    chatApi.sendChatMessage.mockResolvedValue({
      answer: 'Mocked response',
      session_id: 'session-123',
      sources: []
    });

    const { result } = renderHook(() => useChat());
    
    await act(async () => {
      await result.current.sendMessage('Hello');
    });

    // 1 user message, 1 assistant message
    expect(result.current.messages.length).toBe(2);
    expect(result.current.messages[0].content).toBe('Hello');
    expect(result.current.messages[1].content).toBe('Mocked response');
    expect(result.current.sessionId).toBe('session-123');
  });
});
