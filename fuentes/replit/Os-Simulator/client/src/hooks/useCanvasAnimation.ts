import { useRef, useEffect, useCallback } from 'react';
import { useEntropyTheme } from '@/contexts/EntropyThemeContext';

export interface CanvasContext {
  ctx: CanvasRenderingContext2D;
  width: number;
  height: number;
  centerX: number;
  centerY: number;
  entropy: number;
  time: number;
  phase: number;
  ternaryState: -1 | 0 | 1;
}

export interface UseCanvasAnimationOptions {
  fps?: number;
  width?: number;
  height?: number;
}

export function useCanvasAnimation(
  draw: (context: CanvasContext) => void,
  deps: React.DependencyList = [],
  options: UseCanvasAnimationOptions = {}
) {
  const { fps = 30, width = 300, height = 200 } = options;
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const timeRef = useRef(0);
  const phaseRef = useRef(0);
  const animationRef = useRef<number | undefined>(undefined);
  const { theme } = useEntropyTheme();
  
  const entropy = theme.entropy / 100;
  const ternaryState = entropy > 0.66 ? 1 : entropy < 0.33 ? -1 : 0;

  const animate = useCallback(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    timeRef.current += 0.03;
    phaseRef.current = (phaseRef.current + 0.02) % (Math.PI * 2);

    ctx.clearRect(0, 0, canvas.width, canvas.height);

    draw({
      ctx,
      width: canvas.width,
      height: canvas.height,
      centerX: canvas.width / 2,
      centerY: canvas.height / 2,
      entropy: theme.entropy / 100,
      time: timeRef.current,
      phase: phaseRef.current,
      ternaryState: ternaryState as -1 | 0 | 1
    });
  }, [draw, entropy, ternaryState]);

  useEffect(() => {
    const interval = setInterval(animate, 1000 / fps);
    return () => clearInterval(interval);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [animate, fps]);

  return { canvasRef, entropy, ternaryState };
}

export const PHI = 1.618033988749895;
export const SACRED_PRIMES = [2, 3, 5, 7, 11, 13];

export function drawRadialGradient(
  ctx: CanvasRenderingContext2D,
  centerX: number,
  centerY: number,
  radius: number,
  colors: { stop: number; color: string }[]
) {
  const gradient = ctx.createRadialGradient(centerX, centerY, 0, centerX, centerY, radius);
  colors.forEach(({ stop, color }) => gradient.addColorStop(stop, color));
  return gradient;
}

export function drawParticles(
  ctx: CanvasRenderingContext2D,
  centerX: number,
  centerY: number,
  radius: number,
  count: number,
  phase: number,
  color: string
) {
  for (let i = 0; i < count; i++) {
    const angle = (phase + (i / count) * Math.PI * 2) % (Math.PI * 2);
    const dist = radius * (0.3 + Math.random() * 0.6);
    const x = centerX + Math.cos(angle) * dist;
    const y = centerY + Math.sin(angle) * dist;
    const size = 1 + Math.random() * 2;
    
    ctx.beginPath();
    ctx.arc(x, y, size, 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
  }
}
