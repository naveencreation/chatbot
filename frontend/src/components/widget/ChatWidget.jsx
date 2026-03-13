import React, { useState } from 'react';
import { MessageCircle, X } from 'lucide-react';
import ChatWindow from './ChatWindow';
import { useChat } from '../../hooks/useChat';

export default function ChatWidget({ title, position }) {
  const [isOpen, setIsOpen] = useState(false);
  const { messages, isLoading, error, sendMessage, clearMessages } = useChat();

  const positionClasses = position === 'bottom-left'
    ? 'bottom-6 left-6'
    : 'bottom-6 right-6';

  return (
    <div className={`fixed ${positionClasses} z-50 flex flex-col items-end gap-3`}>
      {/* Chat Window */}
      {isOpen && (
        <div
          className="mb-1"
          style={{
            animation: 'slideUp 0.25s cubic-bezier(0.16, 1, 0.3, 1)',
          }}
        >
          <ChatWindow
            messages={messages}
            isLoading={isLoading}
            error={error}
            onSend={sendMessage}
            onClose={() => setIsOpen(false)}
            onClear={clearMessages}
            title={title}
          />
        </div>
      )}

      {/* Badge Button */}
      <button
        onClick={() => setIsOpen((prev) => !prev)}
        className="w-14 h-14 rounded-full bg-brand-600 text-white shadow-lg hover:bg-brand-700 hover:shadow-xl active:scale-95 transition-all flex items-center justify-center"
        aria-label={isOpen ? 'Close chat' : 'Open chat'}
      >
        {isOpen
          ? <X className="w-6 h-6" />
          : <MessageCircle className="w-6 h-6" />}
      </button>

      <style>{`\n        @keyframes slideUp {\n          from { opacity: 0; transform: translateY(16px) scale(0.97); }\n          to   { opacity: 1; transform: translateY(0)   scale(1); }\n        }\n        @keyframes bounce {\n          0%, 80%, 100% { transform: scaleY(1); }\n          40% { transform: scaleY(1.4); }\n        }\n      `}</style>
    </div>
  );
}
