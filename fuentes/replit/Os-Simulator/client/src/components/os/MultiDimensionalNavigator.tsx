import { useState, useEffect, useRef, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Compass, RefreshCw, RotateCcw, Layers, Axis3d, X } from 'lucide-react';

interface MultiDimensionalNavigatorProps {
  onClose?: () => void;
}

interface Point {
  id: number;
  metadata: Record<string, unknown>;
  dimensions: number;
  proj_2d: [number, number];
  proj_3d: [number, number, number];
  proj_4d: [number, number, number, number];
  proj_4d_to_3d: [number, number, number];
}

interface NavState {
  points: Point[];
  rotation: number[];
  zoom: number;
  current_dimension: number;
  total_points: number;
  sklearn_available: boolean;
  timestamp: string;
}

export function MultiDimensionalNavigator({ onClose }: MultiDimensionalNavigatorProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [navState, setNavState] = useState<NavState | null>(null);
  const [loading, setLoading] = useState(false);
  const [viewMode, setViewMode] = useState<'2d' | '3d' | '4d'>('3d');
  const [rotation, setRotation] = useState({ xw: 0, yw: 0, zw: 0 });
  const [autoRotate, setAutoRotate] = useState(true);
  const [hoveredPoint, setHoveredPoint] = useState<Point | null>(null);
  const [mousePos, setMousePos] = useState({ x: 0, y: 0 });
  const animationRef = useRef<number>(0);
  const timeRef = useRef(0);
  const isDragging = useRef(false);
  const lastMouse = useRef({ x: 0, y: 0 });

  const loadNavState = useCallback(async () => {
    try {
      const res = await fetch('/hypernav_state.json');
      if (res.ok) {
        const json = await res.json();
        setNavState(json);
      }
    } catch (e) {
      console.log('Navigation state not found');
    }
  }, []);

  const initializeNav = async () => {
    setLoading(true);
    try {
      const res = await fetch('/api/hypernav-init', { method: 'POST' });
      if (res.ok) {
        await loadNavState();
      }
    } catch (e) {
      console.error('Init failed:', e);
    }
    setLoading(false);
  };

  const updateRotation = async (xw: number, yw: number, zw: number) => {
    try {
      await fetch('/api/hypernav-rotate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ xw, yw, zw })
      });
      await loadNavState();
    } catch (e) {
      console.error('Rotation failed:', e);
    }
  };

  useEffect(() => {
    loadNavState();
  }, [loadNavState]);

  const project3Dto2D = useCallback((x: number, y: number, z: number, canvas: HTMLCanvasElement) => {
    const fov = 2;
    const distance = 3;
    const scale = fov / (distance - z * 0.5);
    const padding = 60;
    const width = canvas.offsetWidth - padding * 2;
    const height = canvas.offsetHeight - padding * 2;
    
    return {
      x: canvas.offsetWidth / 2 + x * scale * width * 0.4,
      y: canvas.offsetHeight / 2 - y * scale * height * 0.4,
      scale
    };
  }, []);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas || !navState) return;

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

      ctx.fillStyle = 'rgba(5, 5, 15, 0.15)';
      ctx.fillRect(0, 0, canvas.offsetWidth, canvas.offsetHeight);

      const gridSize = 40;
      ctx.strokeStyle = 'rgba(50, 50, 80, 0.2)';
      ctx.lineWidth = 0.5;
      for (let x = 0; x < canvas.offsetWidth; x += gridSize) {
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.lineTo(x, canvas.offsetHeight);
        ctx.stroke();
      }
      for (let y = 0; y < canvas.offsetHeight; y += gridSize) {
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(canvas.offsetWidth, y);
        ctx.stroke();
      }

      if (autoRotate && !isDragging.current) {
        setRotation(prev => ({
          xw: prev.xw + 0.003,
          yw: prev.yw + 0.002,
          zw: prev.zw + 0.001
        }));
      }

      const points = navState.points.map(p => {
        let coords: { x: number; y: number; z: number };
        
        if (viewMode === '2d') {
          coords = { x: p.proj_2d[0], y: p.proj_2d[1], z: 0 };
        } else if (viewMode === '3d') {
          const [x, y, z] = p.proj_3d;
          const cosX = Math.cos(rotation.xw);
          const sinX = Math.sin(rotation.xw);
          const cosY = Math.cos(rotation.yw);
          const sinY = Math.sin(rotation.yw);
          
          let rx = x * cosY - z * sinY;
          let rz = x * sinY + z * cosY;
          let ry = y * cosX - rz * sinX;
          rz = y * sinX + rz * cosX;
          
          coords = { x: rx, y: ry, z: rz };
        } else {
          const [x, y, z, w] = p.proj_4d;
          
          const cosXW = Math.cos(rotation.xw);
          const sinXW = Math.sin(rotation.xw);
          let rx = x * cosXW - w * sinXW;
          let rw = x * sinXW + w * cosXW;
          
          const cosYW = Math.cos(rotation.yw);
          const sinYW = Math.sin(rotation.yw);
          let ry = y * cosYW - rw * sinYW;
          rw = y * sinYW + rw * cosYW;
          
          const cosZW = Math.cos(rotation.zw);
          const sinZW = Math.sin(rotation.zw);
          let rz = z * cosZW - rw * sinZW;
          rw = z * sinZW + rw * cosZW;
          
          const dist = 2;
          const factor = dist / Math.max(0.5, dist - rw * 0.5);
          
          coords = { x: rx * factor, y: ry * factor, z: rz };
        }
        
        return { ...p, coords };
      });

      points.sort((a, b) => a.coords.z - b.coords.z);

      points.forEach(p => {
        const screen = project3Dto2D(p.coords.x, p.coords.y, p.coords.z, canvas);
        const isHovered = hoveredPoint?.id === p.id;
        
        const type = p.metadata.type as string;
        let baseColor = [0, 200, 255];
        if (type === 'memory') baseColor = [200, 100, 255];
        else if (type === 'sample') baseColor = [100, 255, 150];
        else if (type === 'system_state') baseColor = [255, 200, 50];
        
        const depth = (p.coords.z + 1) / 2;
        const alpha = 0.4 + depth * 0.4;
        const size = (3 + depth * 4) * screen.scale;
        const glowSize = size * 3;
        
        const glow = ctx.createRadialGradient(screen.x, screen.y, 0, screen.x, screen.y, glowSize);
        glow.addColorStop(0, `rgba(${baseColor.join(',')}, ${isHovered ? 0.8 : alpha * 0.6})`);
        glow.addColorStop(0.5, `rgba(${baseColor.join(',')}, ${alpha * 0.2})`);
        glow.addColorStop(1, 'rgba(0,0,0,0)');
        
        ctx.beginPath();
        ctx.arc(screen.x, screen.y, glowSize, 0, Math.PI * 2);
        ctx.fillStyle = glow;
        ctx.fill();
        
        ctx.beginPath();
        ctx.arc(screen.x, screen.y, size, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(${baseColor.join(',')}, ${isHovered ? 1 : alpha})`;
        ctx.fill();
        
        if (isHovered) {
          ctx.beginPath();
          ctx.arc(screen.x, screen.y, size + 3, 0, Math.PI * 2);
          ctx.strokeStyle = 'white';
          ctx.lineWidth = 1.5;
          ctx.stroke();
        }
      });

      if (viewMode !== '2d') {
        const axisLength = 50;
        const origin = { x: canvas.offsetWidth - 70, y: canvas.offsetHeight - 70 };
        
        const axes = [
          { label: 'X', color: '#ff5555', vec: [1, 0, 0] },
          { label: 'Y', color: '#55ff55', vec: [0, 1, 0] },
          { label: 'Z', color: '#5555ff', vec: [0, 0, 1] }
        ];
        
        axes.forEach(axis => {
          let [ax, ay, az] = axis.vec;
          
          const cosY = Math.cos(rotation.yw);
          const sinY = Math.sin(rotation.yw);
          const cosX = Math.cos(rotation.xw);
          const sinX = Math.sin(rotation.xw);
          
          let rx = ax * cosY - az * sinY;
          let rz = ax * sinY + az * cosY;
          let ry = ay * cosX - rz * sinX;
          
          ctx.beginPath();
          ctx.moveTo(origin.x, origin.y);
          ctx.lineTo(origin.x + rx * axisLength, origin.y - ry * axisLength);
          ctx.strokeStyle = axis.color;
          ctx.lineWidth = 2;
          ctx.stroke();
          
          ctx.fillStyle = axis.color;
          ctx.font = '10px monospace';
          ctx.fillText(axis.label, origin.x + rx * axisLength + 5, origin.y - ry * axisLength);
        });
        
        if (viewMode === '4d') {
          ctx.fillStyle = '#ffaa00';
          ctx.font = '10px monospace';
          ctx.fillText('W→Color', origin.x - 20, origin.y + 20);
        }
      }

      animationRef.current = requestAnimationFrame(animate);
    };

    animate();

    return () => cancelAnimationFrame(animationRef.current);
  }, [navState, viewMode, rotation, autoRotate, hoveredPoint, project3Dto2D]);

  const handleMouseMove = (e: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas || !navState) return;

    const rect = canvas.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;
    setMousePos({ x: e.clientX, y: e.clientY });

    if (isDragging.current) {
      const dx = e.clientX - lastMouse.current.x;
      const dy = e.clientY - lastMouse.current.y;
      setRotation(prev => ({
        xw: prev.xw + dy * 0.01,
        yw: prev.yw + dx * 0.01,
        zw: prev.zw
      }));
      lastMouse.current = { x: e.clientX, y: e.clientY };
      return;
    }

    let closest: Point | null = null;
    let minDist = 25;

    navState.points.forEach(p => {
      let coords;
      if (viewMode === '2d') {
        coords = { x: p.proj_2d[0], y: p.proj_2d[1], z: 0 };
      } else if (viewMode === '3d') {
        coords = { x: p.proj_3d[0], y: p.proj_3d[1], z: p.proj_3d[2] };
      } else {
        coords = { x: p.proj_4d_to_3d[0], y: p.proj_4d_to_3d[1], z: p.proj_4d_to_3d[2] };
      }
      
      const screen = project3Dto2D(coords.x, coords.y, coords.z, canvas);
      const dist = Math.sqrt((screen.x - x) ** 2 + (screen.y - y) ** 2);
      
      if (dist < minDist) {
        minDist = dist;
        closest = p;
      }
    });

    setHoveredPoint(closest);
  };

  const handleMouseDown = (e: React.MouseEvent) => {
    isDragging.current = true;
    lastMouse.current = { x: e.clientX, y: e.clientY };
    setAutoRotate(false);
  };

  const handleMouseUp = () => {
    isDragging.current = false;
  };

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="absolute inset-0 bg-gradient-to-br from-[#050510] to-[#0a0a20] flex flex-col"
      data-testid="multi-dimensional-navigator"
    >
      <div className="flex items-center justify-between p-3 border-b border-cyan-500/30">
        <div className="flex items-center gap-3">
          <Compass className="w-5 h-5 text-cyan-400" />
          <span className="text-cyan-300 font-mono text-sm">HYPERNAV - Navegador Multidimensional</span>
        </div>
        <div className="flex items-center gap-2">
          <div className="flex bg-black/50 rounded-lg p-0.5">
            {(['2d', '3d', '4d'] as const).map(mode => (
              <button
                key={mode}
                onClick={() => setViewMode(mode)}
                className={`px-3 py-1 text-xs font-mono rounded transition-colors ${
                  viewMode === mode 
                    ? 'bg-cyan-600 text-white' 
                    : 'text-gray-400 hover:text-cyan-300'
                }`}
                data-testid={`view-mode-${mode}`}
              >
                {mode.toUpperCase()}
              </button>
            ))}
          </div>
          
          <button
            onClick={() => setAutoRotate(!autoRotate)}
            className={`p-1.5 rounded transition-colors ${
              autoRotate ? 'bg-cyan-600/50 text-cyan-300' : 'text-gray-500 hover:text-gray-300'
            }`}
            title="Auto-rotación"
            data-testid="toggle-auto-rotate"
          >
            <RotateCcw className="w-4 h-4" />
          </button>
          
          <button
            onClick={initializeNav}
            disabled={loading}
            className="flex items-center gap-1.5 px-3 py-1 bg-cyan-600/30 hover:bg-cyan-600/50 border border-cyan-500/50 rounded text-cyan-300 text-xs font-mono transition-colors disabled:opacity-50"
            data-testid="init-hypernav-btn"
          >
            <RefreshCw className={`w-3 h-3 ${loading ? 'animate-spin' : ''}`} />
            {loading ? 'Cargando...' : 'INIT'}
          </button>
          {onClose && (
            <button
              onClick={onClose}
              className="p-1 hover:bg-cyan-500/30 rounded transition-colors"
              data-testid="close-hypernav-btn"
            >
              <X className="w-4 h-4 text-cyan-400" />
            </button>
          )}
        </div>
      </div>

      <div className="flex-1 relative">
        {!navState || navState.points.length === 0 ? (
          <div className="absolute inset-0 flex flex-col items-center justify-center text-gray-500 font-mono text-sm">
            <Axis3d className="w-12 h-12 mb-4 opacity-50" />
            <p>Sin datos en el espacio</p>
            <p className="text-xs mt-2">Inicializa HYPERNAV para cargar puntos</p>
          </div>
        ) : (
          <canvas
            ref={canvasRef}
            className="w-full h-full cursor-move"
            data-testid="hypernav-canvas"
            onMouseMove={handleMouseMove}
            onMouseDown={handleMouseDown}
            onMouseUp={handleMouseUp}
            onMouseLeave={() => {
              setHoveredPoint(null);
              isDragging.current = false;
            }}
          />
        )}

        <AnimatePresence>
          {hoveredPoint && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: 10 }}
              className="fixed z-50 max-w-xs p-3 bg-black/90 border border-cyan-500/50 rounded-lg shadow-xl pointer-events-none"
              style={{ left: mousePos.x + 15, top: mousePos.y + 15 }}
            >
              <div className="flex items-center gap-2 mb-2">
                <Layers className="w-3 h-3 text-cyan-400" />
                <span className="text-cyan-300 font-mono text-xs">
                  Punto #{hoveredPoint.id} ({hoveredPoint.dimensions}D)
                </span>
              </div>
              <div className="text-[10px] font-mono text-gray-400 space-y-1">
                <div>Tipo: {String(hoveredPoint.metadata.type || 'unknown')}</div>
                {hoveredPoint.metadata.resonance !== undefined && (
                  <div>Resonancia: {Number(hoveredPoint.metadata.resonance).toFixed(3)}</div>
                )}
                {hoveredPoint.metadata.token ? (
                  <div className="text-purple-300 truncate max-w-[200px]">
                    {String(hoveredPoint.metadata.token)}
                  </div>
                ) : null}
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {navState && (
          <div className="absolute bottom-4 left-4 text-[10px] font-mono text-gray-600 space-y-1">
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-cyan-400" />
              <span>Sistema</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-purple-400" />
              <span>Memoria</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-green-400" />
              <span>Muestra</span>
            </div>
            <div className="text-gray-700 mt-2">
              Puntos: {navState.total_points} | Vista: {viewMode.toUpperCase()} | sklearn: {navState.sklearn_available ? 'OK' : 'No'}
            </div>
          </div>
        )}
        
        {viewMode !== '2d' && (
          <div className="absolute bottom-4 right-4 text-[10px] font-mono text-gray-600">
            <div>Arrastrar: Rotar</div>
            <div>XW: {rotation.xw.toFixed(2)} | YW: {rotation.yw.toFixed(2)}</div>
          </div>
        )}
      </div>
    </motion.div>
  );
}

export default MultiDimensionalNavigator;
