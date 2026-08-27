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

@app.get("/health")
async def health_check():
    return {"status": "online"}

@app.post("/upload")
async def upload_document(payload: DocumentPayload):
    if not payload.text.strip():
        raise HTTPException(status_code=400, detail="Document text cannot be empty.")
    
    doc_id = engine.add_document(text=payload.text)
    
    return {
        "status": "success", 
        "doc_id": doc_id
    }

@app.post("/ask")
async def ask_question(payload: QueryPayload):
    if not payload.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
        
    # Verify API key is present
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_gemini_api_key_here":
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY is not configured on the server.")

    genai.configure(api_key=api_key)
        
    # Step 1: Retrieve relevant context from ChromaDB
    relevant_context = engine.query(user_question=payload.question)
    
    # Step 2: Construct the LLM prompt
    if relevant_context:
        prompt = f"Context information is below.\n---------------------\n{relevant_context}\n---------------------\nGiven the context information, answer the following question: {payload.question}"
    else:
        prompt = payload.question

    # Step 3: Generate the answer using Gemini
    try:
        model = genai.GenerativeModel("gemini-flash-latest")
        response = model.generate_content(prompt)
        answer = response.text
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM generation failed: {str(e)}")
    
    return {
        "question": payload.question,
        "context_retrieved": relevant_context,
        "answer": answer
    }
