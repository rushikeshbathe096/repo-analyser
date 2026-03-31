'use client';
import { useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';

export default function Landing() {
  const router = useRouter();
  const [visible, setVisible] = useState(false);

  useEffect(() => { 
    setTimeout(() => setVisible(true), 100); 
  }, []);

  return (
    <main style={{
      minHeight: '100vh', background: 'var(--bg)',
      display: 'flex', flexDirection: 'column',
      alignItems: 'center', justifyContent: 'center',
      padding: '2rem', position: 'relative', overflow: 'hidden'
    }}>
      {/* Grid background */}
      <div style={{
        position: 'absolute', inset: 0,
        backgroundImage: 'linear-gradient(var(--border) 1px, transparent 1px), linear-gradient(90deg, var(--border) 1px, transparent 1px)',
        backgroundSize: '60px 60px', opacity: 0.25,
        zIndex: 0
      }} />

      {/* Radial Glow */}
      <div style={{
        position: 'absolute', top: '45%', left: '50%', transform: 'translate(-50%, -50%)',
        width: '600px', height: '600px',
        background: 'radial-gradient(circle, #00ff9415 0%, transparent 70%)',
        pointerEvents: 'none', zIndex: 0
      }} />

      {/* Content */}
      <div 
        className={visible ? 'animate-fade-in' : ''}
        style={{
          position: 'relative', textAlign: 'center', zIndex: 1,
          opacity: visible ? 1 : 0, transition: 'opacity 0.8s ease-out'
        }}
      >
        <div style={{
          display: 'inline-flex', alignItems: 'center', gap: '8px',
          border: '1px solid #00ff9440', borderRadius: '4px',
          padding: '6px 14px', marginBottom: '2.5rem',
          color: 'var(--accent)', fontSize: '0.72rem',
          background: 'rgba(0, 255, 148, 0.05)'
        }} className="mono">
          <span style={{
            width: 8, height: 8, borderRadius: '50%',
            background: 'var(--accent)', display: 'inline-block',
            boxShadow: '0 0 10px var(--accent)'
          }} />
          STITCH CORE V3 // AGENT READY
        </div>

        <h1 style={{
          fontSize: 'clamp(3.5rem, 9vw, 7rem)', fontWeight: 700,
          lineHeight: 0.95, letterSpacing: '-0.04em', marginBottom: '1.5rem',
          color: 'var(--text)'
        }} className="mono animate-pulse-glow">
          REPO<br />
          <span style={{ color: 'var(--accent)', WebkitTextStroke: '1px var(--accent)' }}>
            ANALYSER
          </span>
        </h1>

        <p style={{
          fontSize: '1.05rem', color: 'var(--text-muted)',
          maxWidth: '460px', margin: '0 auto 3.5rem',
          lineHeight: 1.7, fontWeight: 300
        }}>
          Drop any repository link for an architectural breakdown. <br />
          Context-aware AI for deep codebase mapping.
        </p>

        <button
          onClick={() => router.push('/analyse')}
          style={{
            background: 'var(--accent)', color: '#000', border: 'none',
            padding: '16px 48px', fontSize: '0.9rem', fontWeight: 700,
            cursor: 'pointer', letterSpacing: '0.12em', borderRadius: '4px',
            transition: 'all 0.2s cubic-bezier(0.4, 0, 0.2, 1)', 
            boxShadow: '0 10px 40px -10px rgba(0,255,148,0.3)',
          }}
          className="mono"
          onMouseEnter={e => {
            e.currentTarget.style.transform = 'translateY(-2px)';
            e.currentTarget.style.boxShadow = '0 15px 50px -10px rgba(0,255,148,0.5)';
          }}
          onMouseLeave={e => {
            e.currentTarget.style.transform = 'translateY(0)';
            e.currentTarget.style.boxShadow = '0 10px 40px -10px rgba(0,255,148,0.3)';
          }}
        >
          GET STARTED →
        </button>

        <div style={{
          marginTop: '6rem', display: 'flex', gap: '3rem',
          justifyContent: 'center', flexWrap: 'wrap'
        }}>
          {['ARCHITECTURE', 'TECH STACK', 'CODE QUALITY', 'SECURITY'].map(t => (
            <span key={t} style={{
              color: 'var(--text-muted)', fontSize: '0.72rem',
              letterSpacing: '0.15em'
            }} className="mono">{t}</span>
          ))}
        </div>
      </div>
    </main>
  );
}
