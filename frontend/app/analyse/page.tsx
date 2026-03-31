'use client';
import { useState, useRef, useEffect, useMemo } from 'react';

const API = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';

type Message = { role: 'user' | 'agent'; text: string };
type Phase = 'input' | 'loading' | 'report';

export default function Analyse() {
  const sessionID = useMemo(() => 'session_' + Math.random().toString(36).slice(2), []);
  const [phase, setPhase] = useState<Phase>('input');
  const [repoUrl, setRepoUrl] = useState('');
  const [summary, setSummary] = useState('');
  const [fullReport, setFullReport] = useState('');
  const [loadingReport, setLoadingReport] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [chatInput, setChatInput] = useState('');
  const [chatLoading, setChatLoading] = useState(false);
  const [loadingText, setLoadingText] = useState('Fetching repository...');
  const chatEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleAnalyse = async () => {
    if (!repoUrl.trim()) return;
    setPhase('loading');
    const steps = [
      'Establishing MCP connection...',
      'Cloning repository tree...',
      'Auditing file structures...',
      'Summarizing tech stack...',
      'Generating architecture map...'
    ];
    let i = 0;
    const interval = setInterval(() => {
      if (++i < steps.length) setLoadingText(steps[i]);
    }, 2500);

    try {
      const res = await fetch(`${API}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionID,
          message: `Analyse this repository: ${repoUrl}. 
          Provide a highly structured summary including: 
          1) Core Purpose 2) Tech Stack 3) Primary Architecture Patterns. 
          Respond in concise bullet points.`
        })
      });
      const data = await res.json();
      clearInterval(interval);
      if (res.ok) {
        setSummary(data.answer);
        setPhase('report');
      } else {
        throw new Error(data.detail || 'Analysis failed');
      }
    } catch (err: any) {
      clearInterval(interval);
      setSummary('ERROR: Failed to establish analysis handshake. \n' + err.message);
      setPhase('report');
    }
  };

  const handleFullReport = async () => {
    setLoadingReport(true);
    try {
      const res = await fetch(`${API}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionID,
          message: `Generate a deep-dive comprehensive report for ${repoUrl}. 
          Include every key component's purpose, all dependencies, potential code quality bugs, 
          security hotspots, performance bottlenecks, and specific architectural evolution suggestions.`
        })
      });
      const data = await res.json();
      if (res.ok) {
        setFullReport(data.answer);
      } else {
        setFullReport('ERROR: Deep scan interrupted. Please try again.');
      }
    } catch {
      setFullReport('ERROR: Connection unstable during large report generation.');
    }
    setLoadingReport(false);
  };

  const handleChat = async () => {
    if (!chatInput.trim() || chatLoading) return;
    const msg = chatInput.trim();
    setChatInput('');
    setMessages(prev => [...prev, { role: 'user', text: msg }]);
    setChatLoading(true);
    try {
      const res = await fetch(`${API}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ session_id: sessionID, message: msg })
      });
      const data = await res.json();
      setMessages(prev => [...prev, { role: 'agent', text: data.answer }]);
    } catch {
      setMessages(prev => [...prev, { role: 'agent', text: 'CONNECTION ERROR: Backend unreachable.' }]);
    }
    setChatLoading(false);
  };

  const repoName = repoUrl.split('/').filter(Boolean).slice(-2).join('/');

  return (
    <div style={{ minHeight: '100vh', background: 'var(--bg)', color: 'var(--text)', display: 'flex', flexDirection: 'column' }}>
      
      {/* Header Overlay */}
      <header style={{
        borderBottom: '1px solid var(--border)', padding: '1.25rem 2.5rem',
        display: 'flex', alignItems: 'center', gap: '2rem',
        background: 'rgba(10,10,10,0.95)', backdropFilter: 'blur(20px)',
        position: 'sticky', top: 0, zIndex: 100
      }}>
        <a href="/" style={{
          color: 'var(--accent)', textDecoration: 'none',
          fontSize: '0.8rem', fontWeight: 700, letterSpacing: '0.1em'
        }} className="mono">← REPO ANALYSER</a>
        {phase === 'report' && (
          <span style={{
            color: 'var(--text-muted)', fontSize: '0.72rem',
            borderLeft: '1px solid var(--border)', paddingLeft: '2rem'
          }} className="mono">{repoUrl}</span>
        )}
      </header>

      {/* Main Experience Wrapper */}
      <main style={{
        flex: 1, padding: '4rem 2rem', maxWidth: '900px',
        margin: '0 auto', width: '100%', paddingBottom: '200px'
      }}>
        
        {/* INPUT PHASE */}
        {phase === 'input' && (
          <div className="animate-fade-in" style={{ marginTop: '8rem', textAlign: 'center' }}>
            <h2 style={{ fontSize: '2.5rem', fontWeight: 700, marginBottom: '0.75rem', letterSpacing: '-0.03em' }} className="mono">
              Initialize Analysis
            </h2>
            <p style={{ color: 'var(--text-muted)', marginBottom: '3rem', fontSize: '0.95rem' }}>
              GITHUB // GITLAB // CODEBERG
            </p>
            <div style={{ display: 'flex', gap: '0.75rem', maxWidth: '680px', margin: '0 auto' }}>
              <input
                value={repoUrl}
                onChange={e => setRepoUrl(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && handleAnalyse()}
                placeholder="https://github.com/owner/repository"
                style={{
                  flex: 1, background: 'var(--surface)', border: '1px solid var(--border)',
                  color: 'var(--text)', padding: '16px 20px', borderRadius: '4px',
                  fontSize: '0.95rem', outline: 'none', transition: 'all 0.2s'
                }}
                className="mono-focus"
              />
              <button onClick={handleAnalyse} style={{
                background: 'var(--accent)', color: '#000', border: 'none',
                padding: '16px 32px', fontWeight: 800, cursor: 'pointer',
                borderRadius: '4px', fontSize: '0.85rem', whiteSpace: 'nowrap',
                boxShadow: '0 5px 25px -10px rgba(0,255,148,0.3)'
              }} className="mono">
                RUN SCAN →
              </button>
            </div>
          </div>
        )}

        {/* LOADING PHASE */}
        {phase === 'loading' && (
          <div style={{ marginTop: '12rem', textAlign: 'center' }}>
            <div className="loading-spinner" style={{ margin: '0 auto 2.5rem' }} />
            <p style={{ color: 'var(--accent)', fontSize: '0.9rem', letterSpacing: '0.15em' }} className="mono">
              {loadingText}
            </p>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.75rem', marginTop: '1rem' }} className="mono">
              {repoUrl}
            </p>
          </div>
        )}

        {/* REPORT PHASE */}
        {phase === 'report' && (
          <div className="animate-fade-in">
            {/* Quick Summary Section */}
            <div style={{
              background: 'var(--surface)', border: '1px solid var(--border)',
              borderRadius: '6px', padding: '2.5rem', marginBottom: '1.5rem'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '1.5rem' }}>
                <div style={{ width: 6, height: 6, background: 'var(--accent)' }} />
                <span style={{ color: 'var(--accent)', fontSize: '0.75rem', letterSpacing: '0.15em' }} className="mono">QUICK SUMMARY</span>
                <span style={{ color: 'var(--text-muted)', fontSize: '0.7rem' }} className="mono">/ {repoName}</span>
              </div>
              <p style={{ 
                lineHeight: 1.85, whiteSpace: 'pre-wrap', fontSize: '1rem',
                color: 'rgba(232,232,232,0.9)', fontWeight: 300
              }}>
                {summary}
              </p>
            </div>

            {/* Deep Analysis Action */}
            {!fullReport && (
              <button
                onClick={handleFullReport}
                disabled={loadingReport}
                style={{
                  background: 'transparent', border: '1px solid rgba(0,255,148,0.3)',
                  color: 'var(--accent)', padding: '14px 28px',
                  cursor: loadingReport ? 'wait' : 'pointer', borderRadius: '4px',
                  fontSize: '0.8rem', fontWeight: 700, letterSpacing: '0.1em',
                  opacity: loadingReport ? 0.5 : 1, transition: 'all 0.2s', marginBottom: '1.5rem'
                }} className="mono"
              >
                {loadingReport ? '⟳ EXECUTING DEEP SCAN...' : '⊕ GENERATE ARCHITECTURE REPORT'}
              </button>
            )}

            {/* Full Intelligence Report */}
            {fullReport && (
              <div style={{
                background: 'var(--surface)', border: '1px solid var(--border)',
                borderRadius: '6px', padding: '2.5rem'
              }}>
                <div style={{ color: 'var(--accent)', fontSize: '0.75rem', letterSpacing: '0.15em', marginBottom: '1.5rem' }} className="mono">FULL ARCHITECTURE REPORT</div>
                <p style={{ 
                  lineHeight: 1.85, whiteSpace: 'pre-wrap', fontSize: '0.95rem',
                  color: 'rgba(232,232,232,0.85)', fontWeight: 300
                }}>
                  {fullReport}
                </p>
              </div>
            )}
          </div>
        )}
      </main>

      {/* Persistence Interface (Chat Bar) */}
      {phase === 'report' && (
        <div style={{
          position: 'fixed', bottom: 0, left: 0, right: 0,
          borderTop: '1px solid var(--border)', background: 'rgba(10,110,10,0.02)',
          backdropFilter: 'blur(32px)', padding: '1.5rem 2rem', zIndex: 200
        }}>
          {messages.length > 0 && (
            <div style={{
              maxWidth: '900px', margin: '0 auto', marginBottom: '1.5rem',
              maxHeight: '160px', overflowY: 'auto', padding: '0 1rem'
            }}>
              {messages.map((m, i) => (
                <div key={i} style={{ 
                  marginBottom: '1rem', display: 'flex', gap: '1.25rem', 
                  alignItems: 'baseline', opacity: 0.95
                }}>
                  <span style={{ 
                    color: m.role === 'user' ? 'var(--text-muted)' : 'var(--accent)',
                    fontSize: '0.65rem', letterSpacing: '0.2em', flexShrink: 0 
                  }} className="mono">
                    {m.role === 'user' ? 'SYS.USER' : 'SYS.AGENT'}
                  </span>
                  <span style={{ color: 'var(--text)', fontSize: '0.9rem', lineHeight: 1.6, fontWeight: 300 }}>
                    {m.text}
                  </span>
                </div>
              ))}
              <div ref={chatEndRef} />
            </div>
          )}

          <div style={{ maxWidth: '900px', margin: '0 auto', display: 'flex', gap: '1rem' }}>
            <input
              value={chatInput}
              onChange={e => setChatInput(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && handleChat()}
              placeholder={`Ask specific intelligence about ${repoName}...`}
              style={{
                flex: 1, background: 'var(--surface)', border: '1px solid var(--border)',
                color: 'var(--text)', padding: '14px 20px', borderRadius: '4px',
                fontSize: '0.9rem', outline: 'none'
              }}
              className="mono-focus"
            />
            <button
              onClick={handleChat}
              disabled={chatLoading}
              style={{
                background: 'var(--accent)', color: '#000', border: 'none',
                padding: '14px 32px', fontWeight: 800, cursor: 'pointer',
                borderRadius: '4px', fontSize: '0.8rem', letterSpacing: '0.12em'
              }} className="mono"
            >
              {chatLoading ? '...' : 'QUERY'}
            </button>
          </div>
        </div>
      )}

      <style jsx global>{`
        .mono-focus:focus { border-color: var(--accent) !important; box-shadow: 0 0 15px rgba(0,255,148,0.1); }
      `}</style>
    </div>
  );
}
