import { useEffect, useRef, useState } from 'react';
import { motion } from 'framer-motion';

interface ResonanceFluctuationGraphProps {
  resonance: {
    Bio: number;
    Social: number;
    Tech: number;
    Cosmic: number;
  };
  entropy: number;
  stress: number;
}

export function ResonanceFluctuationGraph({ resonance, entropy, stress }: ResonanceFluctuationGraphProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [history, setHistory] = useState<number[][]>([]);
  const animationRef = useRef<number>(0);

  useEffect(() => {
    const values = [resonance.Bio, resonance.Social, resonance.Tech, resonance.Cosmic];
    setHistory(prev => {
      const newHistory = [...prev, values];
      return newHistory.slice(-100);
    });
  }, [resonance]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const draw = () => {
      const width = canvas.width;
      const height = canvas.height;

      ctx.fillStyle = 'rgba(0, 0, 0, 0.1)';
      ctx.fillRect(0, 0, width, height);

      const colors = ['#00ffff', '#ffbf00', '#bf00ff', '#00ff88'];
      const labels = ['BIO', 'SOC', 'TECH', 'COSM'];

      history.forEach((values, i) => {
        const x = (i / 100) * width;
        
        values.forEach((val, j) => {
          const y = height - (val / 100) * height * 0.8 - 10;
          
          ctx.beginPath();
          ctx.arc(x, y, 1.5, 0, Math.PI * 2);
          ctx.fillStyle = colors[j];
          ctx.fill();

          if (i > 0 && history[i - 1]) {
            const prevX = ((i - 1) / 100) * width;
            const prevY = height - (history[i - 1][j] / 100) * height * 0.8 - 10;
            
            ctx.beginPath();
            ctx.moveTo(prevX, prevY);
            ctx.lineTo(x, y);
            ctx.strokeStyle = colors[j] + '60';
            ctx.lineWidth = 1;
            ctx.stroke();
          }
        });
      });

      const harmony = (resonance.Bio + resonance.Social + resonance.Tech + resonance.Cosmic) / 4;
      const centerY = height / 2;
      const amplitude = 20 * (1 - stress);
      const frequency = 0.05 + entropy * 0.1;
      
      ctx.beginPath();
      ctx.strokeStyle = `hsla(${180 + harmony}, 80%, 60%, 0.6)`;
      ctx.lineWidth = 2;
      
      for (let x = 0; x < width; x++) {
        const y = centerY + Math.sin(x * frequency + Date.now() * 0.002) * amplitude;
        if (x === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.stroke();

      ctx.fillStyle = '#ffffff20';
      ctx.font = '9px monospace';
      labels.forEach((label, i) => {
        ctx.fillStyle = colors[i];
        ctx.fillText(`${label}: ${Math.round(resonance[['Bio', 'Social', 'Tech', 'Cosmic'][i] as keyof typeof resonance])}%`, 5, 12 + i * 12);
      });

      animationRef.current = requestAnimationFrame(draw);
    };

    draw();

    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [history, resonance, entropy, stress]);

  return (
    <motion.div 
      className="relative w-full h-full bg-black/80 rounded-lg overflow-hidden border border-cyan-500/30"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
    >
      <div className="absolute top-2 right-2 z-10">
        <span className="text-[10px] font-mono text-cyan-400/60">RESONANCE FLUX</span>
      </div>
      <canvas 
        ref={canvasRef} 
        width={350} 
        height={180}
        className="w-full h-full"
      />
      <div className="absolute bottom-2 left-2 right-2 flex justify-between text-[8px] font-mono text-gray-500">
        <span>-100 ticks</span>
        <span>HARMONY: {Math.round((resonance.Bio + resonance.Social + resonance.Tech + resonance.Cosmic) / 4)}%</span>
        <span>NOW</span>
      </div>
    </motion.div>
  );
}
