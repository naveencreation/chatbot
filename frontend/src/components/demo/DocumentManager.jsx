import React, { useRef } from 'react';
import { Upload, Trash2, FileText, RefreshCw, CheckCircle, AlertCircle, Loader } from 'lucide-react';
import { useDocuments } from '../../hooks/useDocuments';

export default function DocumentManager() {
  const { documents, total, isLoading, isUploading, error, uploadSuccess, uploadDocument, removeDocument, reload } = useDocuments();
  const fileInputRef = useRef(null);

  const handleFileChange = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    await uploadDocument(file);
    e.target.value = '';
  };

  return (
    <div className="bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between px-5 py-4 border-b border-gray-100">
        <div>
          <h2 className="text-sm font-semibold text-gray-900">Knowledge Base</h2>
          <p className="text-xs text-gray-400 mt-0.5">{total} document{total !== 1 ? 's' : ''} indexed</p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={reload}
            disabled={isLoading}
            className="p-2 rounded-lg hover:bg-gray-50 text-gray-400 hover:text-gray-600 transition-colors disabled:opacity-40"
            aria-label="Refresh documents"
          >
            <RefreshCw className={`w-4 h-4 ${isLoading ? 'animate-spin' : ''}`} />
          </button>
          <button
            onClick={() => fileInputRef.current?.click()}
            disabled={isUploading}
            className="flex items-center gap-2 px-3 py-2 rounded-xl bg-brand-600 text-white text-xs font-medium hover:bg-brand-700 transition-colors disabled:opacity-50"
          >
            {isUploading
              ? <Loader className="w-3.5 h-3.5 animate-spin" />
              : <Upload className="w-3.5 h-3.5" />}
            {isUploading ? 'Uploading...' : 'Upload'}
          </button>
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,.txt,.md,.html"
            onChange={handleFileChange}
            className="hidden"
          />
        </div>
      </div>

      {/* Feedback banners */}
      {uploadSuccess && (
        <div className="flex items-center gap-2 mx-4 mt-3 px-3 py-2 bg-green-50 border border-green-100 rounded-xl text-xs text-green-700">
          <CheckCircle className="w-3.5 h-3.5 flex-shrink-0" />
          {uploadSuccess}
        </div>
      )}
      {error && (
        <div className="flex items-center gap-2 mx-4 mt-3 px-3 py-2 bg-red-50 border border-red-100 rounded-xl text-xs text-red-600">
          <AlertCircle className="w-3.5 h-3.5 flex-shrink-0" />
          {error}
        </div>
      )}

      {/* Document list */}
      <div className="divide-y divide-gray-50">
        {isLoading && documents.length === 0 && (
          <div className="flex items-center justify-center py-12">
            <Loader className="w-5 h-5 animate-spin text-brand-600" />
          </div>
        )}

        {!isLoading && documents.length === 0 && (
          <div className="flex flex-col items-center justify-center py-12 text-center px-6">
            <FileText className="w-8 h-8 text-gray-200 mb-2" />
            <p className="text-sm text-gray-400">No documents yet.</p>
            <p className="text-xs text-gray-300 mt-1">Upload a PDF, TXT, MD or HTML file to get started.</p>
          </div>
        )}

        {documents.map((doc) => (
          <div key={doc.document_id} className="flex items-center gap-3 px-5 py-3 hover:bg-gray-50 transition-colors group">
            <div className="w-8 h-8 rounded-lg bg-brand-50 flex items-center justify-center flex-shrink-0">
              <FileText className="w-4 h-4 text-brand-600" />
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-gray-800 truncate">{doc.filename}</p>
              <p className="text-xs text-gray-400 mt-0.5 uppercase tracking-wide">{doc.file_type}</p>
            </div>
            <button
              onClick={() => removeDocument(doc.document_id)}
              className="p-1.5 rounded-lg text-gray-300 hover:text-red-500 hover:bg-red-50 opacity-0 group-hover:opacity-100 transition-all"
              aria-label={`Delete ${doc.filename}`}
            >
              <Trash2 className="w-3.5 h-3.5" />
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
