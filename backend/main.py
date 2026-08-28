import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
import google.generativeai as genai
from rag_engine import engine

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Personal AI Researcher",
    version="1.0.0"
)

# Configure CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allowing all origins for local frontend testing
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class DocumentPayload(BaseModel):
    text: str

class QueryPayload(BaseModel):
    question: str

import time

# Simple in-memory caches to speed up requests
_qa_cache = {}
_gemini_model = None
_api_configured = False

@app.get("/health")
async def health_check():
    return {"status": "online"}

@app.post("/upload")
async def upload_document(payload: DocumentPayload):
    if not payload.text.strip():
        raise HTTPException(status_code=400, detail="Document text cannot be empty.")
    
    # Invalidate cache when new knowledge is added
    _qa_cache.clear()
    
    doc_id = engine.add_document(text=payload.text)
    return {"status": "success", "doc_id": doc_id}

@app.post("/ask")
async def ask_question(payload: QueryPayload):
    start_total = time.time()
    question = payload.question.strip()
    
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
        
    # 1. Cache Check
    if question in _qa_cache:
        elapsed = (time.time() - start_total) * 1000
        print(f"[ASK] Cache Hit | Total: {elapsed:.2f} ms")
        return _qa_cache[question]
        
    # 2. Global Model Initialization (Only happens once)
    global _api_configured, _gemini_model
    if not _api_configured:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key or api_key == "your_gemini_api_key_here":
            raise HTTPException(status_code=500, detail="GEMINI_API_KEY is not configured on the server.")
        genai.configure(api_key=api_key)
        _api_configured = True
        
    if _gemini_model is None:
        _gemini_model = genai.GenerativeModel("gemini-flash-latest")

    # 3. Retrieval
    t0 = time.time()
    relevant_context = engine.query(user_question=question)
    t1 = time.time()
    retrieval_ms = (t1 - t0) * 1000
    
    if relevant_context:
        prompt = f"Context information is below.\n---------------------\n{relevant_context}\n---------------------\nGiven the context information, answer the following question: {question}"
    else:
        prompt = question

    # 4. Generation
    t2 = time.time()
    try:
        response = _gemini_model.generate_content(prompt)
        answer = response.text
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM generation failed: {str(e)}")
    t3 = time.time()
    gemini_ms = (t3 - t2) * 1000
    
    result = {
        "question": question,
        "context_retrieved": relevant_context,
        "answer": answer
    }
    
    # Store in cache
    _qa_cache[question] = result
    
    total_ms = (time.time() - start_total) * 1000
    print(f"[ASK] Retrieval: {retrieval_ms:.2f} ms | Gemini: {gemini_ms:.2f} ms | Total: {total_ms:.2f} ms")
    
    return result
