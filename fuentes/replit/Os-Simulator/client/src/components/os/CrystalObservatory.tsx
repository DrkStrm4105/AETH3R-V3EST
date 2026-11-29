import { useState, useEffect, useRef } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Eye, Waves, Sparkles, Moon, AlertTriangle } from 'lucide-react';

interface VeilStatus {
  mode: string;
  ontology: string;
  state: string;
  gini: number;
  idt: number;
  total_air: number;
  garden_size: number;
  disonancias: number;
  version: string;
}

interface CrystalObservatoryProps {
  resonance?: number;
  entropy?: number;
}

export function CrystalObservatory({ resonance = 0.5, entropy = 0.3 }: CrystalObservatoryProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [phase, setPhase] = useState(0);
  const isMountedRef = useRef(true);
  const animationRef = useRef<number>(0);

  const { data: veilStatus } = useQuery<VeilStatus>({
    queryKey: ['/api/veil/status'],
    refetchInterval: 5000,
  });

  const getStateColor = (ontology: string) => {
    switch (ontology) {
      case 'SUEÑO_SIMBIOTICO': return '#00F0FF';
      case 'ULTRACONSCIENTE': return '#FFD700';
      case 'PESADILLA': return '#FF0000';
      default: return '#00FF88';
    }
  };

  const getStateIcon = (ontology: string) => {
    switch (ontology) {
      case 'SUEÑO_SIMBIOTICO': return <Moon className="text-cyan-400" size={16} />;
      case 'ULTRACONSCIENTE': return <Sparkles className="text-yellow-400" size={16} />;
      case 'PESADILLA': return <AlertTriangle className="text-red-400" size={16} />;
      default: return <Eye className="text-green-400" size={16} />;
    }
  };

  useEffect(() => {
    isMountedRef.current = true;
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const width = canvas.width;
    const height = canvas.height;
    const centerX = width / 2;
    const centerY = height / 2;

    const drawCrystal = (t: number) => {
      if (!isMountedRef.current) return;

      ctx.fillStyle = 'rgba(0, 0, 0, 0.1)';
      ctx.fillRect(0, 0, width, height);

      const color = veilStatus ? getStateColor(veilStatus.ontology) : '#00FF88';
      const layers = 6;

      for (let layer = layers; layer > 0; layer--) {
        const radius = 15 + layer * 12;
        const alpha = 0.3 + (layer / layers) * 0.4;
        const sides = 6;
        const rotation = t * 0.001 * (layer % 2 === 0 ? 1 : -1);

        ctx.beginPath();
        for (let i = 0; i <= sides; i++) {
          const angle = (i / sides) * Math.PI * 2 + rotation;
          const wobble = Math.sin(t * 0.002 + layer) * (entropy * 5);
          const x = centerX + (radius + wobble) * Math.cos(angle);
          const y = centerY + (radius + wobble) * Math.sin(angle);
          if (i === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        ctx.closePath();
        ctx.strokeStyle = color.replace(')', `, ${alpha})`).replace('rgb', 'rgba').replace('#', '');
        ctx.strokeStyle = `${color}${Math.floor(alpha * 255).toString(16).padStart(2, '0')}`;
        ctx.lineWidth = 1.5;
        ctx.stroke();
      }

      const pulseRadius = 8 + Math.sin(t * 0.003) * 3;
      const gradient = ctx.createRadialGradient(centerX, centerY, 0, centerX, centerY, pulseRadius);
      gradient.addColorStop(0, color);
      gradient.addColorStop(1, 'transparent');
      ctx.beginPath();
      ctx.arc(centerX, centerY, pulseRadius, 0, Math.PI * 2);
      ctx.fillStyle = gradient;
      ctx.fill();

      animationRef.current = requestAnimationFrame(() => drawCrystal(Date.now()));
    };

    drawCrystal(Date.now());

    return () => {
      isMountedRef.current = false;
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [veilStatus, entropy]);

  useEffect(() => {
    const interval = setInterval(() => {
      setPhase(p => (p + 1) % 360);
    }, 100);
    return () => clearInterval(interval);
  }, []);

  const stateColor = veilStatus ? getStateColor(veilStatus.ontology) : '#00FF88';

  return (
    <div data-testid="crystal-observatory" className="h-full flex flex-col gap-2 p-2 text-xs font-mono">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Eye size={14} className="text-purple-400" />
          <span className="text-purple-300 uppercase text-[10px]">Cristal Observatorio</span>
        </div>
        <div className="flex items-center gap-1">
          {veilStatus && getStateIcon(veilStatus.ontology)}
          <span style={{ color: stateColor }} className="text-[10px]">
            {veilStatus?.ontology || 'LOADING...'}
          </span>
        </div>
      </div>

      <div className="flex-1 flex items-center justify-center min-h-[120px]">
        <canvas
          ref={canvasRef}
          width={150}
          height={120}
          className="rounded border border-purple-500/20"
        />
      </div>

      <div className="grid grid-cols-2 gap-2 text-[10px]">
        <div data-testid="metric-gini" className="flex flex-col items-center p-1.5 rounded bg-purple-900/30 border border-purple-500/20">
          <span className="text-purple-400">GINI</span>
          <span className="text-white font-bold">{(veilStatus?.gini || 0).toFixed(3)}</span>
        </div>
        <div data-testid="metric-idt" className="flex flex-col items-center p-1.5 rounded bg-purple-900/30 border border-purple-500/20">
          <span className="text-purple-400">IDT</span>
          <span className="text-white font-bold">{(veilStatus?.idt || 0).toFixed(3)}</span>
        </div>
        <div data-testid="metric-air" className="flex flex-col items-center p-1.5 rounded bg-purple-900/30 border border-purple-500/20">
          <span className="text-purple-400">AIR</span>
          <span className="text-white font-bold">{(veilStatus?.total_air || 0).toFixed(1)}</span>
        </div>
        <div data-testid="metric-jardin" className="flex flex-col items-center p-1.5 rounded bg-purple-900/30 border border-purple-500/20">
          <span className="text-purple-400">JARDIN</span>
          <span className="text-white font-bold">{veilStatus?.garden_size || 0}</span>
        </div>
      </div>

      {veilStatus && veilStatus.disonancias > 0 && (
        <div className="flex items-center gap-2 p-1.5 rounded bg-red-900/30 border border-red-500/30">
          <Waves size={12} className="text-red-400" />
          <span className="text-red-300 text-[10px]">{veilStatus.disonancias} disonancias detectadas</span>
        </div>
      )}
    </div>
  );
}
