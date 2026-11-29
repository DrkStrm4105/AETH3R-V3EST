import { useRef, useEffect, useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Atom } from 'lucide-react';

interface EntangledPair {
  id: number;
  particleA: { x: number; y: number; spin: number };
  particleB: { x: number; y: number; spin: number };
  correlation: number;
  age: number;
}

interface EntanglementVisualizerProps {
  processCount: number;
  entropy: number;
  returnNodes: number;
}

export function EntanglementVisualizer({ processCount, entropy, returnNodes }: EntanglementVisualizerProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [pairs, setPairs] = useState<EntangledPair[]>([] as EntangledPair[]);
  const animationRef = useRef<number | undefined>(undefined);
  const timeRef = useRef<number>(0);

  useEffect(() => {
    const numPairs = Math.min(6, Math.floor(processCount / 2) + returnNodes);
    const newPairs: EntangledPair[] = [];
    
    for (let i = 0; i < numPairs; i++) {
      const angle = (i / numPairs) * Math.PI * 2;
      const radius = 30 + Math.random() * 20;
      const spin = Math.random() > 0.5 ? 1 : -1;
      
      newPairs.push({
        id: i,
        particleA: {
          x: 50 + Math.cos(angle) * radius,
          y: 50 + Math.sin(angle) * radius,
          spin: spin
        },
        particleB: {
          x: 50 + Math.cos(angle + Math.PI) * radius,
          y: 50 + Math.sin(angle + Math.PI) * radius,
          spin: -spin
        },
        correlation: 0.8 + Math.random() * 0.2,
        age: Math.random() * 100
      });
    }
    
    setPairs(newPairs);
  }, [processCount, returnNodes]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    
    const draw = () => {
      timeRef.current += 0.02;
      const t = timeRef.current;
      
      const width = canvas.width;
      const height = canvas.height;
      
      ctx.fillStyle = 'rgba(0, 0, 0, 0.1)';
      ctx.fillRect(0, 0, width, height);
      
      const cx = width / 2;
      const cy = height / 2;
      const scale = Math.min(width, height) / 100;
      
      pairs.forEach((pair, idx) => {
        const oscillation = Math.sin(t * 2 + idx) * 5;
        const ax = (pair.particleA.x + oscillation) * scale;
        const ay = pair.particleA.y * scale;
        const bx = (pair.particleB.x - oscillation) * scale;
        const by = pair.particleB.y * scale;
        
        ctx.beginPath();
        ctx.moveTo(ax, ay);
        
        const midX = (ax + bx) / 2;
        const midY = (ay + by) / 2;
        const wave = Math.sin(t * 3 + idx * 0.5) * 10;
        
        ctx.quadraticCurveTo(midX, midY + wave, bx, by);
        
        const gradient = ctx.createLinearGradient(ax, ay, bx, by);
        gradient.addColorStop(0, pair.particleA.spin > 0 ? 'rgba(34, 211, 238, 0.6)' : 'rgba(236, 72, 153, 0.6)');
        gradient.addColorStop(0.5, `rgba(168, 85, 247, ${0.3 + Math.abs(Math.sin(t * 4)) * 0.3})`);
        gradient.addColorStop(1, pair.particleB.spin > 0 ? 'rgba(34, 211, 238, 0.6)' : 'rgba(236, 72, 153, 0.6)');
        
        ctx.strokeStyle = gradient;
        ctx.lineWidth = 1 + pair.correlation;
        ctx.stroke();
        
        const pulseA = 3 + Math.sin(t * 4 + idx) * 1;
        ctx.beginPath();
        ctx.arc(ax, ay, pulseA, 0, Math.PI * 2);
        ctx.fillStyle = pair.particleA.spin > 0 ? '#22d3ee' : '#ec4899';
        ctx.fill();
        ctx.strokeStyle = 'rgba(255,255,255,0.5)';
        ctx.lineWidth = 0.5;
        ctx.stroke();
        
        const pulseB = 3 + Math.sin(t * 4 + idx + Math.PI) * 1;
        ctx.beginPath();
        ctx.arc(bx, by, pulseB, 0, Math.PI * 2);
        ctx.fillStyle = pair.particleB.spin > 0 ? '#22d3ee' : '#ec4899';
        ctx.fill();
        ctx.strokeStyle = 'rgba(255,255,255,0.5)';
        ctx.lineWidth = 0.5;
        ctx.stroke();
        
        ctx.font = '8px monospace';
        ctx.fillStyle = 'rgba(255,255,255,0.6)';
        ctx.fillText(pair.particleA.spin > 0 ? '↑' : '↓', ax - 3, ay - 6);
        ctx.fillText(pair.particleB.spin > 0 ? '↑' : '↓', bx - 3, by - 6);
      });
      
      if (entropy > 0.3) {
        for (let i = 0; i < 3; i++) {
          const x = Math.random() * width;
          const y = Math.random() * height;
          ctx.beginPath();
          ctx.arc(x, y, 1, 0, Math.PI * 2);
          ctx.fillStyle = `rgba(255, 255, 255, ${entropy * 0.3})`;
          ctx.fill();
        }
      }
      
      animationRef.current = requestAnimationFrame(draw);
    };
    
    draw();
    
    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [pairs, entropy]);

  return (
    <Card className="h-full bg-card/50 backdrop-blur-sm flex flex-col" data-testid="entanglement-visualizer">
      <CardHeader className="py-2 px-3 border-b border-border">
        <CardTitle className="text-xs font-mono uppercase tracking-wider flex items-center gap-2">
          <Atom className="w-3 h-3 text-purple-400" />
          ENTANGLEMENT
          <span className="text-[10px] text-muted-foreground ml-auto">{pairs.length} pairs</span>
        </CardTitle>
      </CardHeader>
      <CardContent className="flex-1 p-1 overflow-hidden">
        <canvas 
          ref={canvasRef}
          width={200}
          height={100}
          className="w-full h-full rounded"
          style={{ background: 'rgba(0,0,0,0.3)' }}
        />
        <div className="flex justify-between text-[8px] mt-1 px-1">
          <span className="text-cyan-400">↑ Spin Up</span>
          <span className="text-purple-400">⟨ψ|φ⟩ Correlated</span>
          <span className="text-pink-400">↓ Spin Down</span>
        </div>
      </CardContent>
    </Card>
  );
}
