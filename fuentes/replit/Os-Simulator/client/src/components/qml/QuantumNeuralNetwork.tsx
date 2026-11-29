import { useState, useEffect, useRef } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Slider } from '@/components/ui/slider';
import { Brain, Play, RotateCcw, Layers } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

interface QuantumNeuron {
  id: number;
  layer: number;
  amplitude: number;
  phase: number;
  entangled: number[];
  activated: boolean;
}

interface QuantumNeuralNetworkProps {
  entropy: number;
  resonance: { Bio: number; Social: number; Tech: number; Cosmic: number };
}

export function QuantumNeuralNetwork({ entropy, resonance }: QuantumNeuralNetworkProps) {
  const [neurons, setNeurons] = useState<QuantumNeuron[]>([] as QuantumNeuron[]);
  const [layers] = useState([3, 4, 4, 2]);
  const [learningRate, setLearningRate] = useState(0.1);
  const [isTraining, setIsTraining] = useState(false);
  const [epoch, setEpoch] = useState(0);
  const [loss, setLoss] = useState(1.0);
  const [accuracy, setAccuracy] = useState(0);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const animationRef = useRef<number | undefined>(undefined);

  useEffect(() => {
    const newNeurons: QuantumNeuron[] = [];
    let id = 0;
    
    layers.forEach((count, layerIdx) => {
      for (let i = 0; i < count; i++) {
        newNeurons.push({
          id: id++,
          layer: layerIdx,
          amplitude: Math.random(),
          phase: Math.random() * Math.PI * 2,
          entangled: [],
          activated: false
        });
      }
    });
    
    newNeurons.forEach((n, idx) => {
      if (n.layer < layers.length - 1) {
        const nextLayerStart = layers.slice(0, n.layer + 1).reduce((a, b) => a + b, 0);
        const nextLayerEnd = nextLayerStart + layers[n.layer + 1];
        for (let i = nextLayerStart; i < nextLayerEnd; i++) {
          if (Math.random() > 0.3) {
            n.entangled.push(i);
          }
        }
      }
    });
    
    setNeurons(newNeurons);
  }, []);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    
    let time = 0;
    
    const draw = () => {
      time += 0.02;
      const width = canvas.width;
      const height = canvas.height;
      
      ctx.fillStyle = 'rgba(0, 0, 0, 0.15)';
      ctx.fillRect(0, 0, width, height);
      
      const layerSpacing = width / (layers.length + 1);
      
      neurons.forEach(neuron => {
        const x = layerSpacing * (neuron.layer + 1);
        const neuronsInLayer = layers[neuron.layer];
        const ySpacing = height / (neuronsInLayer + 1);
        const layerOffset = layers.slice(0, neuron.layer).reduce((a, b) => a + b, 0);
        const posInLayer = neuron.id - layerOffset;
        const y = ySpacing * (posInLayer + 1);
        
        neuron.entangled.forEach(targetId => {
          const target = neurons.find(n => n.id === targetId);
          if (target) {
            const tx = layerSpacing * (target.layer + 1);
            const targetLayerOffset = layers.slice(0, target.layer).reduce((a, b) => a + b, 0);
            const targetPosInLayer = target.id - targetLayerOffset;
            const tySpacing = height / (layers[target.layer] + 1);
            const ty = tySpacing * (targetPosInLayer + 1);
            
            const weight = (neuron.amplitude + target.amplitude) / 2;
            const active = neuron.activated && isTraining;
            
            ctx.beginPath();
            ctx.moveTo(x, y);
            ctx.lineTo(tx, ty);
            ctx.strokeStyle = active 
              ? `rgba(168, 85, 247, ${0.5 + Math.sin(time * 5) * 0.3})`
              : `rgba(100, 100, 100, ${weight * 0.5})`;
            ctx.lineWidth = active ? 2 : 1;
            ctx.stroke();
          }
        });
      });
      
      neurons.forEach(neuron => {
        const x = layerSpacing * (neuron.layer + 1);
        const neuronsInLayer = layers[neuron.layer];
        const ySpacing = height / (neuronsInLayer + 1);
        const layerOffset = layers.slice(0, neuron.layer).reduce((a, b) => a + b, 0);
        const posInLayer = neuron.id - layerOffset;
        const y = ySpacing * (posInLayer + 1);
        
        const pulse = Math.sin(time * 3 + neuron.phase) * 0.3 + 0.7;
        const radius = Math.max(1, 6 + Math.abs(neuron.amplitude) * 4 * pulse);
        
        const gradient = ctx.createRadialGradient(x, y, 0, x, y, radius);
        
        if (neuron.layer === 0) {
          gradient.addColorStop(0, 'rgba(34, 211, 238, 0.9)');
          gradient.addColorStop(1, 'rgba(34, 211, 238, 0.2)');
        } else if (neuron.layer === layers.length - 1) {
          gradient.addColorStop(0, 'rgba(34, 197, 94, 0.9)');
          gradient.addColorStop(1, 'rgba(34, 197, 94, 0.2)');
        } else {
          gradient.addColorStop(0, 'rgba(168, 85, 247, 0.9)');
          gradient.addColorStop(1, 'rgba(168, 85, 247, 0.2)');
        }
        
        ctx.beginPath();
        ctx.arc(x, y, radius, 0, Math.PI * 2);
        ctx.fillStyle = gradient;
        ctx.fill();
        
        if (neuron.activated && isTraining) {
          ctx.beginPath();
          ctx.arc(x, y, radius + 4, 0, Math.PI * 2);
          ctx.strokeStyle = 'rgba(255, 255, 255, 0.5)';
          ctx.lineWidth = 1;
          ctx.stroke();
        }
      });
      
      animationRef.current = requestAnimationFrame(draw);
    };
    
    draw();
    
    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [neurons, isTraining, layers]);

  useEffect(() => {
    if (!isTraining) return;
    
    const interval = setInterval(() => {
      setEpoch(e => e + 1);
      setLoss(l => Math.max(0.01, l * (0.95 - learningRate * 0.1)));
      setAccuracy(a => Math.min(99, a + (1 - a * 0.01) * learningRate * 10));
      
      setNeurons(prev => prev.map(n => ({
        ...n,
        amplitude: Math.min(1, n.amplitude + (Math.random() - 0.5) * learningRate),
        phase: n.phase + (Math.random() - 0.5) * 0.1,
        activated: Math.random() > 0.6
      })));
    }, 200);
    
    return () => clearInterval(interval);
  }, [isTraining, learningRate]);

  const handleTrain = () => {
    setIsTraining(!isTraining);
  };

  const handleReset = () => {
    setIsTraining(false);
    setEpoch(0);
    setLoss(1.0);
    setAccuracy(0);
    setNeurons(prev => prev.map(n => ({
      ...n,
      amplitude: Math.random(),
      phase: Math.random() * Math.PI * 2,
      activated: false
    })));
  };

  return (
    <Card className="h-full bg-card/50 backdrop-blur-sm flex flex-col" data-testid="quantum-neural-network">
      <CardHeader className="py-2 px-3 border-b border-border">
        <CardTitle className="text-xs font-mono uppercase tracking-wider flex items-center gap-2">
          <Brain className="w-3 h-3 text-purple-400" />
          QML NEURAL NET
          {isTraining && (
            <motion.span
              animate={{ opacity: [1, 0.5, 1] }}
              transition={{ repeat: Infinity, duration: 0.5 }}
              className="text-green-400 text-[10px] ml-auto"
            >
              ● TRAINING
            </motion.span>
          )}
        </CardTitle>
      </CardHeader>
      <CardContent className="flex-1 p-2 flex flex-col gap-2 overflow-hidden">
        <canvas 
          ref={canvasRef}
          width={200}
          height={80}
          className="w-full h-20 rounded"
          style={{ background: 'rgba(0,0,0,0.3)' }}
        />
        
        <div className="grid grid-cols-3 gap-1 text-[9px] font-mono">
          <div className="bg-background/50 rounded p-1 text-center">
            <div className="text-muted-foreground">EPOCH</div>
            <div className="text-primary font-bold">{epoch}</div>
          </div>
          <div className="bg-background/50 rounded p-1 text-center">
            <div className="text-muted-foreground">LOSS</div>
            <div className="text-red-400 font-bold">{loss.toFixed(3)}</div>
          </div>
          <div className="bg-background/50 rounded p-1 text-center">
            <div className="text-muted-foreground">ACC</div>
            <div className="text-green-400 font-bold">{accuracy.toFixed(1)}%</div>
          </div>
        </div>
        
        <div className="flex items-center gap-2 text-[9px]">
          <span className="text-muted-foreground">LR</span>
          <Slider
            value={[learningRate * 100]}
            onValueChange={([v]) => setLearningRate(v / 100)}
            max={50}
            min={1}
            step={1}
            className="flex-1"
            disabled={isTraining}
          />
          <span className="text-primary w-8">{learningRate.toFixed(2)}</span>
        </div>
        
        <div className="flex gap-1">
          <Button
            size="sm"
            variant={isTraining ? "destructive" : "default"}
            onClick={handleTrain}
            className="flex-1 h-6 text-[10px] gap-1"
          >
            <Play className="w-3 h-3" />
            {isTraining ? 'STOP' : 'TRAIN'}
          </Button>
          <Button
            size="sm"
            variant="outline"
            onClick={handleReset}
            className="h-6 text-[10px] gap-1"
            disabled={isTraining}
          >
            <RotateCcw className="w-3 h-3" />
          </Button>
        </div>
        
        <div className="flex justify-between text-[8px] text-muted-foreground">
          <span className="flex items-center gap-1">
            <div className="w-2 h-2 rounded-full bg-cyan-400" /> Input
          </span>
          <span className="flex items-center gap-1">
            <div className="w-2 h-2 rounded-full bg-purple-400" /> Hidden
          </span>
          <span className="flex items-center gap-1">
            <div className="w-2 h-2 rounded-full bg-green-400" /> Output
          </span>
        </div>
      </CardContent>
    </Card>
  );
}
