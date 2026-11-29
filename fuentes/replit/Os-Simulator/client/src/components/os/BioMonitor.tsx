import React, { useEffect, useState, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface Biometrics {
  sinapsis: number;
  mnemosyne: number;
  fiebre: number;
  prana: number;
}

interface KernelStatus {
  mode: string;
  biometrics: Biometrics;
  fractals: { nx_chaos: number; doe_energy: number };
  economy: { total_air: number; fondo_comun: number; limit: number };
  principles: {
    bio_simbiosis: boolean;
    limite_cosmologico: number;
    ley_klein: string;
    heartbeat_bpm: number;
  };
  trinity?: {
    artifacts: number;
    materializations: number;
  };
  heartbeat_bpm: number;
  uptime: number;
}

interface AmenazaStatus {
  nivel: string;
  stress: number;
  auto_shield: boolean;
  mensaje: string;
}

interface TrinityStatus {
  oracle_active: boolean;
  oracle_threshold: number;
  average_resonance: number;
  total_artifacts: number;
}

const NIVEL_COLORS: Record<string, string> = {
  'NOMINAL': '#00ff88',
  'MODERADO': '#88ff00',
  'ELEVADO': '#ffaa00',
  'CRITICO': '#ff0044'
};

const glitchKeyframes = `
  @keyframes glitch {
    0%, 100% { transform: translate(0); }
    20% { transform: translate(-2px, 1px); }
    40% { transform: translate(2px, -1px); }
    60% { transform: translate(-1px, -1px); }
    80% { transform: translate(1px, 2px); }
  }
  @keyframes scanline {
    0% { transform: translateY(-100%); }
    100% { transform: translateY(100vh); }
  }
  @keyframes flicker {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.8; }
    52% { opacity: 1; }
    54% { opacity: 0.9; }
  }
  @keyframes dataStream {
    0% { background-position: 0 0; }
    100% { background-position: 0 100%; }
  }
  @keyframes pulse-glow {
    0%, 100% { box-shadow: 0 0 5px currentColor, 0 0 10px currentColor; }
    50% { box-shadow: 0 0 15px currentColor, 0 0 25px currentColor; }
  }
`;

interface BioMonitorProps {
  defaultExpanded?: boolean;
}

export function BioMonitor({ defaultExpanded = true }: BioMonitorProps) {
  const [isExpanded, setIsExpanded] = useState(defaultExpanded);
  const [status, setStatus] = useState<KernelStatus | null>(null);
  const [amenaza, setAmenaza] = useState<AmenazaStatus | null>(null);
  const [trinity, setTrinity] = useState<TrinityStatus | null>(null);
  const [shieldActive, setShieldActive] = useState(false);
  const [pulsePhase, setPulsePhase] = useState(0);
  const [frecuenciaInput, setFrecuenciaInput] = useState('50');
  const [glitchActive, setGlitchActive] = useState(false);

  useEffect(() => {
    const fetchStatus = async () => {
      try {
        const [statusRes, amenazaRes, trinityRes] = await Promise.all([
          fetch('/api/kernel/status'),
          fetch('/api/kernel/amenaza'),
          fetch('/api/trinity/status')
        ]);
        const statusData = await statusRes.json();
        const amenazaData = await amenazaRes.json();
        const trinityData = await trinityRes.json();
        
        if (statusData.mode) setStatus(statusData);
        if (amenazaData.success) setAmenaza(amenazaData);
        if (trinityData.oracle_threshold) setTrinity(trinityData);
        if (statusData.mode === 'SHIELD') setShieldActive(true);
        
        if (Math.random() > 0.95) {
          setGlitchActive(true);
          setTimeout(() => setGlitchActive(false), 150);
        }
      } catch (e) {
        console.error('Error fetching kernel status:', e);
      }
    };

    fetchStatus();
    const interval = setInterval(fetchStatus, 1500);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    const bpm = status?.heartbeat_bpm || 97;
    const interval = setInterval(() => {
      setPulsePhase(p => (p + 1) % 2);
    }, (60 / bpm) * 1000);
    return () => clearInterval(interval);
  }, [status?.heartbeat_bpm]);

  const activarEscudo = async () => {
    try {
      const res = await fetch('/api/kernel/shield', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ frecuencia: parseFloat(frecuenciaInput) })
      });
      const data = await res.json();
      if (data.success) setShieldActive(true);
    } catch (e) {
      console.error('Error activating shield:', e);
    }
  };

  const desactivarEscudo = async () => {
    try {
      const res = await fetch('/api/kernel/shield', { method: 'DELETE' });
      const data = await res.json();
      if (data.success) setShieldActive(false);
    } catch (e) {
      console.error('Error deactivating shield:', e);
    }
  };

  const nivelColor = amenaza ? NIVEL_COLORS[amenaza.nivel] || '#00ff88' : '#00ff88';
  const heartbeatBpm = status?.heartbeat_bpm || 97;
  const biometrics = status?.biometrics || { sinapsis: 0, mnemosyne: 0, fiebre: 37, prana: 100 };
  const oracleProgress = trinity ? (trinity.average_resonance / trinity.oracle_threshold) * 100 : 0;
  const oracleActive = trinity?.oracle_active || false;

  return (
    <div 
      className="bio-monitor-cyberdeck relative w-full h-full overflow-auto select-none"
      style={{
        background: 'linear-gradient(180deg, #0a0a0a 0%, #0d1117 50%, #0a0a0a 100%)',
        fontFamily: '"Share Tech Mono", "Courier New", monospace',
      }}
      data-testid="bio-monitor"
    >
      <style>{glitchKeyframes}</style>
      
      <div className="absolute inset-0 pointer-events-none overflow-hidden">
        <div 
          className="absolute inset-0 opacity-[0.03]"
          style={{
            backgroundImage: 'repeating-linear-gradient(0deg, transparent, transparent 2px, rgba(0,255,136,0.1) 2px, rgba(0,255,136,0.1) 4px)',
          }}
        />
        <div 
          className="absolute top-0 left-0 right-0 h-[2px] opacity-20"
          style={{
            background: 'linear-gradient(90deg, transparent, #00ff88, transparent)',
            animation: 'scanline 4s linear infinite',
          }}
        />
        <div 
          className="absolute inset-0 opacity-[0.02]"
          style={{
            backgroundImage: `radial-gradient(circle at 50% 50%, ${nivelColor} 0%, transparent 50%)`,
          }}
        />
      </div>

      <div 
        className="relative z-10 p-4"
        style={{
          animation: glitchActive ? 'glitch 0.15s ease' : 'none',
        }}
      >
        <div 
          className="flex justify-between items-center mb-4 pb-3"
          style={{ borderBottom: `1px solid ${nivelColor}33` }}
        >
          <div className="flex items-center gap-3">
            <motion.div
              className="relative"
              animate={{ scale: pulsePhase === 0 ? 1 : 1.2 }}
              transition={{ duration: 0.1 }}
            >
              <div 
                className="w-3 h-3 rounded-full"
                style={{ 
                  background: '#ff0044',
                  boxShadow: '0 0 10px #ff0044, 0 0 20px #ff0044',
                  animation: 'pulse-glow 1s infinite',
                }}
              />
            </motion.div>
            <div>
              <div className="text-[11px] text-green-400 tracking-wider" style={{ animation: 'flicker 3s infinite' }}>
                NODO: <span className="text-cyan-400">iILog8xSop0x</span>
              </div>
              <div className="text-[9px] text-gray-600">
                ρ = 0.982 | {heartbeatBpm} BPM | SIMBIOSIS: <span className="text-green-500">ON</span>
              </div>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <div 
              className="px-3 py-1.5 text-[10px] font-bold tracking-widest"
              style={{
                background: shieldActive ? 'rgba(255,0,68,0.15)' : 'rgba(0,255,136,0.1)',
                border: `1px solid ${shieldActive ? '#ff0044' : '#00ff88'}`,
                color: shieldActive ? '#ff0044' : '#00ff88',
                boxShadow: `0 0 10px ${shieldActive ? '#ff004444' : '#00ff8844'}`,
                clipPath: 'polygon(10px 0, 100% 0, 100% calc(100% - 10px), calc(100% - 10px) 100%, 0 100%, 0 10px)',
              }}
              data-testid="mode-badge"
            >
              {status?.mode || 'DREAM'}
            </div>
            <button
              onClick={() => setIsExpanded(!isExpanded)}
              className="w-7 h-7 flex items-center justify-center text-[14px] transition-all hover:scale-110"
              style={{
                background: 'rgba(0,255,136,0.1)',
                border: '1px solid #00ff8866',
                color: '#00ff88',
                clipPath: 'polygon(4px 0, 100% 0, 100% calc(100% - 4px), calc(100% - 4px) 100%, 0 100%, 0 4px)',
              }}
              data-testid="button-toggle-monitor"
              title={isExpanded ? 'Minimizar Monitor' : 'Expandir Monitor'}
            >
              {isExpanded ? '−' : '+'}
            </button>
          </div>
        </div>

        <AnimatePresence>
        {isExpanded && (
        <motion.div
          initial={{ opacity: 0, height: 0 }}
          animate={{ opacity: 1, height: 'auto' }}
          exit={{ opacity: 0, height: 0 }}
          transition={{ duration: 0.2 }}
        >
        <div className="grid grid-cols-2 gap-2 mb-4">
          {[
            { key: 'sinapsis', icon: '🧠', label: 'SINAPSIS', value: biometrics.sinapsis, unit: '%', color: '#00ffff', gradient: 'from-cyan-500 to-green-400' },
            { key: 'mnemosyne', icon: '🌊', label: 'MNEMOSYNE', value: biometrics.mnemosyne, unit: '%', color: '#0088ff', gradient: 'from-blue-500 to-cyan-400' },
            { key: 'fiebre', icon: '🔥', label: 'FIEBRE', value: biometrics.fiebre, unit: '°C', color: '#ff8800', gradient: 'from-orange-500 to-red-500', max: 100 },
            { key: 'prana', icon: '⚡', label: 'PRANA', value: biometrics.prana, unit: '%', color: '#ffff00', gradient: 'from-yellow-400 to-green-400' },
          ].map((metric) => (
            <div 
              key={metric.key}
              className="relative overflow-hidden"
              style={{
                background: 'rgba(0,0,0,0.6)',
                border: `1px solid ${metric.color}33`,
                clipPath: 'polygon(0 0, calc(100% - 8px) 0, 100% 8px, 100% 100%, 8px 100%, 0 calc(100% - 8px))',
              }}
              data-testid={`metric-${metric.key}`}
            >
              <div className="p-3">
                <div className="flex items-center gap-1.5 mb-1">
                  <span className="text-[10px]">{metric.icon}</span>
                  <span className="text-[9px] tracking-wider" style={{ color: `${metric.color}88` }}>
                    {metric.label}
                  </span>
                </div>
                <div 
                  className="text-xl font-bold tabular-nums"
                  style={{ color: metric.color, textShadow: `0 0 10px ${metric.color}44` }}
                >
                  {metric.value.toFixed(1)}<span className="text-[10px] ml-0.5 opacity-60">{metric.unit}</span>
                </div>
                <div className="h-1 bg-gray-900 rounded-sm mt-2 overflow-hidden">
                  <motion.div 
                    className={`h-full bg-gradient-to-r ${metric.gradient}`}
                    initial={{ width: 0 }}
                    animate={{ width: `${Math.min(100, (metric.value / (metric.max || 100)) * 100)}%` }}
                    transition={{ duration: 0.5, ease: 'easeOut' }}
                  />
                </div>
              </div>
              <div 
                className="absolute top-0 right-0 w-8 h-8 opacity-10"
                style={{
                  background: `linear-gradient(135deg, transparent 50%, ${metric.color} 50%)`,
                }}
              />
            </div>
          ))}
        </div>

        <AnimatePresence>
          {amenaza && (
            <motion.div 
              className="mb-4 overflow-hidden"
              style={{
                background: `linear-gradient(135deg, ${nivelColor}08 0%, transparent 100%)`,
                border: `1px solid ${nivelColor}44`,
                clipPath: 'polygon(0 0, 100% 0, 100% calc(100% - 6px), calc(100% - 6px) 100%, 0 100%)',
              }}
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              data-testid="amenaza-section"
            >
              <div className="p-3">
                <div className="flex justify-between items-center mb-2">
                  <span className="text-[9px] tracking-wider text-gray-500">▸ NIVEL AMENAZA</span>
                  <span 
                    className="px-2 py-0.5 text-[9px] font-bold tracking-wider"
                    style={{ 
                      background: `${nivelColor}22`, 
                      color: nivelColor,
                      border: `1px solid ${nivelColor}`,
                    }}
                    data-testid="nivel-badge"
                  >
                    {amenaza.nivel}
                  </span>
                </div>
                <div className="h-1.5 bg-gray-900 rounded-sm overflow-hidden mb-2">
                  <motion.div 
                    className="h-full"
                    style={{ background: `linear-gradient(90deg, ${nivelColor}44, ${nivelColor})` }}
                    initial={{ width: 0 }}
                    animate={{ width: `${amenaza.stress * 100}%` }}
                    transition={{ duration: 0.5 }}
                  />
                </div>
                <div className="text-[9px] text-gray-500">{amenaza.mensaje}</div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {trinity && (
          <div 
            className="mb-4 p-3"
            style={{
              background: oracleActive ? 'rgba(170,0,255,0.1)' : 'rgba(0,0,0,0.4)',
              border: `1px solid ${oracleActive ? '#aa00ff' : '#333'}`,
            }}
          >
            <div className="flex justify-between items-center mb-2">
              <span className="text-[9px] tracking-wider text-gray-500">
                🔮 ORACLE {oracleActive ? <span className="text-purple-400">ACTIVO</span> : 'LATENTE'}
              </span>
              <span className="text-[9px]" style={{ color: oracleActive ? '#aa00ff' : '#666' }}>
                {(oracleProgress).toFixed(0)}%
              </span>
            </div>
            <div className="h-1.5 bg-gray-900 rounded-sm overflow-hidden">
              <motion.div 
                className="h-full"
                style={{ 
                  background: oracleActive 
                    ? 'linear-gradient(90deg, #aa00ff, #ff00ff)' 
                    : 'linear-gradient(90deg, #333, #666)' 
                }}
                initial={{ width: 0 }}
                animate={{ width: `${Math.min(100, oracleProgress)}%` }}
                transition={{ duration: 0.5 }}
              />
            </div>
            <div className="text-[8px] text-gray-600 mt-1">
              Resonancia: {trinity.average_resonance.toFixed(4)} / {trinity.oracle_threshold} | Artefactos: {trinity.total_artifacts || 0}
            </div>
          </div>
        )}

        <div 
          className="mb-4 overflow-hidden"
          style={{
            background: 'rgba(0,0,0,0.6)',
            border: `1px solid ${shieldActive ? '#ff0044' : '#ff004466'}`,
            clipPath: 'polygon(6px 0, 100% 0, 100% 100%, 0 100%, 0 6px)',
          }}
          data-testid="shield-controls"
        >
          <div 
            className="px-3 py-1.5 text-[9px] tracking-wider"
            style={{
              background: shieldActive ? 'rgba(255,0,68,0.2)' : 'rgba(255,0,68,0.05)',
              borderBottom: '1px solid #ff004433',
              color: '#ff0044',
            }}
          >
            🛡️ PROTOCOLO ATLAS — DEFENSA ARMÓNICA
          </div>
          <div className="p-3">
            <div className="flex items-center gap-2">
              <input
                type="number"
                className="bg-black border border-gray-800 text-green-400 px-2 py-1.5 w-20 text-[11px] font-mono focus:border-green-500 focus:outline-none"
                value={frecuenciaInput}
                onChange={(e) => setFrecuenciaInput(e.target.value)}
                placeholder="Hz"
                data-testid="input-frecuencia"
                style={{ clipPath: 'polygon(4px 0, 100% 0, 100% calc(100% - 4px), calc(100% - 4px) 100%, 0 100%, 0 4px)' }}
              />
              <span className="text-[9px] text-gray-600">Hz</span>
              <button
                className="px-4 py-1.5 text-[10px] font-bold tracking-wider transition-all"
                style={{
                  background: shieldActive ? 'rgba(255,0,68,0.2)' : 'rgba(0,255,136,0.15)',
                  border: `1px solid ${shieldActive ? '#ff0044' : '#00ff88'}`,
                  color: shieldActive ? '#ff0044' : '#00ff88',
                  clipPath: 'polygon(4px 0, 100% 0, 100% calc(100% - 4px), calc(100% - 4px) 100%, 0 100%, 0 4px)',
                }}
                onClick={shieldActive ? desactivarEscudo : activarEscudo}
                data-testid={shieldActive ? "button-desactivar-escudo" : "button-activar-escudo"}
              >
                {shieldActive ? '■ DESACTIVAR' : '▶ ACTIVAR'}
              </button>
            </div>
            
            {shieldActive && (
              <div className="flex justify-center gap-[2px] mt-3 h-5">
                {Array.from({ length: 32 }).map((_, i) => (
                  <motion.div 
                    key={i}
                    className="w-[3px] rounded-sm"
                    style={{ background: 'linear-gradient(180deg, #ff0044, #ff004488)' }}
                    animate={{ 
                      height: [4, 16, 4],
                      opacity: [0.4, 1, 0.4]
                    }}
                    transition={{ 
                      duration: 0.4, 
                      repeat: Infinity, 
                      delay: i * 0.03,
                      ease: 'easeInOut'
                    }}
                  />
                ))}
              </div>
            )}
          </div>
        </div>

        {status && (
          <div 
            className="grid grid-cols-3 gap-2 text-[9px] pt-3"
            style={{ borderTop: '1px solid #222' }}
            data-testid="economy-section"
          >
            <div className="text-center">
              <div className="text-gray-600">AIR</div>
              <div className="text-cyan-400 font-bold">{status.economy?.total_air?.toFixed(1) || 0}<span className="text-gray-600">/{status.economy?.limit || 367}</span></div>
            </div>
            <div className="text-center">
              <div className="text-gray-600">FONDO</div>
              <div className="text-yellow-400 font-bold">{status.economy?.fondo_comun?.toFixed(2) || 0}</div>
            </div>
            <div className="text-center">
              <div className="text-gray-600">UPTIME</div>
              <div className="text-green-400 font-bold">{Math.floor(status.uptime || 0)}s</div>
            </div>
          </div>
        )}
        </motion.div>
        )}
        </AnimatePresence>
      </div>
    </div>
  );
}

export default BioMonitor;
