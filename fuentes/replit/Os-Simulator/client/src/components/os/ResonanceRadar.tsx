import { useRef, useEffect } from 'react';

interface Resonance {
  Bio: number;
  Social: number;
  Tech: number;
  Cosmic: number;
}

interface ResonanceRadarProps {
  resonance?: Resonance;
  stress?: number;
  returnNodes?: number;
  vorticeActive?: boolean;
}

const DIMENSIONS = ['Bio', 'Social', 'Tech', 'Cosmic'] as const;
const COLORS = {
  Bio: '#22c55e',
  Social: '#f59e0b', 
  Tech: '#3b82f6',
  Cosmic: '#a855f7'
};
const LABELS = {
  Bio: '🌱',
  Social: '🤝',
  Tech: '⚡',
  Cosmic: '✦'
};

export function ResonanceRadar({ resonance, stress = 0, returnNodes = 0, vorticeActive = false }: ResonanceRadarProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const rotationRef = useRef(0);
  
  const defaultResonance: Resonance = { Bio: 50, Social: 50, Tech: 50, Cosmic: 50 };
  const res = resonance || defaultResonance;
  
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    
    let animationId: number;
    
    const draw = () => {
      const width = canvas.width;
      const height = canvas.height;
      const centerX = width / 2;
      const centerY = height / 2;
      const maxRadius = Math.min(width, height) / 2 - 25;
      
      // Update rotation for vortice animation (reverse direction)
      if (vorticeActive) {
        rotationRef.current -= 0.03; // Counter-clockwise (absorption)
      }
      
      ctx.clearRect(0, 0, width, height);
      
      // Apply rotation transform for vortice mode
      if (vorticeActive) {
        ctx.save();
        ctx.translate(centerX, centerY);
        ctx.rotate(rotationRef.current);
        ctx.translate(-centerX, -centerY);
      }
    
      for (let ring = 1; ring <= 4; ring++) {
        ctx.beginPath();
        ctx.arc(centerX, centerY, (maxRadius / 4) * ring, 0, Math.PI * 2);
        ctx.strokeStyle = vorticeActive 
          ? `rgba(168, 85, 247, ${0.3 + ring * 0.15})` 
          : `rgba(100, 100, 100, ${0.2 + ring * 0.1})`;
        ctx.lineWidth = 1;
        ctx.stroke();
      }
      
      DIMENSIONS.forEach((dim, i) => {
        const angle = (i / 4) * Math.PI * 2 - Math.PI / 2;
        const x = centerX + Math.cos(angle) * maxRadius;
        const y = centerY + Math.sin(angle) * maxRadius;
        
        ctx.beginPath();
        ctx.moveTo(centerX, centerY);
        ctx.lineTo(x, y);
        ctx.strokeStyle = 'rgba(100, 100, 100, 0.3)';
        ctx.stroke();
        
        const labelX = centerX + Math.cos(angle) * (maxRadius + 15);
        const labelY = centerY + Math.sin(angle) * (maxRadius + 15);
        ctx.font = '14px sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillStyle = COLORS[dim];
        ctx.fillText(LABELS[dim], labelX, labelY);
      });
      
      ctx.beginPath();
      DIMENSIONS.forEach((dim, i) => {
        const angle = (i / 4) * Math.PI * 2 - Math.PI / 2;
        const value = res[dim] / 100;
        const r = value * maxRadius;
        const x = centerX + Math.cos(angle) * r;
        const y = centerY + Math.sin(angle) * r;
        
        if (i === 0) {
          ctx.moveTo(x, y);
        } else {
          ctx.lineTo(x, y);
        }
      });
      ctx.closePath();
      
      const gradient = ctx.createRadialGradient(centerX, centerY, 0, centerX, centerY, maxRadius);
      if (vorticeActive) {
        gradient.addColorStop(0, 'rgba(168, 85, 247, 0.6)');
        gradient.addColorStop(1, 'rgba(255, 0, 255, 0.2)');
      } else {
        gradient.addColorStop(0, 'rgba(0, 255, 255, 0.4)');
        gradient.addColorStop(1, 'rgba(168, 85, 247, 0.2)');
      }
      ctx.fillStyle = gradient;
      ctx.fill();
      
      ctx.strokeStyle = vorticeActive ? 'rgba(168, 85, 247, 0.9)' : 'rgba(0, 255, 255, 0.8)';
      ctx.lineWidth = 2;
      ctx.stroke();
      
      DIMENSIONS.forEach((dim, i) => {
        const angle = (i / 4) * Math.PI * 2 - Math.PI / 2;
        const value = res[dim] / 100;
        const r = value * maxRadius;
        const x = centerX + Math.cos(angle) * r;
        const y = centerY + Math.sin(angle) * r;
        
        ctx.beginPath();
        ctx.arc(x, y, 5, 0, Math.PI * 2);
        ctx.fillStyle = COLORS[dim];
        ctx.fill();
        ctx.strokeStyle = '#fff';
        ctx.lineWidth = 1;
        ctx.stroke();
      });
      
      // Restore context if vortice mode
      if (vorticeActive) {
        ctx.restore();
      }
      
      if (stress > 0) {
        ctx.beginPath();
        ctx.arc(centerX, centerY, 8, 0, Math.PI * 2);
        const stressIntensity = Math.min(1, stress / 100);
        ctx.fillStyle = `rgba(255, ${Math.floor(100 - stressIntensity * 100)}, 0, ${0.5 + stressIntensity * 0.5})`;
        ctx.fill();
      } else {
        ctx.beginPath();
        ctx.arc(centerX, centerY, 6, 0, Math.PI * 2);
        ctx.fillStyle = vorticeActive ? 'rgba(168, 85, 247, 0.9)' : 'rgba(0, 255, 255, 0.8)';
        ctx.fill();
      }
      
      // Continue animation if vortice is active
      if (vorticeActive) {
        animationId = requestAnimationFrame(draw);
      }
    };
    
    draw();
    
    return () => {
      if (animationId) {
        cancelAnimationFrame(animationId);
      }
    };
  }, [res, stress, vorticeActive]);
  
  const avgResonance = (res.Bio + res.Social + res.Tech + res.Cosmic) / 4;
  
  return (
    <div 
      className="bg-black/80 border border-cyan-500/30 rounded-lg p-3"
      data-testid="resonance-radar-widget"
    >
      <div className="flex items-center gap-2 mb-2">
        <div className="w-2 h-2 rounded-full bg-purple-500 animate-pulse" />
        <span className="text-purple-400 text-xs font-mono uppercase tracking-wider">
          Multivector Resonance
        </span>
      </div>
      
      <div className="flex gap-3 items-center">
        <canvas 
          ref={canvasRef}
          width={120}
          height={120}
          className="rounded"
          data-testid="resonance-canvas"
        />
        
        <div className="flex flex-col gap-1 text-[10px] font-mono flex-1">
          {DIMENSIONS.map(dim => (
            <div key={dim} className="flex items-center gap-2">
              <span style={{ color: COLORS[dim] }}>{LABELS[dim]}</span>
              <div className="flex-1 h-1.5 bg-gray-800 rounded overflow-hidden">
                <div 
                  className="h-full transition-all duration-500"
                  style={{
                    width: `${res[dim]}%`,
                    backgroundColor: COLORS[dim]
                  }}
                />
              </div>
              <span className="text-gray-400 w-8 text-right">{res[dim].toFixed(0)}</span>
            </div>
          ))}
          
          <div className="mt-2 pt-2 border-t border-gray-700">
            <div className="flex justify-between text-gray-400">
              <span>Σ Resonance</span>
              <span className={avgResonance > 60 ? 'text-green-400' : avgResonance < 40 ? 'text-red-400' : 'text-yellow-400'}>
                {avgResonance.toFixed(1)}%
              </span>
            </div>
            <div className="flex justify-between text-gray-400">
              <span>Stress</span>
              <span className={stress > 50 ? 'text-red-400' : stress > 20 ? 'text-yellow-400' : 'text-green-400'}>
                {stress.toFixed(1)}
              </span>
            </div>
            {returnNodes > 0 && (
              <div className="flex justify-between text-cyan-400">
                <span>Return Nodes</span>
                <span>{returnNodes}</span>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
