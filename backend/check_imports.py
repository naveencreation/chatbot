import importlib
modules=[
 'app.core.config','app.core.logging','app.core.exceptions',
 'app.models.schemas','app.services.document_processor','app.services.embedding_service',
 'app.services.llm_service','app.services.conversation_service','app.db.qdrant_client',
 'app.api.routes.ingest','app.api.routes.chat','app.api.routes.documents','app.api.routes.health',
 'app.main'
]
for m in modules:
    try:
        importlib.import_module(m)
        print(m,'imported')
    except Exception as e:
        print(m,'FAILED',e)
