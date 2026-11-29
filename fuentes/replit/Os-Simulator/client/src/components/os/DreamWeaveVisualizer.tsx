import { useEffect, useRef, useState } from "react";
import { motion } from "framer-motion";
import { useQuery } from "@tanstack/react-query";

interface DreamWeaveProps {
  chaos?: number;
  energy?: number;
  ontology?: string;
}

export function DreamWeaveVisualizer({ chaos = 0.5, energy = 0.7, ontology = "NOMINAL" }: DreamWeaveProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const animationRef = useRef<number>(0);
  const [flowPatterns, setFlowPatterns] = useState<Array<{x: number; y: number; vx: number; vy: number; color: string; life: number}>>([]);
  
  const ontologyColors: Record<string, {primary: string; secondary: string; glow: string}> = {
    "SUEÑO_SIMBIOTICO": { primary: "#00ffff", secondary: "#0088ff", glow: "rgba(0,255,255,0.3)" },
    "ULTRACONSCIENTE": { primary: "#ffd700", secondary: "#ff8800", glow: "rgba(255,215,0,0.3)" },
    "PESADILLA": { primary: "#ff0044", secondary: "#880022", glow: "rgba(255,0,68,0.3)" },
    "NOMINAL": { primary: "#00ff88", secondary: "#008844", glow: "rgba(0,255,136,0.3)" },
    "SILENCIO": { primary: "#888888", secondary: "#444444", glow: "rgba(136,136,136,0.2)" },
  };

  const { data: kernelStatus } = useQuery({
    queryKey: ["kernel-weave"],
    queryFn: () => fetch("/api/kernel/status").then(r => r.json()).catch(() => null),
    refetchInterval: 2000,
  });

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    
    const width = canvas.width = 300;
    const height = canvas.height = 200;
    
    const colors = ontologyColors[ontology] || ontologyColors["NOMINAL"];
    const patterns: typeof flowPatterns = [];
    
    for (let i = 0; i < 50; i++) {
      patterns.push({
        x: Math.random() * width,
        y: Math.random() * height,
        vx: (Math.random() - 0.5) * 2 * (1 + chaos),
        vy: (Math.random() - 0.5) * 2 * (1 + chaos),
        color: Math.random() > 0.5 ? colors.primary : colors.secondary,
        life: Math.random() * 100 + 50,
      });
    }

    const animate = () => {
      ctx.fillStyle = "rgba(0,0,0,0.05)";
      ctx.fillRect(0, 0, width, height);
      
      patterns.forEach((p, i) => {
        const angle = Math.atan2(height/2 - p.y, width/2 - p.x);
        const spiralForce = 0.02 * energy;
        
        p.vx += Math.cos(angle + Math.PI/2) * spiralForce;
        p.vy += Math.sin(angle + Math.PI/2) * spiralForce;
        
        p.vx += (Math.random() - 0.5) * chaos * 0.5;
        p.vy += (Math.random() - 0.5) * chaos * 0.5;
        
        p.vx *= 0.99;
        p.vy *= 0.99;
        
        p.x += p.vx;
        p.y += p.vy;
        p.life -= 0.5;
        
        if (p.x < 0 || p.x > width) p.vx *= -1;
        if (p.y < 0 || p.y > height) p.vy *= -1;
        
        if (p.life <= 0) {
          p.x = Math.random() * width;
          p.y = Math.random() * height;
          p.life = Math.random() * 100 + 50;
        }
        
        const alpha = Math.min(1, p.life / 50);
        ctx.beginPath();
        ctx.arc(p.x, p.y, 2 + energy * 2, 0, Math.PI * 2);
        ctx.fillStyle = p.color.replace(")", `,${alpha})`).replace("rgb", "rgba").replace("#", "");
        ctx.shadowBlur = 10;
        ctx.shadowColor = colors.glow;
        ctx.fill();
        
        if (i > 0) {
          const prev = patterns[i - 1];
          const dist = Math.hypot(p.x - prev.x, p.y - prev.y);
          if (dist < 50) {
            ctx.beginPath();
            ctx.moveTo(p.x, p.y);
            ctx.lineTo(prev.x, prev.y);
            ctx.strokeStyle = colors.glow;
            ctx.lineWidth = 0.5;
            ctx.stroke();
          }
        }
      });
      
      animationRef.current = requestAnimationFrame(animate);
    };
    
    animate();
    
    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [chaos, energy, ontology]);

  return (
    <motion.div 
      className="relative rounded-lg overflow-hidden border border-cyan-800/50"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      data-testid="dream-weave-visualizer"
    >
      <div className="absolute top-2 left-2 z-10 text-xs text-cyan-400 font-mono">
        DREAM WEAVE
      </div>
      <canvas 
        ref={canvasRef} 
        className="w-full h-full bg-black"
        style={{ minHeight: "200px" }}
      />
      <div className="absolute bottom-2 right-2 text-xs text-gray-500 font-mono">
        Chaos: {(chaos * 100).toFixed(0)}% | Energy: {(energy * 100).toFixed(0)}%
      </div>
    </motion.div>
  );
}
