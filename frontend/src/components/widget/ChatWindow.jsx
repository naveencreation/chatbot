import React, { useEffect, useRef } from 'react';
import { X, Trash2, BookOpen } from 'lucide-react';
import ChatMessage from './ChatMessage';
import ChatInput from './ChatInput';
import { FixedSizeList as List } from 'react-window';

export default function ChatWindow({ messages, isLoading, error, onSend, onClose, onClear, title }) {
  const bottomRef = useRef(null);
  const listRef = useRef(null);

  useEffect(() => {
    // scroll to bottom when new messages arrive
    if (listRef.current && messages.length > 0) {
      listRef.current.scrollToItem(messages.length - 1, 'end');
    } else if (bottomRef.current) {
      // fallback if not using virtualization
      bottomRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages, isLoading]);

  return (
    <div
      className="flex flex-col bg-gray-50 rounded-2xl shadow-2xl overflow-hidden"
      style={{ width: '380px', height: '560px' }}
    >
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3.5 bg-brand-600">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-xl bg-white/20 flex items-center justify-center">
            <BookOpen className="w-4 h-4 text-white" />
          </div>
          <div>
            <p className="text-sm font-semibold text-white leading-tight">{title || 'AI Assistant'}</p>
            <p className="text-xs text-blue-200">Powered by RAG</p>
          </div>
        </div>
        <div className="flex items-center gap-1">
          <button
            onClick={onClear}
            className="p-1.5 rounded-lg hover:bg-white/20 text-white/70 hover:text-white transition-colors"
            title="Clear conversation"
            aria-label="Clear conversation"
          >
            <Trash2 className="w-4 h-4" />
          </button>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg hover:bg-white/20 text-white/70 hover:text-white transition-colors"
            title="Close chat"
            aria-label="Close chat"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-hidden px-3 py-4">
        {messages.length === 0 && !isLoading && (
          <div className="flex flex-col items-center justify-center h-full text-center px-6">
            <div className="w-12 h-12 rounded-2xl bg-brand-100 flex items-center justify-center mb-3">
              <BookOpen className="w-6 h-6 text-brand-600" />
            </div>
            <p className="text-sm font-medium text-gray-700">Ask me anything</p>
            <p className="text-xs text-gray-400 mt-1">I'll search through the knowledge base and find relevant answers for you.</p>
          </div>
        )}

        {messages.length > 0 && (
          <List
            height={400}
            itemCount={messages.length}
            itemSize={70}
            width="100%"
            className="space-y-1"
            ref={listRef}
          >
            {({ index, style }) => {
              const msg = messages[index];
              return (
                <div style={style}>
                  <ChatMessage key={msg.id} message={msg} />
                </div>
              );
            }}
          </List>
        )}

        {isLoading && <ChatMessage isTyping />}

        {error && (
          <div className="mx-1 px-3 py-2.5 rounded-xl bg-red-50 border border-red-100 text-xs text-red-600">
            {error}
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <ChatInput onSend={onSend} isLoading={isLoading} />
    </div>
  );
}
