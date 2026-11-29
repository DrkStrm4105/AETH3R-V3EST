import { useState, useEffect, useRef } from 'react';
import { motion } from 'framer-motion';
import { useEntropyTheme } from '@/contexts/EntropyThemeContext';

interface DiracSacrificeIndicatorProps {
  processName?: string;
  baseConsumption?: number;
  className?: string;
}

export function DiracSacrificeIndicator({ 
  processName = 'GENESIS',
  baseConsumption = 0.3,
  className = ''
}: DiracSacrificeIndicatorProps) {
  const { theme } = useEntropyTheme();
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [sacrifice, setSacrifice] = useState(baseConsumption);
  const [phase, setPhase] = useState(0);
  const [borrowedEnergy, setBorrowedEnergy] = useState(0);

  const entropy = theme.entropy / 100;

  useEffect(() => {
    const interval = setInterval(() => {
      setPhase(p => (p + 0.02) % (Math.PI * 2));
      const fluctuation = Math.sin(phase) * 0.1 * entropy;
      const newSacrifice = Math.min(1, Math.max(0, baseConsumption + fluctuation + entropy * 0.3));
      setSacrifice(newSacrifice);
      setBorrowedEnergy(prev => {
        const delta = newSacrifice * 0.01;
        return Math.min(1, prev + delta);
      });
    }, 50);
    return () => clearInterval(interval);
  }, [phase, entropy, baseConsumption]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const width = canvas.width;
    const height = canvas.height;
    const centerX = width / 2;
    const centerY = height / 2;
    const radius = Math.min(width, height) * 0.4;

    ctx.clearRect(0, 0, width, height);

    const gradient = ctx.createRadialGradient(centerX, centerY, 0, centerX, centerY, radius);
    gradient.addColorStop(0, 'rgba(0, 0, 0, 0.9)');
    gradient.addColorStop(0.5, 'rgba(30, 0, 50, 0.7)');
    gradient.addColorStop(1, 'rgba(0, 0, 0, 0.3)');

    ctx.beginPath();
    ctx.arc(centerX, centerY, radius, 0, Math.PI * 2);
    ctx.fillStyle = gradient;
    ctx.fill();

    ctx.beginPath();
    ctx.arc(centerX, centerY, radius, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(138, 43, 226, 0.5)';
    ctx.lineWidth = 2;
    ctx.stroke();

    const antiMatterAngle = sacrifice * Math.PI * 2;
    const antiGradient = ctx.createConicGradient(-Math.PI / 2, centerX, centerY);
    antiGradient.addColorStop(0, 'rgba(75, 0, 130, 0.9)');
    antiGradient.addColorStop(0.3, 'rgba(138, 43, 226, 0.8)');
    antiGradient.addColorStop(0.6, 'rgba(186, 85, 211, 0.7)');
    antiGradient.addColorStop(1, 'rgba(75, 0, 130, 0.9)');

    ctx.beginPath();
    ctx.moveTo(centerX, centerY);
    ctx.arc(centerX, centerY, radius * 0.9, -Math.PI / 2, -Math.PI / 2 + antiMatterAngle);
    ctx.closePath();
    ctx.fillStyle = antiGradient;
    ctx.fill();

    const particleCount = Math.floor(sacrifice * 20);
    for (let i = 0; i < particleCount; i++) {
      const angle = (phase + (i / particleCount) * Math.PI * 2) % (Math.PI * 2);
      const dist = radius * (0.3 + Math.random() * 0.6);
      const x = centerX + Math.cos(angle) * dist;
      const y = centerY + Math.sin(angle) * dist;
      const size = 1 + Math.random() * 2;

      ctx.beginPath();
      ctx.arc(x, y, size, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(186, 85, 211, ${0.3 + Math.random() * 0.5})`;
      ctx.fill();
    }

    ctx.beginPath();
    ctx.arc(centerX, centerY, radius * 0.15, 0, Math.PI * 2);
    const coreGradient = ctx.createRadialGradient(centerX, centerY, 0, centerX, centerY, radius * 0.15);
    coreGradient.addColorStop(0, 'rgba(255, 255, 255, 0.9)');
    coreGradient.addColorStop(0.5, 'rgba(138, 43, 226, 0.6)');
    coreGradient.addColorStop(1, 'rgba(0, 0, 0, 0.8)');
    ctx.fillStyle = coreGradient;
    ctx.fill();

    const spinorCount = 4;
    for (let i = 0; i < spinorCount; i++) {
      const spinorAngle = phase * 2 + (i / spinorCount) * Math.PI * 2;
      const innerR = radius * 0.2;
      const outerR = radius * 0.8;

      ctx.beginPath();
      ctx.moveTo(
        centerX + Math.cos(spinorAngle) * innerR,
        centerY + Math.sin(spinorAngle) * innerR
      );
      
      const controlR = radius * 0.5;
      const controlAngle = spinorAngle + Math.PI / 4;
      ctx.quadraticCurveTo(
        centerX + Math.cos(controlAngle) * controlR,
        centerY + Math.sin(controlAngle) * controlR,
        centerX + Math.cos(spinorAngle + Math.PI / 2) * outerR,
        centerY + Math.sin(spinorAngle + Math.PI / 2) * outerR
      );

      ctx.strokeStyle = `rgba(0, 255, 157, ${0.2 + sacrifice * 0.3})`;
      ctx.lineWidth = 1;
      ctx.stroke();
    }

  }, [sacrifice, phase]);

  const energyLabel = sacrifice < 0.3 ? 'MÍNIMO' : sacrifice < 0.6 ? 'MODERADO' : sacrifice < 0.85 ? 'INTENSO' : 'CRÍTICO';
  const energyColor = sacrifice < 0.3 ? 'text-green-400' : sacrifice < 0.6 ? 'text-cyan-400' : sacrifice < 0.85 ? 'text-purple-400' : 'text-red-400';

  return (
    <motion.div 
      className={`relative rounded-lg overflow-hidden bg-black/80 border border-purple-500/30 ${className}`}
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
    >
      <div className="absolute top-2 left-2 z-10">
        <div className="text-xs text-purple-300 font-mono">E = -mc²</div>
        <div className="text-[10px] text-gray-500">{processName}</div>
      </div>

      <div className="absolute top-2 right-2 z-10 text-right">
        <div className={`text-xs font-mono ${energyColor}`}>{energyLabel}</div>
        <div className="text-[10px] text-purple-400">{(sacrifice * 100).toFixed(1)}%</div>
      </div>

      <div className="flex items-center justify-center p-4">
        <canvas 
          ref={canvasRef}
          width={200}
          height={200}
          className="w-full h-auto max-w-[200px]"
          data-testid="dirac-canvas"
        />
      </div>

      <div className="absolute bottom-2 left-2 right-2 z-10">
        <div className="text-[10px] text-gray-500 mb-1">Energía prestada del vacío:</div>
        <div className="h-1 bg-black/50 rounded overflow-hidden">
          <motion.div 
            className="h-full bg-gradient-to-r from-purple-600 via-violet-500 to-fuchsia-500"
            animate={{ width: `${borrowedEnergy * 100}%` }}
            transition={{ duration: 0.3 }}
          />
        </div>
        <div className="text-[10px] text-purple-300 text-right mt-0.5">
          {(borrowedEnergy * 1000).toFixed(0)} quanta
        </div>
      </div>
    </motion.div>
  );
}
