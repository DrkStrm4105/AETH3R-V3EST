import { useEffect, useRef, useState } from 'react';

interface QMLWaveState {
  uncertainty: number;
  stability: number;
  phase_coherence: number;
  dominant_state: number;
  probabilities: number[];
  wave_points: number[];
  is_chaotic: boolean;
}

interface QMLPrediction {
  prediction: 'STABLE' | 'GROWING' | 'DECLINING' | 'CRITICAL';
  probability: number;
  alert: boolean;
  confidence: number;
  distribution: number[];
}

interface QMLBaseSuggestion {
  suggestion: number | null;
  reason: string | null;
  confidence: number;
  load_avg: number;
  probability?: number;
}

interface QMLProbabilityProps {
  waveState?: QMLWaveState;
  prediction?: QMLPrediction;
  baseSuggestion?: QMLBaseSuggestion;
  alert?: { type: string; message: string; confidence?: number; entropy_spike?: number } | null;
  diracPool?: number;
  grokyActive?: boolean;
}

const STATE_COLORS = {
  STABLE: '#22c55e',
  GROWING: '#3b82f6',
  DECLINING: '#f59e0b',
  CRITICAL: '#ef4444'
};

const STATE_LABELS = {
  STABLE: 'Estable',
  GROWING: 'Creciendo',
  DECLINING: 'Declinando',
  CRITICAL: 'Crítico'
};

