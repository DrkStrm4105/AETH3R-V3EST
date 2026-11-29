import { useState, useEffect, useCallback, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface TimeCrystal {
  id: string;
  tick_generated: number;
  fractal_dimension: number;
  aesthetic_value: number;
  energy_distribution: Record<string, number>;
  signature: string;
  timestamp: string;
  class: string;
  entropy: number;
}

interface Organ {
  position: [number, number, number];
  type: string;
  energy: number;
  sovereignty: number;
  phase: number;
  crystals: number;
}

interface NexusState {
  organs: Record<string, Organ>;
  connections: Array<{ from: string; to: string; weight: number }>;
  nexus_phase: number;
  time_crystals_total: number;
  total_sovereignty: number;
  clock_state: {
    s: number;
    doe: number;
    collapse_count: number;
    tick_count: number;
  };
}

interface TickResult {
  result_type: string;
  energy_generated: number;
  crystal: TimeCrystal;
  clock_state: Record<string, number>;
}

interface MudraResult {
  phase: string;
  steps: Array<{ name: string; [key: string]: unknown }>;
  organs_claimed: number;
  sovereignty_scores: Record<string, number>;
  time_crystal?: TimeCrystal;
  nft_format?: { image?: string };
}

export default function TemporalNexus() {
  const [nexusState, setNexusState] = useState<NexusState | null>(null);
  const [recentCrystals, setRecentCrystals] = useState<TimeCrystal[]>([]);
  const [lastTick, setLastTick] = useState<TickResult | null>(null);
  const [isAutoTicking, setIsAutoTicking] = useState(false);
  const [compassionFactor, setCompassionFactor] = useState(0.5);
  const [mudraResult, setMudraResult] = useState<MudraResult | null>(null);
  const [isMudraRunning, setIsMudraRunning] = useState(false);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const animationRef = useRef<number>(0);

  const fetchNexusState = useCallback(async () => {
    try {
      const res = await fetch('/api/nexus-temporal/visualization');
      if (res.ok) {
        const data = await res.json();
        setNexusState(data);
      }
    } catch (error) {
      console.error('[TemporalNexus] Error fetching state:', error);
    }
  }, []);

  const executeTick = useCallback(async () => {
    try {
      const res = await fetch('/api/nexus-temporal/tick', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ compassion_factor: compassionFactor })
      });
      if (res.ok) {
        const data = await res.json();
        setLastTick(data);
        setRecentCrystals(prev => [data.crystal, ...prev.slice(0, 9)]);
        fetchNexusState();
      }
    } catch (error) {
      console.error('[TemporalNexus] Error executing tick:', error);
    }
  }, [compassionFactor, fetchNexusState]);

  const executeMudra = useCallback(async () => {
    setIsMudraRunning(true);
    try {
      const res = await fetch('/api/nexus-temporal/mudra', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ compassion_factor: compassionFactor })
      });
      if (res.ok) {
        const data = await res.json();
        setMudraResult(data);
        if (data.time_crystal) {
          setRecentCrystals(prev => [data.time_crystal, ...prev.slice(0, 9)]);
        }
        fetchNexusState();
      }
    } catch (error) {
      console.error('[TemporalNexus] Error executing mudra:', error);
    } finally {
      setIsMudraRunning(false);
    }
  }, [compassionFactor, fetchNexusState]);

  useEffect(() => {
    fetchNexusState();
  }, [fetchNexusState]);

  useEffect(() => {
    let interval: NodeJS.Timeout;
    if (isAutoTicking) {
      interval = setInterval(executeTick, 2000);
    }
    return () => clearInterval(interval);
  }, [isAutoTicking, executeTick]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas || !nexusState) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const width = canvas.width;
    const height = canvas.height;
    const centerX = width / 2;
    const centerY = height / 2;
    let time = 0;

    const organColors: Record<string, string> = {
      'CAOS': '#ff4444',
      'VECTOR': '#ffaa00',
      'ORDEN': '#4444ff',
      'SINTESIS': '#00ffff'
    };

    const animate = () => {
      time += 0.02;
      ctx.fillStyle = 'rgba(0, 5, 0, 0.1)';
      ctx.fillRect(0, 0, width, height);

      const torusR = 80;
      const tubeR = 30;
      
      ctx.strokeStyle = 'rgba(0, 255, 0, 0.1)';
      ctx.lineWidth = 1;
      for (let i = 0; i < 36; i++) {
        const angle = (i / 36) * Math.PI * 2 + time * 0.1;
        const x = centerX + torusR * Math.cos(angle);
        const y = centerY + tubeR * Math.sin(angle) * 0.5;
        ctx.beginPath();
        ctx.arc(x, y, tubeR, 0, Math.PI * 2);
        ctx.stroke();
      }

      const organs = Object.entries(nexusState.organs);
      organs.forEach(([id, organ], i) => {
        const angle = (i / organs.length) * Math.PI * 2 + time * 0.05 + organ.phase;
        const r = torusR + organ.energy * 10;
        const x = centerX + r * Math.cos(angle);
        const y = centerY + (tubeR + organ.sovereignty * 5) * Math.sin(angle) * 0.5;
        
        const color = organColors[organ.type] || '#00ff00';
        const glowSize = 15 + organ.energy * 3;
        
        const gradient = ctx.createRadialGradient(x, y, 0, x, y, glowSize);
        gradient.addColorStop(0, color);
        gradient.addColorStop(0.5, color + '80');
        gradient.addColorStop(1, 'transparent');
        
        ctx.fillStyle = gradient;
        ctx.beginPath();
        ctx.arc(x, y, glowSize, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = color;
        ctx.beginPath();
        ctx.arc(x, y, 8 + organ.crystals * 0.5, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = '#00ff00';
        ctx.font = '10px monospace';
        ctx.textAlign = 'center';
        ctx.fillText(id.split('_')[0], x, y + 20);
      });

      nexusState.connections.forEach(conn => {
        const fromOrgan = nexusState.organs[conn.from];
        const toOrgan = nexusState.organs[conn.to];
        if (!fromOrgan || !toOrgan) return;

        const fromIdx = Object.keys(nexusState.organs).indexOf(conn.from);
        const toIdx = Object.keys(nexusState.organs).indexOf(conn.to);
        
        const fromAngle = (fromIdx / organs.length) * Math.PI * 2 + time * 0.05 + fromOrgan.phase;
        const toAngle = (toIdx / organs.length) * Math.PI * 2 + time * 0.05 + toOrgan.phase;
        
        const fromX = centerX + (torusR + fromOrgan.energy * 10) * Math.cos(fromAngle);
        const fromY = centerY + (tubeR + fromOrgan.sovereignty * 5) * Math.sin(fromAngle) * 0.5;
        const toX = centerX + (torusR + toOrgan.energy * 10) * Math.cos(toAngle);
        const toY = centerY + (tubeR + toOrgan.sovereignty * 5) * Math.sin(toAngle) * 0.5;

        ctx.strokeStyle = `rgba(0, 255, 0, ${conn.weight * 0.5})`;
        ctx.lineWidth = conn.weight * 2;
        ctx.beginPath();
        ctx.moveTo(fromX, fromY);
        ctx.lineTo(toX, toY);
        ctx.stroke();
      });

      for (let i = 0; i < 50; i++) {
        const angle = (i / 50) * Math.PI * 2 + time * 0.3;
        const r = torusR + Math.sin(time * 2 + i) * tubeR;
        const x = centerX + r * Math.cos(angle);
        const y = centerY + tubeR * Math.sin(angle + time) * 0.5;
        
        ctx.fillStyle = `rgba(0, 255, 0, ${0.3 + Math.sin(time + i) * 0.2})`;
        ctx.beginPath();
        ctx.arc(x, y, 1, 0, Math.PI * 2);
        ctx.fill();
      }

      animationRef.current = requestAnimationFrame(animate);
    };

    animate();
    return () => cancelAnimationFrame(animationRef.current);
  }, [nexusState]);

  const getTypeColor = (type: string) => {
    const colors: Record<string, string> = {
      'CAOS': 'text-red-400',
      'VECTOR': 'text-amber-400',
      'ORDEN': 'text-blue-400',
      'SINTESIS': 'text-cyan-400'
    };
    return colors[type] || 'text-green-400';
  };

  return (
    <div className="p-4 bg-black/90 border border-green-500/30 rounded-lg" data-testid="temporal-nexus">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-green-400 font-mono text-lg">🌌 NEXO TEMPORAL</h2>
        <div className="flex items-center gap-2">
          <button
            onClick={executeMudra}
            disabled={isMudraRunning}
            className="px-3 py-1 bg-purple-900/50 border border-purple-500/50 rounded text-purple-400 text-sm hover:bg-purple-800/50 transition-colors disabled:opacity-50"
            data-testid="button-mudra"
          >
            {isMudraRunning ? '🌀...' : '🌌 MUDRA'}
          </button>
          <button
            onClick={executeTick}
            className="px-3 py-1 bg-green-900/50 border border-green-500/50 rounded text-green-400 text-sm hover:bg-green-800/50 transition-colors"
            data-testid="button-tick"
          >
            ⚡ TICK
          </button>
          <button
            onClick={() => setIsAutoTicking(!isAutoTicking)}
            className={`px-3 py-1 border rounded text-sm transition-colors ${
              isAutoTicking 
                ? 'bg-cyan-900/50 border-cyan-500/50 text-cyan-400' 
                : 'bg-gray-900/50 border-gray-500/50 text-gray-400'
            }`}
            data-testid="button-auto-tick"
          >
            {isAutoTicking ? '⏸ AUTO' : '▶ AUTO'}
          </button>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div className="space-y-3">
          <div className="relative">
            <canvas
              ref={canvasRef}
              width={300}
              height={200}
              className="w-full border border-green-500/20 rounded bg-black"
              data-testid="nexus-canvas"
            />
            {nexusState && (
              <div className="absolute top-2 left-2 text-xs font-mono text-green-400/80">
                <div>Fase: {nexusState.nexus_phase.toFixed(3)} rad</div>
                <div>Cristales: {nexusState.time_crystals_total}</div>
                <div>Soberanía: {nexusState.total_sovereignty.toFixed(2)}</div>
              </div>
            )}
          </div>

          <div className="flex items-center gap-2">
            <span className="text-green-400/70 text-xs">Compasión:</span>
            <input
              type="range"
              min="0"
              max="1"
              step="0.1"
              value={compassionFactor}
              onChange={(e) => setCompassionFactor(parseFloat(e.target.value))}
              className="flex-1 accent-green-500"
              data-testid="slider-compassion"
            />
            <span className="text-green-400 text-xs w-8">{compassionFactor.toFixed(1)}</span>
          </div>

          {nexusState?.clock_state && (
            <div className="grid grid-cols-2 gap-2 text-xs font-mono">
              <div className="p-2 bg-green-900/20 rounded border border-green-500/20">
                <div className="text-green-400/60">S</div>
                <div className="text-green-400">{nexusState.clock_state.s.toFixed(4)}</div>
              </div>
              <div className="p-2 bg-green-900/20 rounded border border-green-500/20">
                <div className="text-green-400/60">DOE</div>
                <div className="text-green-400">{nexusState.clock_state.doe.toFixed(2)}</div>
              </div>
              <div className="p-2 bg-green-900/20 rounded border border-green-500/20">
                <div className="text-green-400/60">Colapsos</div>
                <div className="text-cyan-400">{nexusState.clock_state.collapse_count}</div>
              </div>
              <div className="p-2 bg-green-900/20 rounded border border-green-500/20">
                <div className="text-green-400/60">Ticks</div>
                <div className="text-green-400">{nexusState.clock_state.tick_count}</div>
              </div>
            </div>
          )}
        </div>

        <div className="space-y-3">
          <div className="text-xs font-mono text-green-400/80 mb-1">ÓRGANOS CUÁNTICOS</div>
          <div className="space-y-1 max-h-[140px] overflow-y-auto scrollbar-thin scrollbar-thumb-green-500/30">
            {nexusState && Object.entries(nexusState.organs).map(([id, organ]) => (
              <div 
                key={id}
                className="p-2 bg-gray-900/50 rounded border border-green-500/10 text-xs font-mono"
                data-testid={`organ-${id}`}
              >
                <div className="flex justify-between items-center">
                  <span className={getTypeColor(organ.type)}>{id}</span>
                  <span className="text-green-400/60">{organ.type}</span>
                </div>
                <div className="flex justify-between text-green-400/50 mt-1">
                  <span>E: {organ.energy.toFixed(2)}</span>
                  <span>S: {organ.sovereignty.toFixed(2)}</span>
                  <span>💎 {organ.crystals}</span>
                </div>
              </div>
            ))}
          </div>

          <div className="text-xs font-mono text-cyan-400/80 mb-1">TIME CRYSTALS RECIENTES</div>
          <div className="space-y-1 max-h-[100px] overflow-y-auto scrollbar-thin scrollbar-thumb-cyan-500/30">
            <AnimatePresence>
              {recentCrystals.map((crystal) => (
                <motion.div
                  key={crystal.id}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: 20 }}
                  className="p-2 bg-cyan-900/20 rounded border border-cyan-500/20 text-xs font-mono"
                  data-testid={`crystal-${crystal.id}`}
                >
                  <div className="flex justify-between">
                    <span className="text-cyan-400">#{crystal.id.slice(0, 8)}</span>
                    <span className={`${
                      crystal.class === 'OMEGA' ? 'text-purple-400' :
                      crystal.class === 'ALPHA' ? 'text-amber-400' :
                      crystal.class === 'BETA' ? 'text-blue-400' : 'text-gray-400'
                    }`}>{crystal.class}</span>
                  </div>
                  <div className="text-cyan-400/50">
                    FD: {crystal.fractal_dimension.toFixed(2)} | AV: {crystal.aesthetic_value.toFixed(2)}
                  </div>
                </motion.div>
              ))}
            </AnimatePresence>
          </div>
        </div>
      </div>

      {lastTick && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className={`mt-3 p-2 rounded border text-xs font-mono ${
            lastTick.result_type === 'COLLAPSE_COMPASSIONATE' 
              ? 'bg-purple-900/30 border-purple-500/30 text-purple-400'
              : 'bg-green-900/30 border-green-500/30 text-green-400'
          }`}
          data-testid="last-tick"
        >
          <span className="opacity-70">Último tick:</span>{' '}
          <span className="font-bold">{lastTick.result_type}</span>{' '}
          <span>| Energía: +{lastTick.energy_generated.toFixed(2)}</span>
        </motion.div>
      )}

      <AnimatePresence>
        {mudraResult && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="mt-3 p-3 bg-purple-900/20 border border-purple-500/30 rounded-lg"
            data-testid="mudra-result"
          >
            <div className="flex justify-between items-center mb-2">
              <h3 className="text-purple-400 font-mono text-sm">🌌 MUDRA DE SINCRONIZACIÓN</h3>
              <button 
                onClick={() => setMudraResult(null)}
                className="text-purple-400/50 hover:text-purple-400 text-xs"
              >
                ✕
              </button>
            </div>
            
            <div className="grid grid-cols-3 gap-2 mb-2">
              {mudraResult.steps.map((step, i) => (
                <div 
                  key={i}
                  className="p-2 bg-black/30 rounded border border-purple-500/20 text-xs font-mono"
                >
                  <div className="text-purple-300 text-[10px]">{step.name}</div>
                  {step.result_type && <div className="text-cyan-400">{String(step.result_type)}</div>}
                  {step.pattern && <div className="text-amber-400">{String(step.pattern)}</div>}
                  {step.exchanges_made !== undefined && (
                    <div className="text-green-400">Intercambios: {Number(step.exchanges_made)}</div>
                  )}
                </div>
              ))}
            </div>

            {mudraResult.nft_format?.image && (
              <div className="flex items-center gap-3 mt-2 p-2 bg-black/40 rounded">
                <img 
                  src={mudraResult.nft_format.image} 
                  alt="Time Crystal NFT" 
                  className="w-16 h-16 rounded"
                />
                <div className="text-xs font-mono">
                  <div className="text-cyan-400">Time Crystal NFT</div>
                  <div className="text-cyan-400/60">
                    ID: {mudraResult.time_crystal?.id.slice(0, 12)}
                  </div>
                  <div className="text-purple-400">
                    Clase: {mudraResult.time_crystal?.class}
                  </div>
                </div>
              </div>
            )}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
