import { useEffect, useRef, useState } from "react";
import { motion } from "framer-motion";
import { useQuery } from "@tanstack/react-query";
import { Link2, Unlink, Zap } from "lucide-react";

interface EntangledPair {
  id: string;
  nodeA: { x: number; y: number; state: number };
  nodeB: { x: number; y: number; state: number };
  strength: number;
  type: "quantum" | "economic" | "neural" | "temporal";
}

export function QuantumEntanglementViz() {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const animationRef = useRef<number>(0);
  const [pairs, setPairs] = useState<EntangledPair[]>([]);
  const [totalEntanglement, setTotalEntanglement] = useState(0);

  const { data: systemStatus } = useQuery({
    queryKey: ["entanglement-status"],
    queryFn: async () => {
      const [kernel, wallet, kronos] = await Promise.all([
        fetch("/api/kernel/status").then(r => r.json()).catch(() => ({})),
        fetch("/api/wallet/status").then(r => r.json()).catch(() => ({})),
        fetch("/api/kronos/tick").then(r => r.json()).catch(() => ({})),
      ]);
      return { kernel, wallet, kronos };
    },
    refetchInterval: 2000,
  });

  useEffect(() => {
    const types: Array<"quantum" | "economic" | "neural" | "temporal"> = ["quantum", "economic", "neural", "temporal"];
    const newPairs: EntangledPair[] = [];
    
    for (let i = 0; i < 8; i++) {
      newPairs.push({
        id: `pair-${i}`,
        nodeA: { 
          x: 50 + Math.random() * 100, 
          y: 30 + Math.random() * 140,
          state: Math.random(),
        },
        nodeB: { 
          x: 150 + Math.random() * 100, 
          y: 30 + Math.random() * 140,
          state: Math.random(),
        },
        strength: 0.3 + Math.random() * 0.7,
        type: types[i % types.length],
      });
    }
    
    setPairs(newPairs);
  }, []);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas || pairs.length === 0) return;
    
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    
    const width = canvas.width = 300;
    const height = canvas.height = 200;
    
    let phase = 0;
    
    const typeColors = {
      quantum: { r: 0, g: 255, b: 255 },
      economic: { r: 255, g: 215, b: 0 },
      neural: { r: 0, g: 255, b: 136 },
      temporal: { r: 180, g: 0, b: 255 },
    };

    const animate = () => {
      ctx.fillStyle = "rgba(0, 0, 0, 0.1)";
      ctx.fillRect(0, 0, width, height);
      
      phase += 0.03;
      let totalStrength = 0;
      
      pairs.forEach((pair, index) => {
        const oscillation = Math.sin(phase + index) * 0.3;
        pair.nodeA.state = 0.5 + oscillation;
        pair.nodeB.state = 0.5 - oscillation;
        
        const color = typeColors[pair.type];
        const alpha = pair.strength * 0.8;
        
        ctx.beginPath();
        const midX = (pair.nodeA.x + pair.nodeB.x) / 2;
        const midY = (pair.nodeA.y + pair.nodeB.y) / 2 + Math.sin(phase * 2 + index) * 10;
        ctx.moveTo(pair.nodeA.x, pair.nodeA.y);
        ctx.quadraticCurveTo(midX, midY, pair.nodeB.x, pair.nodeB.y);
        ctx.strokeStyle = `rgba(${color.r}, ${color.g}, ${color.b}, ${alpha})`;
        ctx.lineWidth = 1 + pair.strength * 2;
        ctx.stroke();
        
        const particlePos = (Math.sin(phase * 3 + index) + 1) / 2;
        const particleX = pair.nodeA.x + (pair.nodeB.x - pair.nodeA.x) * particlePos;
        const particleY = pair.nodeA.y + (pair.nodeB.y - pair.nodeA.y) * particlePos + 
                         Math.sin(phase * 2 + index) * 10 * Math.sin(particlePos * Math.PI);
        
        ctx.beginPath();
        ctx.arc(particleX, particleY, 3, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(255, 255, 255, ${pair.strength})`;
        ctx.fill();
        
        [pair.nodeA, pair.nodeB].forEach(node => {
          ctx.beginPath();
          ctx.arc(node.x, node.y, 8, 0, Math.PI * 2);
          ctx.fillStyle = `rgba(${color.r}, ${color.g}, ${color.b}, 0.2)`;
          ctx.fill();
          
          ctx.beginPath();
          ctx.arc(node.x, node.y, 5, 0, Math.PI * 2);
          ctx.fillStyle = `rgba(${color.r}, ${color.g}, ${color.b}, ${0.5 + node.state * 0.5})`;
          ctx.fill();
          
          ctx.strokeStyle = `rgba(255, 255, 255, ${node.state * 0.5})`;
          ctx.lineWidth = 1;
          ctx.stroke();
        });
        
        totalStrength += pair.strength;
      });
      
      setTotalEntanglement(totalStrength / pairs.length);
      
      animationRef.current = requestAnimationFrame(animate);
    };
    
    animate();
    
    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [pairs]);

  const typeLabels = [
    { type: "quantum", label: "Quantum", color: "text-cyan-400" },
    { type: "economic", label: "Economic", color: "text-yellow-400" },
    { type: "neural", label: "Neural", color: "text-green-400" },
    { type: "temporal", label: "Temporal", color: "text-purple-400" },
  ];

  return (
    <motion.div 
      className="bg-gray-900/80 rounded-lg border border-cyan-800/50 p-4"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      data-testid="quantum-entanglement-viz"
    >
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <Link2 className="w-4 h-4 text-cyan-400" />
          <span className="text-sm text-cyan-400 font-mono">QUANTUM ENTANGLEMENT</span>
        </div>
        <div className="flex items-center gap-1">
          <Zap className="w-3 h-3 text-yellow-400" />
          <span className="text-xs text-yellow-400">
            {(totalEntanglement * 100).toFixed(0)}%
          </span>
        </div>
      </div>

      <canvas 
        ref={canvasRef} 
        className="w-full rounded bg-black/50"
        style={{ minHeight: "200px" }}
      />

      <div className="mt-3 grid grid-cols-4 gap-1">
        {typeLabels.map(({ type, label, color }) => (
          <div key={type} className="text-center">
            <span className={`text-xs ${color}`}>●</span>
            <span className="text-xs text-gray-500 ml-1">{label}</span>
          </div>
        ))}
      </div>

      <div className="mt-2 text-xs text-gray-500 text-center">
        {pairs.length} entangled pairs | Real-time dependencies
      </div>
    </motion.div>
  );
}
