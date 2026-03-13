# AI Knowledge Assistant

A RAG-based conversational documentation system.

## Project Structure

```
ai-knowledge-assistant/
├── backend/          # FastAPI application, Qdrant, embeddings, LLM
│   ├── app/
│   ├── tests/
│   ├── requirements.txt
│   ├── Dockerfile
│   └── docker-compose.yml
└── frontend/         # React sample app + embeddable chat widget
    ├── src/
    ├── public/
    └── widget/
```

## Quickstart

### Backend
```bash
cd backend
cp .env.example .env
docker-compose up -d
source venv/bin/activate
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Embed the widget in any page
```html
<script>
  window.KnowledgeWidgetConfig = {
    apiUrl: "http://localhost:8000",
    title: "AI Assistant",
    primaryColor: "#1A56DB"
  };
</script>
<script src="/widget/chat-widget.js"></script>
```