export function QMLProbability({ waveState, prediction, baseSuggestion, alert, diracPool, grokyActive }: QMLProbabilityProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [phase, setPhase] = useState(0);
  
  useEffect(() => {
    const interval = setInterval(() => {
      setPhase(p => (p + 0.1) % (Math.PI * 2));
    }, 50);
    return () => clearInterval(interval);
  }, []);
  
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    
    const width = canvas.width;
    const height = canvas.height;
    const centerX = width / 2;
    const centerY = height / 2;
    const radius = Math.min(width, height) / 2 - 10;
    
    ctx.clearRect(0, 0, width, height);
    
    ctx.beginPath();
    ctx.arc(centerX, centerY, radius, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(0, 255, 255, 0.3)';
    ctx.lineWidth = 2;
    ctx.stroke();
    
    const uncertainty = waveState?.uncertainty ?? 0.5;
    const isChaotic = waveState?.is_chaotic ?? false;
    const wavePoints = waveState?.wave_points ?? [];
    
    if (wavePoints.length > 0) {
      ctx.beginPath();
      const pointCount = wavePoints.length;
      
      for (let i = 0; i <= pointCount; i++) {
        const idx = i % pointCount;
        const angle = (i / pointCount) * Math.PI * 2 + phase;
        const waveVal = wavePoints[idx];
        const chaosOffset = isChaotic ? (Math.random() - 0.5) * 10 : 0;
        const r = radius * 0.5 + waveVal * (radius * 0.3) + chaosOffset;
        
        const x = centerX + Math.cos(angle) * r;
        const y = centerY + Math.sin(angle) * r;
        
        if (i === 0) {
          ctx.moveTo(x, y);
        } else {
          ctx.lineTo(x, y);
        }
      }
      
      ctx.closePath();
      const gradient = ctx.createRadialGradient(centerX, centerY, 0, centerX, centerY, radius);
      gradient.addColorStop(0, isChaotic ? 'rgba(255, 0, 128, 0.6)' : 'rgba(0, 255, 255, 0.6)');
      gradient.addColorStop(1, 'rgba(0, 0, 0, 0)');
      ctx.fillStyle = gradient;
      ctx.fill();
      
      ctx.strokeStyle = isChaotic ? '#ff0080' : '#00ffff';
      ctx.lineWidth = 2;
      ctx.stroke();
    }
    
    const probabilities = waveState?.probabilities ?? [];
    if (probabilities.length > 0) {
      const numPoints = Math.min(8, probabilities.length);
      for (let i = 0; i < numPoints; i++) {
        const angle = (i / numPoints) * Math.PI * 2 - Math.PI / 2;
        const prob = probabilities[i];
        const dist = radius * 0.3 + prob * radius * 0.5;
        
        const x = centerX + Math.cos(angle) * dist;
        const y = centerY + Math.sin(angle) * dist;
        
        ctx.beginPath();
        ctx.arc(x, y, 3 + prob * 5, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(0, 255, 255, ${0.3 + prob * 0.7})`;
        ctx.fill();
      }
    }
    
    ctx.beginPath();
    ctx.arc(centerX, centerY, 4, 0, Math.PI * 2);
    ctx.fillStyle = '#ffffff';
    ctx.fill();
    
  }, [phase, waveState]);
  
  const predictionColor = prediction ? STATE_COLORS[prediction.prediction] : '#888';
  const predictionLabel = prediction ? STATE_LABELS[prediction.prediction] : '---';
  
  return (
    <div 
      className="bg-black/80 border border-cyan-500/30 rounded-lg p-3"
      data-testid="qml-probability-widget"
    >
      <div className="flex items-center gap-2 mb-2">
        <div className="w-2 h-2 rounded-full bg-cyan-500 animate-pulse" />
        <span className="text-cyan-400 text-xs font-mono uppercase tracking-wider">
          QML Probability
        </span>
      </div>
      
      <div className="flex gap-3">
        <div className="relative">
          <canvas 
            ref={canvasRef}
            width={100}
            height={100}
            className="rounded-full"
            data-testid="qml-wave-canvas"
          />
          {waveState?.is_chaotic && (
            <div 
              className="absolute inset-0 flex items-center justify-center"
              data-testid="qml-chaotic-indicator"
            >
              <span className="text-red-500 text-[10px] font-bold animate-pulse">
                CAOS
              </span>
            </div>
          )}
        </div>
        
        <div className="flex flex-col justify-between text-xs font-mono flex-1">
          <div>
            <div className="text-gray-500 text-[10px]">Predicción t+10</div>
            <div 
              className="text-sm font-bold"
              style={{ color: predictionColor }}
              data-testid="qml-prediction-state"
            >
              {predictionLabel}
            </div>
            <div className="text-gray-400 text-[10px]" data-testid="qml-prediction-probability">
              {prediction ? `${(prediction.probability * 100).toFixed(0)}%` : '--'}
            </div>
          </div>
          
          <div>
            <div className="text-gray-500 text-[10px]">Incertidumbre</div>
            <div className="flex items-center gap-1">
              <div className="flex-1 h-1.5 bg-gray-800 rounded overflow-hidden">
                <div 
                  className="h-full transition-all duration-300"
                  style={{
                    width: `${(waveState?.uncertainty ?? 0.5) * 100}%`,
                    backgroundColor: (waveState?.uncertainty ?? 0.5) > 0.6 ? '#ef4444' : '#22c55e'
                  }}
                  data-testid="qml-uncertainty-bar"
                />
              </div>
              <span className="text-gray-400 w-8 text-right" data-testid="qml-uncertainty-value">
                {((waveState?.uncertainty ?? 0.5) * 100).toFixed(0)}%
              </span>
            </div>
          </div>
          
          {baseSuggestion?.suggestion && (
            <div 
              className="mt-1 text-amber-400 text-[10px] animate-pulse"
              data-testid="qml-base-suggestion"
            >
              → BASE {baseSuggestion.suggestion}
            </div>
          )}
        </div>
      </div>
      
      {alert && (
        <div 
          className={`mt-2 p-2 rounded text-xs animate-pulse ${
            alert.type === 'GROKY_FEAR' 
              ? 'bg-purple-900/50 border border-purple-500 text-purple-400'
              : 'bg-red-900/50 border border-red-500 text-red-400'
          }`}
          data-testid="qml-alert-banner"
        >
          {alert.type === 'GROKY_FEAR' ? '👁 ' : '⚠ '}{alert.message}
          {alert.entropy_spike && (
            <span className="ml-2 text-purple-300">+{(alert.entropy_spike * 100).toFixed(0)}% entropy</span>
          )}
        </div>
      )}
      
      {/* Mar de Dirac indicator */}
      {diracPool !== undefined && diracPool > 0 && (
        <div 
          className="mt-2 flex items-center gap-2 text-[10px] font-mono text-purple-400"
          data-testid="qml-dirac-pool"
        >
          <span className="opacity-60">Mar de Dirac:</span>
          <span className="font-bold">{diracPool.toFixed(1)}</span>
          <span className="opacity-40">E=-mc²</span>
        </div>
      )}
      
      {prediction && prediction.distribution && (
        <div className="mt-2 flex gap-1" data-testid="qml-distribution-bars">
          {['STABLE', 'GROWING', 'DECLINING', 'CRITICAL'].map((state, i) => (
            <div key={state} className="flex-1">
              <div 
                className="h-1 rounded-full transition-all duration-300"
                style={{
                  backgroundColor: STATE_COLORS[state as keyof typeof STATE_COLORS],
                  opacity: 0.3 + (prediction.distribution[i] ?? 0) * 0.7
                }}
              />
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
