import { useEffect, useRef, useState } from "react";
import { motion } from "framer-motion";
import { useQuery } from "@tanstack/react-query";
import { Brain, Zap, TrendingUp } from "lucide-react";

interface NeuralNode {
  x: number;
  y: number;
  activation: number;
  layer: number;
  connections: number[];
}

export function NeuralNetFabric() {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const animationRef = useRef<number>(0);
  const [nodes, setNodes] = useState<NeuralNode[]>([]);
  const [learningRate, setLearningRate] = useState(0.5);
  const [adaptationPhase, setAdaptationPhase] = useState("IDLE");

  const { data: qmlStatus } = useQuery({
    queryKey: ["neural-fabric-status"],
    queryFn: () => fetch("/api/qml/status").then(r => r.json()).catch(() => ({})),
    refetchInterval: 2000,
  });

  useEffect(() => {
    const layers = [4, 6, 8, 6, 4];
    const newNodes: NeuralNode[] = [];
    let nodeIndex = 0;
    
    layers.forEach((nodeCount, layerIndex) => {
      for (let i = 0; i < nodeCount; i++) {
        const x = 50 + (layerIndex / (layers.length - 1)) * 200;
        const y = 30 + (i / (nodeCount - 1)) * 140;
        const connections: number[] = [];
        
        if (layerIndex > 0) {
          const prevLayerStart = newNodes.filter(n => n.layer === layerIndex - 1);
          prevLayerStart.forEach((_, idx) => {
            if (Math.random() > 0.3) {
              connections.push(nodeIndex - layers[layerIndex - 1] + idx - i);
            }
          });
        }
        
        newNodes.push({
          x,
          y: isNaN(y) ? 30 + i * 20 : y,
          activation: Math.random(),
          layer: layerIndex,
          connections: layerIndex > 0 ? 
            Array.from({ length: Math.min(3, layers[layerIndex - 1]) }, (_, k) => 
              nodeIndex - layers[layerIndex - 1] + k
            ).filter(idx => idx >= 0) : [],
        });
        nodeIndex++;
      }
    });
    
    setNodes(newNodes);
  }, []);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas || nodes.length === 0) return;
    
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    
    const width = canvas.width = 300;
    const height = canvas.height = 200;
    
    let phase = 0;
    
    const animate = () => {
      ctx.fillStyle = "rgba(0, 0, 0, 0.1)";
      ctx.fillRect(0, 0, width, height);
      
      phase += 0.02;
      
      nodes.forEach((node, idx) => {
        node.activation = 0.3 + Math.sin(phase + idx * 0.5) * 0.4 + Math.random() * 0.1 * learningRate;
      });
      
      nodes.forEach((node) => {
        node.connections.forEach(connIdx => {
          if (connIdx >= 0 && connIdx < nodes.length) {
            const target = nodes[connIdx];
            const strength = (node.activation + target.activation) / 2;
            
            ctx.beginPath();
            ctx.moveTo(node.x, node.y);
            ctx.lineTo(target.x, target.y);
            ctx.strokeStyle = `rgba(0, 255, 136, ${strength * 0.5})`;
            ctx.lineWidth = strength * 2;
            ctx.stroke();
          }
        });
      });
      
      nodes.forEach((node) => {
        const radius = 4 + node.activation * 4;
        const glow = node.activation * 20;
        
        ctx.beginPath();
        ctx.arc(node.x, node.y, radius + glow, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(0, 255, 200, ${node.activation * 0.2})`;
        ctx.fill();
        
        ctx.beginPath();
        ctx.arc(node.x, node.y, radius, 0, Math.PI * 2);
        const hue = 120 + node.layer * 30;
        ctx.fillStyle = `hsla(${hue}, 100%, ${50 + node.activation * 30}%, ${0.8 + node.activation * 0.2})`;
        ctx.fill();
        
        ctx.strokeStyle = `rgba(255, 255, 255, ${node.activation * 0.5})`;
        ctx.lineWidth = 1;
        ctx.stroke();
      });
      
      if (Math.random() > 0.95) {
        const randomNode = nodes[Math.floor(Math.random() * nodes.length)];
        ctx.beginPath();
        ctx.arc(randomNode.x, randomNode.y, 15, 0, Math.PI * 2);
        ctx.fillStyle = "rgba(255, 255, 0, 0.3)";
        ctx.fill();
      }
      
      animationRef.current = requestAnimationFrame(animate);
    };
    
    animate();
    
    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [nodes, learningRate]);

  useEffect(() => {
    const phases = ["IDLE", "LEARNING", "ADAPTING", "CONSOLIDATING", "OPTIMIZING"];
    const interval = setInterval(() => {
      setAdaptationPhase(phases[Math.floor(Math.random() * phases.length)]);
      setLearningRate(0.3 + Math.random() * 0.7);
    }, 5000);
    return () => clearInterval(interval);
  }, []);

  const phaseColors: Record<string, string> = {
    "IDLE": "text-gray-400",
    "LEARNING": "text-cyan-400",
    "ADAPTING": "text-yellow-400",
    "CONSOLIDATING": "text-green-400",
    "OPTIMIZING": "text-purple-400",
  };

  return (
    <motion.div 
      className="bg-gray-900/80 rounded-lg border border-green-800/50 p-4"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      data-testid="neural-net-fabric"
    >
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <Brain className="w-4 h-4 text-green-400" />
          <span className="text-sm text-green-400 font-mono">NEURAL NET FABRIC</span>
        </div>
        <div className="flex items-center gap-2">
          <Zap className="w-3 h-3 text-yellow-400" />
          <span className={`text-xs ${phaseColors[adaptationPhase]}`}>
            {adaptationPhase}
          </span>
        </div>
      </div>

      <canvas 
        ref={canvasRef} 
        className="w-full rounded bg-black/50"
        style={{ minHeight: "200px" }}
      />

      <div className="mt-3 grid grid-cols-3 gap-2 text-xs">
        <div className="bg-black/30 p-2 rounded text-center">
          <TrendingUp className="w-3 h-3 mx-auto text-cyan-400 mb-1" />
          <span className="text-gray-400">Learning</span>
          <div className="text-cyan-400">{(learningRate * 100).toFixed(0)}%</div>
        </div>
        <div className="bg-black/30 p-2 rounded text-center">
          <Brain className="w-3 h-3 mx-auto text-green-400 mb-1" />
          <span className="text-gray-400">Nodes</span>
          <div className="text-green-400">{nodes.length}</div>
        </div>
        <div className="bg-black/30 p-2 rounded text-center">
          <Zap className="w-3 h-3 mx-auto text-yellow-400 mb-1" />
          <span className="text-gray-400">Synapses</span>
          <div className="text-yellow-400">
            {nodes.reduce((acc, n) => acc + n.connections.length, 0)}
          </div>
        </div>
      </div>
    </motion.div>
  );
}
