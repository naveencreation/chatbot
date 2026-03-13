import React, { Suspense } from 'react';
import { FileText, ExternalLink } from 'lucide-react';

// lazy load heavy components
const ReactMarkdown = React.lazy(() => import('react-markdown'));
const SyntaxHighlighter = React.lazy(() => import('react-syntax-highlighter'));

function TypingDots() {
  return (
    <div className="flex items-center gap-1 py-1">
      {[0, 1, 2].map((i) => (
        <span
          key={i}
          className="block w-2 h-2 rounded-full bg-brand-600 opacity-60"
          style={{
            animation: 'bounce 1.2s infinite',
            animationDelay: `${i * 0.2}s`,
          }}
        />
      ))}
    </div>
  );
}

export default function ChatMessage({ message, isTyping }) {
  const isUser = message?.role === 'user';

  if (isTyping) {
    return (
      <div className="flex justify-start mb-3">
        <div className="max-w-[80%] rounded-2xl rounded-tl-sm px-4 py-3 bg-white border border-gray-100 shadow-sm">
          <TypingDots />
        </div>
      </div>
    );
  }

  return (
    <div className={`flex mb-3 ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div
        className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
          isUser
            ? 'bg-brand-600 text-white rounded-tr-sm'
            : 'bg-white text-gray-800 border border-gray-100 shadow-sm rounded-tl-sm'
        }`}
      >
        <Suspense fallback={<p className="text-xs text-gray-400">Loading...</p>}>
          <ReactMarkdown>{message.content}</ReactMarkdown>
        </Suspense>

        {!isUser && message.sources && message.sources.length > 0 && (
          <div className="mt-3 pt-3 border-t border-gray-100">
            <p className="text-xs font-semibold text-gray-400 uppercase tracking-wide mb-2">Sources</p>
            <div className="flex flex-col gap-1.5">
              {message.sources.map((source, idx) => (
                <div
                  key={idx}
                  className="flex items-start gap-2 text-xs text-gray-500 bg-gray-50 rounded-lg px-2 py-1.5"
                >
                  <FileText className="w-3 h-3 mt-0.5 text-brand-600 flex-shrink-0" />
                  <span className="truncate">
                    <span className="font-medium text-gray-700">{source.document_name}</span>
                    {' — chunk '}{source.chunk_index}
                    {' ('}{Math.round(source.score * 100)}{'% match)'}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
