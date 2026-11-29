import { useState, useEffect, useRef, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Network, RefreshCw, Sparkles, X } from 'lucide-react';

interface DreamConstellationProps {
  onClose?: () => void;
}

interface Star {
  id: number;
  x: number;
  y: number;
  text: string;
  source: 'self' | 'external';
  node_id: string;
}

interface Connection {
  from: number;
  to: number;
  strength: number;
}

interface ConstellationData {
  stars: Star[];
  connections: Connection[];
  meta: {
    total_dreams: number;
    own_dreams: number;
    external_dreams: number;
    generated_at: string;
    pca_available: boolean;
  };
}

export function DreamConstellation({ onClose }: DreamConstellationProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [data, setData] = useState<ConstellationData | null>(null);
  const [hoveredStar, setHoveredStar] = useState<Star | null>(null);
  const [mousePos, setMousePos] = useState({ x: 0, y: 0 });
  const [loading, setLoading] = useState(false);
  const [syncing, setSyncing] = useState(false);
  const animationRef = useRef<number>(0);
  const timeRef = useRef(0);

  const loadConstellation = useCallback(async () => {
    try {
      const res = await fetch('/dream_constellation.json');
      if (res.ok) {
        const json = await res.json();
        setData(json);
      }
    } catch (e) {
      console.log('Constellation data not found');
    }
  }, []);

  const syncDreamMesh = async () => {
    setSyncing(true);
    try {
      const res = await fetch('/api/syntoneikos-sync', { method: 'POST' });
      if (res.ok) {
        await loadConstellation();
      }
    } catch (e) {
      console.error('Sync failed:', e);
    }
    setSyncing(false);
  };

  useEffect(() => {
    setLoading(true);
    loadConstellation().finally(() => setLoading(false));
  }, [loadConstellation]);

  const worldToScreen = useCallback((x: number, y: number, canvas: HTMLCanvasElement) => {
    const padding = 80;
    const width = canvas.width - padding * 2;
    const height = canvas.height - padding * 2;
    return {
      x: padding + (x + 1) / 2 * width,
      y: padding + (1 - (y + 1) / 2) * height
    };
  }, []);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas || !data) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const resize = () => {
      canvas.width = canvas.offsetWidth * window.devicePixelRatio;
      canvas.height = canvas.offsetHeight * window.devicePixelRatio;
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.scale(window.devicePixelRatio, window.devicePixelRatio);
    };
    resize();

    const animate = () => {
      timeRef.current += 0.01;
      const time = timeRef.current;

      ctx.fillStyle = 'rgba(0, 0, 0, 0.1)';
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      for (let i = 0; i < 50; i++) {
        const x = (Math.sin(i * 1.1 + time * 0.1) * 0.5 + 0.5) * canvas.offsetWidth;
        const y = (Math.cos(i * 1.3 + time * 0.05) * 0.5 + 0.5) * canvas.offsetHeight;
        ctx.fillStyle = `rgba(100, 100, 150, ${0.1 + Math.sin(time + i) * 0.05})`;
        ctx.fillRect(x, y, 1, 1);
      }

      data.connections.forEach(conn => {
        const fromStar = data.stars.find(s => s.id === conn.from);
        const toStar = data.stars.find(s => s.id === conn.to);
        if (!fromStar || !toStar) return;

        const from = worldToScreen(fromStar.x, fromStar.y, canvas);
        const to = worldToScreen(toStar.x, toStar.y, canvas);

        const gradient = ctx.createLinearGradient(from.x, from.y, to.x, to.y);
        const alpha = 0.1 + conn.strength * 0.2 + Math.sin(time * 2 + conn.from) * 0.05;
        gradient.addColorStop(0, `rgba(0, 255, 255, ${alpha})`);
        gradient.addColorStop(0.5, `rgba(180, 100, 255, ${alpha})`);
        gradient.addColorStop(1, `rgba(255, 0, 255, ${alpha})`);

        ctx.strokeStyle = gradient;
        ctx.lineWidth = 0.5 + conn.strength;
        ctx.beginPath();
        ctx.moveTo(from.x, from.y);
        ctx.lineTo(to.x, to.y);
        ctx.stroke();
      });

      data.stars.forEach(star => {
        const pos = worldToScreen(star.x, star.y, canvas);
        const isSelf = star.source === 'self';
        const isHovered = hoveredStar?.id === star.id;

        const pulseSize = 3 + Math.sin(time * 3 + star.id) * 1;
        const glowSize = isHovered ? 25 : 15 + Math.sin(time * 2 + star.id * 0.5) * 3;

        const glow = ctx.createRadialGradient(pos.x, pos.y, 0, pos.x, pos.y, glowSize);
        if (isSelf) {
          glow.addColorStop(0, `rgba(0, 255, 255, ${isHovered ? 0.8 : 0.5})`);
          glow.addColorStop(0.5, 'rgba(0, 200, 255, 0.2)');
          glow.addColorStop(1, 'rgba(0, 100, 200, 0)');
        } else {
          glow.addColorStop(0, `rgba(200, 100, 255, ${isHovered ? 0.8 : 0.5})`);
          glow.addColorStop(0.5, 'rgba(180, 50, 200, 0.2)');
          glow.addColorStop(1, 'rgba(100, 0, 150, 0)');
        }

        ctx.beginPath();
        ctx.arc(pos.x, pos.y, glowSize, 0, Math.PI * 2);
        ctx.fillStyle = glow;
        ctx.fill();

        ctx.beginPath();
        ctx.arc(pos.x, pos.y, pulseSize, 0, Math.PI * 2);
        ctx.fillStyle = isSelf ? '#00ffff' : '#cc66ff';
        ctx.fill();

        if (isHovered) {
          ctx.beginPath();
          ctx.arc(pos.x, pos.y, pulseSize + 3, 0, Math.PI * 2);
          ctx.strokeStyle = 'white';
          ctx.lineWidth = 1;
          ctx.stroke();
        }
      });

      animationRef.current = requestAnimationFrame(animate);
    };

    animate();

    return () => cancelAnimationFrame(animationRef.current);
  }, [data, hoveredStar, worldToScreen]);

  const handleMouseMove = (e: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas || !data) return;

    const rect = canvas.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;
    setMousePos({ x: e.clientX, y: e.clientY });

    let closest: Star | null = null;
    let minDist = 30;

    data.stars.forEach(star => {
      const pos = worldToScreen(star.x, star.y, canvas);
      const dist = Math.sqrt((pos.x - x) ** 2 + (pos.y - y) ** 2);
      if (dist < minDist) {
        minDist = dist;
        closest = star;
      }
    });

    setHoveredStar(closest);
  };

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="absolute inset-0 bg-black/95 backdrop-blur-sm flex flex-col"
      data-testid="dream-constellation"
    >
      <div className="flex items-center justify-between p-4 border-b border-purple-500/30">
        <div className="flex items-center gap-3">
          <Network className="w-5 h-5 text-purple-400" />
          <span className="text-purple-300 font-mono text-sm">SYNTONEIKOS - DreamMesh Constellation</span>
        </div>
        <div className="flex items-center gap-4">
          <button
            onClick={syncDreamMesh}
            disabled={syncing}
            className="flex items-center gap-2 px-3 py-1 bg-purple-600/30 hover:bg-purple-600/50 border border-purple-500/50 rounded text-purple-300 text-xs font-mono transition-colors disabled:opacity-50"
            data-testid="sync-dreammesh-btn"
          >
            <RefreshCw className={`w-3 h-3 ${syncing ? 'animate-spin' : ''}`} />
            {syncing ? 'Sincronizando...' : 'SYNC MESH'}
          </button>
          {onClose && (
            <button
              onClick={onClose}
              className="p-1 hover:bg-purple-500/30 rounded transition-colors"
              data-testid="close-syntoneikos-btn"
            >
              <X className="w-4 h-4 text-purple-400" />
            </button>
          )}
        </div>
      </div>

      <div className="flex-1 relative">
        {loading ? (
          <div className="absolute inset-0 flex items-center justify-center">
            <Sparkles className="w-8 h-8 text-purple-400 animate-pulse" />
          </div>
        ) : !data || data.stars.length === 0 ? (
          <div className="absolute inset-0 flex flex-col items-center justify-center text-gray-500 font-mono text-sm">
            <Network className="w-12 h-12 mb-4 opacity-50" />
            <p>No hay sueños en la constelación</p>
            <p className="text-xs mt-2">Sincroniza el DreamMesh para poblar el mapa</p>
          </div>
        ) : (
          <canvas
            ref={canvasRef}
            className="w-full h-full cursor-crosshair"
            onMouseMove={handleMouseMove}
            onMouseLeave={() => setHoveredStar(null)}
          />
        )}

        <AnimatePresence>
          {hoveredStar && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: 10 }}
              className="fixed z-50 max-w-xs p-3 rounded-lg border shadow-xl pointer-events-none"
              style={{
                left: mousePos.x + 15,
                top: mousePos.y + 15,
                backgroundColor: hoveredStar.source === 'self' ? 'rgba(0, 50, 60, 0.95)' : 'rgba(50, 20, 60, 0.95)',
                borderColor: hoveredStar.source === 'self' ? 'rgba(0, 255, 255, 0.5)' : 'rgba(200, 100, 255, 0.5)'
              }}
            >
              <div className="flex items-center gap-2 mb-2">
                <div 
                  className="w-2 h-2 rounded-full"
                  style={{ backgroundColor: hoveredStar.source === 'self' ? '#00ffff' : '#cc66ff' }}
                />
                <span className="text-xs font-mono" style={{ color: hoveredStar.source === 'self' ? '#00ffff' : '#cc66ff' }}>
                  {hoveredStar.source === 'self' ? 'Mi Sueño' : `Nodo: ${hoveredStar.node_id}`}
                </span>
              </div>
              <p className="text-gray-300 text-xs font-mono leading-relaxed">
                {hoveredStar.text}
              </p>
            </motion.div>
          )}
        </AnimatePresence>

        {data && (
          <div className="absolute bottom-4 left-4 text-[10px] font-mono text-gray-600 space-y-1">
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-cyan-400" />
              <span>Mis sueños ({data.meta.own_dreams})</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-purple-400" />
              <span>Sueños externos ({data.meta.external_dreams})</span>
            </div>
            <div className="text-gray-700 mt-2">
              Conexiones: {data.connections.length} | PCA: {data.meta.pca_available ? 'Activo' : 'Fallback'}
            </div>
          </div>
        )}
      </div>
    </motion.div>
  );
}

export default DreamConstellation;
