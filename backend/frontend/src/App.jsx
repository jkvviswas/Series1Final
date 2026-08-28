import { useState, useEffect } from 'react';
import './App.css';

import logoIcon from './assets/logo-icon.svg';

const API_URL = import.meta.env.VITE_API_URL || 'https://personal-ai-researcher-api.onrender.com';

export default function App() {
  const [backendStatus, setBackendStatus] = useState('Checking...');
  const [isOnline, setIsOnline] = useState(false);

  useEffect(() => {
    const checkHealth = async () => {
      try {
        const res = await fetch(`${API_URL}/health`);
        if (res.ok) {
          setBackendStatus('Backend Connected');
          setIsOnline(true);
        } else {
          setBackendStatus('Backend Offline');
          setIsOnline(false);
        }
      } catch (error) {
        setBackendStatus('Backend Offline');
        setIsOnline(false);
      }
    };
    
    checkHealth();
    const interval = setInterval(checkHealth, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="app-container">
      <header className="header">
        <div className="header-brand">
          <img src={logoIcon} alt="Personal AI Researcher Logo" className="header-logo" />
          <div className="header-title-group">
            <h1>Personal <span className="header-title-accent">AI</span> Researcher</h1>
            <span className="header-tagline">Knowledge Retrieval Engine</span>
          </div>
        </div>
        <div className="header-status-container">
          <span className="header-subtitle">AI Research Workspace</span>
          <span className={`header-status ${isOnline ? 'online' : 'offline'}`}>
            ● {backendStatus}
          </span>
        </div>
      </header>
      <main className="workspace">
        <KnowledgeSection />
        <ResearchSection />
      </main>
    </div>
  );
}

function KnowledgeSection() {
  const [knowledgeText, setKnowledgeText] = useState('');
  const [isUploading, setIsUploading] = useState(false);
  const [uploadSuccess, setUploadSuccess] = useState(false);
  const [uploadError, setUploadError] = useState('');

  const handleUpload = async () => {
    if (!knowledgeText.trim()) return;
    setIsUploading(true);
    setUploadSuccess(false);
    setUploadError('');

    try {
      const res = await fetch(`${API_URL}/upload`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: knowledgeText })
      });
      const data = await res.json();
      
      if (!res.ok) throw new Error(data.detail || 'Upload failed');
      
      setUploadSuccess(true);
      setKnowledgeText('');
      setTimeout(() => setUploadSuccess(false), 5000);
    } catch (err) {
      setUploadError('Unable to reach the research engine.');
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <section className="knowledge-section">
      <div className="section-header">
        <h2>Knowledge Base</h2>
        <p>Add notes, context, or documents to your research base.</p>
      </div>
      <div className="input-group">
        <textarea 
          placeholder="Paste raw text here..." 
          value={knowledgeText}
          onChange={(e) => setKnowledgeText(e.target.value)}
          disabled={isUploading}
        />
        <div className="action-row">
          <button onClick={handleUpload} disabled={isUploading || !knowledgeText.trim()}>
            {isUploading ? 'Processing...' : 'Add Knowledge'}
          </button>
          {uploadSuccess && <span className="status-msg success">Knowledge successfully added.</span>}
        </div>
        {uploadError && <div className="status-msg error">{uploadError}</div>}
      </div>
    </section>
  );
}

function ResearchSection() {
  const [questionText, setQuestionText] = useState('');
  const [isAsking, setIsAsking] = useState(false);
  const [answer, setAnswer] = useState('');
  const [contextRetrieved, setContextRetrieved] = useState('');
  const [askError, setAskError] = useState('');
  const [loadingStage, setLoadingStage] = useState('');

  useEffect(() => {
    if (!isAsking) {
      setLoadingStage('');
      return;
    }
    setLoadingStage('Waking up research engine (may take a moment on cold start)...');
    const t1 = setTimeout(() => setLoadingStage('Retrieving relevant knowledge...'), 2000);
    const t2 = setTimeout(() => setLoadingStage('Analyzing context...'), 4000);
    const t3 = setTimeout(() => setLoadingStage('Generating answer...'), 6000);

    return () => { clearTimeout(t1); clearTimeout(t2); clearTimeout(t3); };
  }, [isAsking]);

  const handleAsk = async () => {
    if (!questionText.trim()) return;
    setIsAsking(true);
    setAnswer('');
    setContextRetrieved('');
    setAskError('');

    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 60000); // 60s timeout

    const requestUrl = `${API_URL}/ask`;
    console.log(`[DEBUG] Starting /ask request to: ${requestUrl}`);
    console.log(`[DEBUG] Request time: ${new Date().toISOString()}`);

    try {
      const res = await fetch(requestUrl, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: questionText }),
        signal: controller.signal
      });
      clearTimeout(timeoutId);
      
      console.log(`[DEBUG] Response received at: ${new Date().toISOString()}`);
      console.log(`[DEBUG] HTTP Status: ${res.status} ${res.statusText}`);

      const data = await res.json();
      
      if (!res.ok) {
        console.error(`[DEBUG] Server returned error:`, data);
        throw new Error(data.detail || 'Ask failed');
      }
      
      setAnswer(data.answer);
      setContextRetrieved(data.context_retrieved);
    } catch (err) {
      clearTimeout(timeoutId);
      console.error(`[DEBUG] Fetch/Network Error:`, err);
      
      if (err.name === 'AbortError') {
        setAskError('Request timed out. The backend took too long to respond.');
      } else {
        setAskError(err.message || 'Unable to reach the research engine.');
      }
    } finally {
      setIsAsking(false);
    }
  };

  return (
    <section className="research-section">
      <div className="section-header">
        <h2>Research Hub</h2>
        <p>Ask questions. Retrieve context. Get grounded answers.</p>
      </div>
      <div className="input-group">
        <textarea 
          className="research-input"
          placeholder="Ask your research base anything..." 
          value={questionText}
          onChange={(e) => setQuestionText(e.target.value)}
          disabled={isAsking}
        />
        <button onClick={handleAsk} disabled={isAsking || !questionText.trim()} className="primary-btn">
          {isAsking ? 'RESEARCHING...' : 'ASK QUESTION'}
        </button>
        {askError && <div className="status-msg error">{askError}</div>}
      </div>

      {isAsking && (
        <div className="loading-state">
          {loadingStage}
        </div>
      )}

      {!isAsking && !answer && !askError && (
        <div className="empty-state">
          <h3>Your Research Space</h3>
          <p>
            Upload knowledge.<br/>
            Ask questions.<br/>
            Get researched answers.
          </p>
        </div>
      )}

      {answer && (
        <div className="answer-card">
          <div className="answer-header">
            <h3>AI Answer</h3>
          </div>
          <div className="answer-body">
            {answer}
          </div>
          {contextRetrieved && (
            <div className="rag-transparency">
              <details>
                <summary>View Retrieved Context</summary>
                <div className="context-content">{contextRetrieved}</div>
              </details>
            </div>
          )}
        </div>
      )}
    </section>
  );
}
