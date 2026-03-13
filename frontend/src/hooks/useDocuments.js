import { useState, useEffect, useCallback } from 'react';
import { fetchDocuments, deleteDocument, ingestDocument } from '../api/chat';

export function useDocuments() {
  const [documents, setDocuments] = useState([]);
  const [total, setTotal] = useState(0);
  const [isLoading, setIsLoading] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState(null);
  const [uploadSuccess, setUploadSuccess] = useState(null);

  const loadDocuments = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await fetchDocuments();
      setDocuments(data.documents || []);
      setTotal(data.total || 0);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    loadDocuments();
  }, [loadDocuments]);

  const uploadDocument = useCallback(async (file) => {
    setIsUploading(true);
    setError(null);
    setUploadSuccess(null);
    try {
      const data = await ingestDocument(file);
      setUploadSuccess(data.message);
      await loadDocuments();
    } catch (err) {
      setError(err.message);
    } finally {
      setIsUploading(false);
    }
  }, [loadDocuments]);

  const removeDocument = useCallback(async (documentId) => {
    setError(null);
    try {
      await deleteDocument(documentId);
      setDocuments((prev) => prev.filter((d) => d.document_id !== documentId));
      setTotal((prev) => prev - 1);
    } catch (err) {
      setError(err.message);
    }
  }, []);

  return {
    documents,
    total,
    isLoading,
    isUploading,
    error,
    uploadSuccess,
    uploadDocument,
    removeDocument,
    reload: loadDocuments,
  };
}
