# Personal AI Researcher

This is the final product built in **Episode 7** of the *Beyond the Prompt: Building AI Foundations* series.

It connects a local vector database, a Python orchestrator, a React frontend, and the Gemini 1.5 Flash LLM into a complete, working Personal AI Researcher.

## Architecture

```text
User
 ↓
React Frontend (Vite)
 ↓
FastAPI Backend (main.py)
 ↓
Orchestrator (rag_engine.py)
 ↓
ChromaDB Semantic Retrieval
 ↓
Relevant Context
 ↓
Google Gemini API
 ↓
Answer
```

## Setup Instructions

### 1. Backend

Navigate to the backend directory:
```bash
cd backend
```

Install dependencies:
```bash
pip install -r requirements.txt
```

Set up your API Key:
1. Copy `.env.example` to `.env`.
2. Add your `GEMINI_API_KEY`. (Get one from Google AI Studio).

Start the server:
```bash
uvicorn main:app --port 8000
```
*The backend will run on http://localhost:8000*

### 2. Frontend

Open a new terminal window and navigate to the frontend directory:
```bash
cd backend/frontend
```

Install dependencies:
```bash
npm install
```

Start the development server:
```bash
npm run dev
```
*The frontend will run on http://localhost:5173*

## Security Note

**Never commit your `.env` file.** The frontend communicates with the backend locally, keeping the Gemini API key secure on the server side. Never place the Gemini API key in the React code.
