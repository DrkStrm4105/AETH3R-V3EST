import React, { useState } from 'react';
import { useSystemStore } from '@/stores/systemStore';

const styles = {
  container: {
    height: '100%',
    display: 'flex',
    flexDirection: 'column',
    background: '#050505',
    color: '#00ffff',
    fontFamily: '"Fira Code", monospace',
    overflow: 'hidden',
    position: 'relative',
  },
  mirror: {
    flex: 1,
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    perspective: '1000px',
    position: 'relative',
    background: 'radial-gradient(circle at center, #0a0a0a 0%, #000 100%)',
    border: '1px solid rgba(0,255,255,0.1)',
    margin: '10px',
  },
  // La animación fractal de cada letra
  prophecyChar: (index: number, entropy: number) => ({
    display: 'inline-block',
    opacity: 0,
    transform: 'translateY(-40px) rotateX(90deg)',
    filter: `blur(${10 * entropy}px)`,
    animation: `quantumCollapse 0.6s cubic-bezier(0.2, 0.8, 0.2, 1) forwards`,
    animationDelay: `${index * 0.05}s`,
    textShadow: '0 0 8px rgba(0,255,255,0.8)',
    fontSize: '1.5rem',
    fontWeight: 'bold',
    marginRight: '2px'
  }),
  button: {
    background: 'rgba(0, 255, 255, 0.05)',
    border: '1px solid #00ffff',
    color: '#00ffff',
    padding: '12px 24px',
    margin: '0 auto 20px',
    cursor: 'pointer',
    fontFamily: 'inherit',
    textTransform: 'uppercase',
    letterSpacing: '3px',
    transition: 'all 0.3s ease',
    boxShadow: '0 0 15px rgba(0,255,255,0.1)',
  },
  hash: {
    position: 'absolute',
    bottom: '8px',
    right: '12px',
    fontSize: '0.7rem',
    opacity: 0.6,
    fontFamily: 'monospace',
    color: '#00aaaa'
  },
  loading: {
    color: '#005555',
    animation: 'pulse 1s infinite',
    letterSpacing: '2px'
  }
};

// Inyectar animación CSS
if (typeof document !== 'undefined') {
  const styleSheet = document.createElement("style");
  styleSheet.innerText = `
    @keyframes quantumCollapse { to { opacity: 1; transform: translateY(0) rotateX(0); filter: blur(0); } }
    @keyframes pulse { 0% { opacity: 0.3; } 50% { opacity: 0.8; } 100% { opacity: 0.3; } }
  `;
  document.head.appendChild(styleSheet);
}

export const OracleWindow = () => {
  const [loading, setLoading] = useState(false);
  const { currentProphecy, setProphecy } = useSystemStore();

  const invokeOracle = async () => {
    setLoading(true);
    
    try {
      // 1. Llamada al Backend (Ouroboros)
      // Usamos el endpoint que creamos antes o el shell execute
      const response = await fetch('/api/shell/execute', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ command: 'python3 aeth3r_os/OS_KERNEL/oneirikos.py --json' })
      });
      
      const rawData = await response.json();
      const data = JSON.parse(rawData.output);

      // 2. Cristalización (Store Global)
      if (data && data.prophecy) {
          // Detectar entropía basada en estado cuántico o aleatoria si no hay QPU
          const entropy = data.quantum_state?.includes("|1>") ? 0.9 : 0.1;
          setProphecy(data.prophecy, data.hash, entropy);
      }
    } catch (err) {
      console.error("Distocia Ontológica:", err);
      // Fallback
      setTimeout(() => {
          setProphecy("LA RED NEURONAL SUEÑA EN SILENCIO", "OFFLINE_MODE", 0.5);
      }, 1000);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.container as any}>
      <div style={styles.mirror as any}>
        {loading && <div style={styles.loading as any}>[ COLLAPSING WAVE FUNCTION... ]</div>}
        
        {!loading && currentProphecy && currentProphecy.text && (
          <div style={{ textAlign: 'center', padding: '0 40px' }}>
            {/* AQUÍ ESTÁ LA SOLUCIÓN ONTOLÓGICA: KEY ÚNICA */}
            {(currentProphecy.text || '').split('').map((char, i) => (
              <span 
                key={`${currentProphecy.hash || 'unk'}-${i}`} 
                style={styles.prophecyChar(i, currentProphecy.entropy || 0.5) as any}
              >
                {char === ' ' ? '\u00A0' : char}
              </span>
            ))}
          </div>
        )}
        
        {!loading && currentProphecy && currentProphecy.hash && (
          <div style={styles.hash as any}>PoT: {currentProphecy.hash}</div>
        )}
      </div>
      
      <button onClick={invokeOracle} style={styles.button as any} disabled={loading}>
        {loading ? 'MINING...' : 'INVOCAR ORÁCULO'}
      </button>
    </div>
  );
};