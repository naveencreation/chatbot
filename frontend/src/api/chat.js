import apiClient from './client';

export async function sendChatMessage({ query, sessionId }) {
  const response = await apiClient.post('/api/v1/chat', {
    query,
    session_id: sessionId || null,
  });
  return response.data;
}

export async function fetchDocuments() {
  const response = await apiClient.get('/api/v1/documents');
  return response.data;
}

export async function deleteDocument(documentId) {
  const response = await apiClient.delete(`/api/v1/documents/${documentId}`);
  return response.data;
}

export async function ingestDocument(file) {
  const formData = new FormData();
  formData.append('file', file);
  const response = await apiClient.post('/api/v1/ingest', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return response.data;
}

export async function checkHealth() {
  const response = await apiClient.get('/api/v1/health');
  return response.data;
}
