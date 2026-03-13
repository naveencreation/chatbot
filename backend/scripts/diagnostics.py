import sys
import httpx
import asyncio
from pathlib import Path
import tempfile

API_BASE = "http://localhost:8000/api/v1"

async def run_diagnostics():
    # avoid unicode emoji to prevent Windows encoding errors
    print("\nStarting Full Stack Diagnostics...\n")
    errors = 0

    # 1. Check API Health
    print("1. Testing API Health & Sub-services...")
    try:
        async with httpx.AsyncClient() as client:
            res = await client.get(f"{API_BASE}/health")
            if res.status_code == 200:
                data = res.json()
                print(f"   [OK] FastAPI is reachable (v{data.get('version')})")
                
                if data.get('qdrant_connected'):
                    print("   [OK] Qdrant Vector DB is connected and responding")
                else:
                    print("   [ERROR] Qdrant Vector DB connection FAILED")
                    errors += 1
                    
                if data.get('embedding_model_loaded'):
                    print("   [OK] Local Embedding Model loaded successfully")
                else:
                    print("   [ERROR] Local Embedding Model load FAILED")
                    errors += 1
            else:
                print(f"   ❌ API Health check failed with status {res.status_code}")
                errors += 1
    except Exception as e:
        print(f"   [ERROR] API is completely unreachable: {e}")
        return

    # 2. Test Ingestion Flow
    print("\n2. Testing File Ingestion Flow...")
    test_doc_id = None
    with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
        f.write(b"This is a diagnostic test document stating that the sky color is neon purple today.")
        temp_path = f.name

    try:
        async with httpx.AsyncClient() as client:
            with open(temp_path, "rb") as f:
                files = {"file": ("diagnostic.txt", f, "text/plain")}
                res = await client.post(f"{API_BASE}/ingest", files=files)
                if res.status_code == 200:
                    data = res.json()
                    test_doc_id = data.get("document_id")
                    print(f"   [OK] File ingested successfully (Generated Doc ID: {test_doc_id})")
                else:
                    print(f"   [ERROR] File ingestion FAILED: {res.text}")
                    errors += 1
    except Exception as e:
        print(f"   ❌ File ingestion request threw an exception: {e}")
        errors += 1

    # 3. Test Retrieval and LLM (Gemini) Flow
    print("\n3. Testing Retrieval & Gemini LLM Flow...")
    if test_doc_id:
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                payload = {"query": "What color is the sky today according to the documents?"}
                res = await client.post(f"{API_BASE}/chat", json=payload)
                if res.status_code == 200:
                    data = res.json()
                    answer = data.get("answer", "")
                    sources = data.get("sources", [])
                    
                    if "neon purple" in answer.lower():
                        print("   [OK] Gemini LLM generated accurate grounded answer.")
                    else:
                        print(f"   [WARN] Gemini LLM answered, but didn't use context properly. Answer: {answer}")
                        
                    if len(sources) > 0 and sources[0].get('document_name') == "diagnostic.txt":
                        print("   [OK] Qdrant successfully retrieved the correct chunk.")
                    else:
                        print("   [ERROR] Retrieval failed to return the correct diagnostic chunk.")
                        errors += 1
                else:
                    print(f"   [ERROR] Chat request FAILED (Gemini or Retrieval error): {res.text}")
                    errors += 1
        except Exception as e:
            print(f"   [ERROR] Chat request threw an exception: {e}")
            errors += 1
            
        # 4. Cleanup
        print("\n4. Cleaning up diagnostic data...")
        try:
            async with httpx.AsyncClient() as client:
                res = await client.delete(f"{API_BASE}/documents/{test_doc_id}")
                if res.status_code == 200:
                    print("   [OK] Cleanup successful.")
                else:
                    print(f"   [WARN] Cleanup failed: {res.text}")
        except Exception as e:
            print(f"   [WARN] Cleanup exception: {e}")
    else:
        print("   Skipping Chat and Cleanup tests because ingestion failed.")

    # Cleanup local temp file
    Path(temp_path).unlink(missing_ok=True)

    print("\n== Diagnostic Summary ==")
    if errors == 0:
        print("ALL SYSTEMS NOMINAL. The full RAG pipeline is working perfectly.")
    else:
        print(f"DETECTED {errors} ERROR(S). Check the logs of the failing subsystem.")

if __name__ == "__main__":
    asyncio.run(run_diagnostics())
