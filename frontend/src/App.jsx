import React from 'react';
import DocumentManager from './components/demo/DocumentManager';
import HealthBadge from './components/demo/HealthBadge';
import ChatWidget from './components/widget/ChatWidget';
import { BookOpen, Code2, Zap } from 'lucide-react';

export default function App() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50">
      {/* Top nav */}
      <header className="border-b border-white/60 bg-white/70 backdrop-blur-sm sticky top-0 z-10">
        <div className="max-w-5xl mx-auto px-6 py-3.5 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-xl bg-brand-600 flex items-center justify-center">
              <BookOpen className="w-4 h-4 text-white" />
            </div>
            <span className="text-sm font-semibold text-gray-900">AI Knowledge Assistant</span>
          </div>
          <HealthBadge />
        </div>
      </header>

      {/* Hero */}
      <section className="max-w-5xl mx-auto px-6 pt-14 pb-10">
        <div className="max-w-2xl">
          <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-brand-100 text-brand-600 text-xs font-semibold mb-5">
            <Zap className="w-3 h-3" />
            RAG-Powered Documentation Search
          </div>
          <h1 className="text-4xl font-bold text-gray-900 leading-tight tracking-tight">
            Ask anything about<br />your documentation.
          </h1>
          <p className="mt-4 text-base text-gray-500 leading-relaxed">
            Upload your PDFs, guides, or knowledge base articles. Then use the chat widget in the bottom-right corner to ask questions in plain language.
          </p>
        </div>
      </section>

      {/* Main content */}
      <main className="max-w-5xl mx-auto px-6 pb-24">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">

          {/* Left: Document manager */}
          <DocumentManager />

          {/* Right: Integration guide */}
          <div className="flex flex-col gap-5">
            <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-5">
              <div className="flex items-center gap-2.5 mb-4">
                <div className="w-7 h-7 rounded-lg bg-indigo-50 flex items-center justify-center">
                  <Code2 className="w-4 h-4 text-indigo-500" />
                </div>
                <h2 className="text-sm font-semibold text-gray-900">Embed on any page</h2>
              </div>
              <p className="text-xs text-gray-500 mb-4 leading-relaxed">
                Copy the two script tags below into the <code className="font-mono bg-gray-100 px-1 py-0.5 rounded text-gray-700">&lt;body&gt;</code> of any HTML page to add the chat widget. No build step or npm install required on the host page.
              </p>
              <pre className="bg-gray-900 text-green-300 text-xs rounded-xl p-4 overflow-x-auto leading-relaxed font-mono">
                <code>{`<script>
  window.KnowledgeWidgetConfig = {
    apiUrl: "http://localhost:8000",
    title: "AI Assistant",
    primaryColor: "#1A56DB"
  };
</script>
<script src="/widget/chat-widget.js"></script>`}</code>
              </pre>
            </div>

            <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-5">
              <h2 className="text-sm font-semibold text-gray-900 mb-3">How it works</h2>
              <ol className="space-y-3">
                {[
                  ['Upload documents', 'PDFs, TXT, MD, or HTML files are chunked, embedded, and stored in Qdrant.'],
                  ['Ask a question', 'Your query is embedded and matched against document chunks by cosine similarity.'],
                  ['Grounded answer', 'The top matching chunks are sent to Gemini Flash which answers only from that context.'],
                  ['Source references', 'Every answer shows which document and chunk it came from.'],
                ].map(([title, desc], i) => (
                  <li key={i} className="flex gap-3">
                    <span className="flex-shrink-0 w-5 h-5 rounded-full bg-brand-100 text-brand-600 text-xs font-bold flex items-center justify-center mt-0.5">{i + 1}</span>
                    <div>
                      <p className="text-xs font-semibold text-gray-800">{title}</p>
                      <p className="text-xs text-gray-400 mt-0.5 leading-relaxed">{desc}</p>
                    </div>
                  </li>
                ))}
              </ol>
            </div>
          </div>
        </div>
      </main>

      {/* Floating chat widget */}
      <ChatWidget title="AI Knowledge Assistant" position="bottom-right" />
    </div>
  );
}
