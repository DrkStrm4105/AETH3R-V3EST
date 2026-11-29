import { useState, useEffect, useRef, useCallback, useMemo, Component, ReactNode } from 'react';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { OrbitControls, Text, Line, Sphere, Box, Grid } from '@react-three/drei';
import { motion, AnimatePresence } from 'framer-motion';
import * as THREE from 'three';

function isWebGLAvailable(): boolean {
  try {
    if (typeof window === 'undefined') return false;
    if (!window.WebGLRenderingContext) return false;
    const canvas = document.createElement('canvas');
    // failIfMajorPerformanceCaveat:true returns null when there is no hardware GPU
    // This is the key check that catches headless/sandbox environments
    const gl = (
      canvas.getContext('webgl', { failIfMajorPerformanceCaveat: true }) ||
      canvas.getContext('webgl2', { failIfMajorPerformanceCaveat: true })
    ) as WebGLRenderingContext | null;
    if (!gl) return false;
    // Also reject known software / headless renderers by name
    const dbg = gl.getExtension('WEBGL_debug_renderer_info');
    if (dbg) {
      const renderer: string = gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) ?? '';
      const lower = renderer.toLowerCase();
      if (
        lower.includes('swiftshader') ||
        lower.includes('llvmpipe') ||
        lower.includes('softpipe') ||
        lower.includes('swr') ||
        lower.includes('microsoft basic render')
      ) return false;
    }
    return true;
  } catch (e) {
    return false;
  }
}

interface WebGLErrorBoundaryState { failed: boolean }
class WebGLErrorBoundary extends Component<{ children: ReactNode; fallback: ReactNode }, WebGLErrorBoundaryState> {
  constructor(props: any) { super(props); this.state = { failed: false }; }
  static getDerivedStateFromError() { return { failed: true }; }
  componentDidCatch() {}
  render() { return this.state.failed ? this.props.fallback : this.props.children; }
}

interface MemoryCell {
  id: number;
  text: string;
  state: number;
  state_name: string;
  keywords: string[];
  weight: number;
  connections: number[];
  created_at: number;
}

interface MemoryGridData {
  cells: MemoryCell[];
  connections: { from: number; to: number }[];
  dimension: number;
  hitos: { id: number; dimension: number; timestamp: number; trigger_text: string }[];
  saturation: number;
  total: number;
  biomonitor?: any;
}

interface Memory3DProps {
  isThinking?: boolean;
  activeMemoryIds?: number[];
  onEquilibriumReached?: () => void;
}

type ViewLayer = 'all' | 'grid' | 'sphere' | 'cube';

function MemoryGridLayer({ cells, activeIds, isThinking }: { cells: MemoryCell[]; activeIds: number[]; isThinking: boolean }) {
  const gridSize = Math.max(4, Math.ceil(Math.sqrt(cells.length + 4)));
  const cellSize = 0.3;
  const spacing = 0.4;
  
  const getCellColor = (state: number, isActive: boolean) => {
    if (isActive && isThinking) return '#a855f7';
    switch (state) {
      case -1: return '#ffffff';
      case 1: return '#ef4444';
      default: return '#3f3f46';
    }
  };

  const getCellEmissive = (state: number, weight: number, isActive: boolean) => {
    if (isActive && isThinking) return '#a855f7';
    const intensity = weight * 0.5;
    switch (state) {
      case -1: return new THREE.Color(1, 1, 1).multiplyScalar(intensity);
      case 1: return new THREE.Color(0.9, 0.2, 0.2).multiplyScalar(intensity);
      default: return new THREE.Color(0.1, 0.1, 0.1);
    }
  };

  return (
    <group position={[0, -2, 0]} rotation={[-Math.PI / 2, 0, 0]}>
      <Grid
        args={[gridSize * spacing, gridSize * spacing]}
        cellSize={spacing}
        cellThickness={0.5}
        cellColor="#22d3ee"
        sectionSize={gridSize * spacing}
        sectionThickness={1}
        sectionColor="#06b6d4"
        fadeDistance={30}
        fadeStrength={1}
        followCamera={false}
      />
      
      {cells.map((cell, idx) => {
        const col = idx % gridSize;
        const row = Math.floor(idx / gridSize);
        const x = (col - gridSize / 2 + 0.5) * spacing;
        const z = (row - gridSize / 2 + 0.5) * spacing;
        const isActive = activeIds.includes(cell.id);
        const scale = 0.8 + cell.weight * 0.4;
        
        return (
          <mesh
            key={cell.id}
            position={[x, 0.15, z]}
            scale={[scale * cellSize, 0.1 + cell.weight * 0.2, scale * cellSize]}
          >
            <boxGeometry />
            <meshStandardMaterial
              color={getCellColor(cell.state, isActive)}
              emissive={getCellEmissive(cell.state, cell.weight, isActive)}
              emissiveIntensity={isActive && isThinking ? 2 : 0.5}
              metalness={0.3}
              roughness={0.7}
            />
          </mesh>
        );
      })}
    </group>
  );
}

function GenesisSphere({ isThinking, cells, activeIds }: { isThinking: boolean; cells: MemoryCell[]; activeIds: number[] }) {
  const sphereRef = useRef<THREE.Mesh>(null);
  const raysRef = useRef<THREE.Group>(null);
  const [rayTargets, setRayTargets] = useState<THREE.Vector3[]>([]);
  
  useFrame((state) => {
    if (sphereRef.current) {
      sphereRef.current.rotation.y += isThinking ? 0.05 : 0.005;
      sphereRef.current.rotation.x = Math.sin(state.clock.elapsedTime * 0.5) * 0.1;
      
      const scale = isThinking 
        ? 1 + Math.sin(state.clock.elapsedTime * 8) * 0.1 
        : 1 + Math.sin(state.clock.elapsedTime * 2) * 0.02;
      sphereRef.current.scale.setScalar(scale);
    }
  });

  useEffect(() => {
    if (isThinking && cells.length > 0) {
      const gridSize = Math.max(4, Math.ceil(Math.sqrt(cells.length + 4)));
      const spacing = 0.4;
      
      const targets = activeIds.length > 0
        ? activeIds.map(id => {
            const idx = cells.findIndex(c => c.id === id);
            if (idx === -1) return null;
            const col = idx % gridSize;
            const row = Math.floor(idx / gridSize);
            const x = (col - gridSize / 2 + 0.5) * spacing;
            const z = (row - gridSize / 2 + 0.5) * spacing;
            return new THREE.Vector3(x, -2, z);
          }).filter(Boolean) as THREE.Vector3[]
        : cells.slice(0, 5).map((_, idx) => {
            const col = idx % gridSize;
            const row = Math.floor(idx / gridSize);
            const x = (col - gridSize / 2 + 0.5) * spacing;
            const z = (row - gridSize / 2 + 0.5) * spacing;
            return new THREE.Vector3(x, -2, z);
          });
      
      setRayTargets(targets);
    } else {
      setRayTargets([]);
    }
  }, [isThinking, cells, activeIds]);

  return (
    <group>
      <mesh ref={sphereRef} position={[0, 0, 0]}>
        <icosahedronGeometry args={[0.8, 2]} />
        <meshStandardMaterial
          color="#8b5cf6"
          emissive="#8b5cf6"
          emissiveIntensity={isThinking ? 1.5 : 0.5}
          wireframe
          transparent
          opacity={0.8}
        />
      </mesh>
      
      <mesh position={[0, 0, 0]}>
        <sphereGeometry args={[0.5, 32, 32]} />
        <meshStandardMaterial
          color="#3b82f6"
          emissive="#8b5cf6"
          emissiveIntensity={isThinking ? 2 : 0.3}
          metalness={0.9}
          roughness={0.1}
          transparent
          opacity={0.6}
        />
      </mesh>
      
      <pointLight
        position={[0, 0, 0]}
        color="#8b5cf6"
        intensity={isThinking ? 5 : 1}
        distance={10}
      />
      
      <group ref={raysRef}>
        {rayTargets.map((target, idx) => (
          <ThinkingRay
            key={idx}
            start={new THREE.Vector3(0, 0, 0)}
            end={target}
            delay={idx * 0.1}
            isActive={isThinking}
          />
        ))}
      </group>
    </group>
  );
}

function ThinkingRay({ start, end, delay, isActive }: { start: THREE.Vector3; end: THREE.Vector3; delay: number; isActive: boolean }) {
  const lineRef = useRef<any>(null);
  const [progress, setProgress] = useState(0);
  
  useFrame((state) => {
    if (isActive) {
      const t = (Math.sin(state.clock.elapsedTime * 4 + delay * 10) + 1) / 2;
      setProgress(t);
    }
  });

  if (!isActive) return null;

  const midPoint = start.clone().lerp(end, progress);
  
  return (
    <group>
      <Line
        points={[start, midPoint]}
        color="#22d3ee"
        lineWidth={2}
        transparent
        opacity={0.8}
      />
      <mesh position={midPoint}>
        <sphereGeometry args={[0.05, 8, 8]} />
        <meshBasicMaterial color="#22d3ee" />
      </mesh>
    </group>
  );
}

function ContainerCube({ saturation }: { saturation: number }) {
  const cubeRef = useRef<THREE.Mesh>(null);
  
  useFrame((state) => {
    if (cubeRef.current) {
      cubeRef.current.rotation.y = state.clock.elapsedTime * 0.1;
    }
  });

  const edgeColor = saturation > 0.7 ? '#ef4444' : saturation > 0.4 ? '#f59e0b' : '#22d3ee';
  
  return (
    <group>
      <mesh ref={cubeRef}>
        <boxGeometry args={[5, 5, 5]} />
        <meshStandardMaterial
          color={edgeColor}
          wireframe
          transparent
          opacity={0.3}
        />
      </mesh>
      
      <Box args={[5, 5, 5]} position={[0, 0, 0]}>
        <meshStandardMaterial
          color="#000000"
          transparent
          opacity={0.05}
          side={THREE.BackSide}
        />
      </Box>
    </group>
  );
}

function Scene({ gridData, isThinking, activeIds, layer }: { 
  gridData: MemoryGridData | null; 
  isThinking: boolean; 
  activeIds: number[];
  layer: ViewLayer;
}) {
  const { camera } = useThree();
  
  useEffect(() => {
    camera.position.set(4, 3, 4);
    camera.lookAt(0, 0, 0);
  }, [camera]);

  if (!gridData) return null;

  return (
    <>
      <ambientLight intensity={0.3} />
      <pointLight position={[10, 10, 10]} intensity={0.5} />
      <pointLight position={[-10, -10, -10]} intensity={0.3} color="#22d3ee" />
      
      {(layer === 'all' || layer === 'cube') && (
        <ContainerCube saturation={gridData.saturation} />
      )}
      
      {(layer === 'all' || layer === 'sphere') && (
        <GenesisSphere 
          isThinking={isThinking} 
          cells={gridData.cells}
          activeIds={activeIds}
        />
      )}
      
      {(layer === 'all' || layer === 'grid') && (
        <MemoryGridLayer 
          cells={gridData.cells} 
          activeIds={activeIds}
          isThinking={isThinking}
        />
      )}
      
      <OrbitControls
        enablePan={false}
        enableZoom={true}
        minDistance={3}
        maxDistance={15}
        autoRotate={!isThinking}
        autoRotateSpeed={0.5}
      />
    </>
  );
}

export function Memory3D({ isThinking = false, activeMemoryIds = [], onEquilibriumReached }: Memory3DProps) {
  const [gridData, setGridData] = useState<MemoryGridData | null>(null);
  const [selectedCell, setSelectedCell] = useState<MemoryCell | null>(null);
  const [layer, setLayer] = useState<ViewLayer>('all');
  const prevCellCount = useRef(0);
  
  const fetchMemories = useCallback(async () => {
    try {
      const res = await fetch('/api/memories');
      if (res.ok) {
        const data = await res.json();
        if (data.success) {
          if (data.cells.length > prevCellCount.current) {
            const newCells = data.cells.slice(prevCellCount.current);
            const hasEquilibrium = newCells.some((c: MemoryCell) => c.state === 0);
            if (hasEquilibrium && onEquilibriumReached) {
              onEquilibriumReached();
            }
          }
          prevCellCount.current = data.cells.length;
          setGridData(data);
        }
      }
    } catch (e) {
      console.error('Error fetching memories:', e);
    }
  }, [onEquilibriumReached]);
  
  useEffect(() => {
    fetchMemories();
    const interval = setInterval(fetchMemories, 2000);
    return () => clearInterval(interval);
  }, [fetchMemories]);

  const layerLabels: Record<ViewLayer, string> = {
    all: 'TRINIDAD',
    grid: 'B2:GRID',
    sphere: 'B3:GENESIS',
    cube: 'B10:VOLUMEN'
  };

  if (!gridData) {
    return (
      <div className="h-full flex items-center justify-center bg-black text-cyan-400 font-mono">
        <motion.div
          animate={{ opacity: [0.5, 1, 0.5] }}
          transition={{ duration: 1.5, repeat: Infinity }}
        >
          Inicializando Topología Cuántica...
        </motion.div>
      </div>
    );
  }
  
  return (
    <div className="h-full flex flex-col bg-black overflow-hidden">
      <div className="flex justify-between items-center px-3 py-2 border-b border-cyan-500/30 bg-black/80 z-10">
        <div className="flex items-center gap-3">
          <span className="text-cyan-400 font-mono text-xs">
            MEMORIA TOPOLÓGICA
          </span>
          <span className="text-purple-400/70 font-mono text-[10px]">
            DIM-{gridData.dimension}
          </span>
          <span className="text-zinc-500 font-mono text-[10px]">
            {gridData.total} cristales
          </span>
        </div>
        
        <div className="flex gap-1">
          {(Object.keys(layerLabels) as ViewLayer[]).map(l => (
            <button
              key={l}
              onClick={() => setLayer(l)}
              className={`px-2 py-0.5 text-[10px] font-mono rounded transition-all ${
                layer === l 
                  ? 'bg-cyan-500/30 text-cyan-300 border border-cyan-500/50' 
                  : 'text-zinc-500 hover:text-cyan-400 border border-transparent'
              }`}
              data-testid={`layer-${l}`}
            >
              {layerLabels[l]}
            </button>
          ))}
        </div>
        
        <div className="flex items-center gap-2">
          {isThinking && (
            <motion.span
              className="text-purple-400 font-mono text-[10px]"
              animate={{ opacity: [0.5, 1, 0.5] }}
              transition={{ duration: 0.5, repeat: Infinity }}
            >
              ⟐ BUSCANDO...
            </motion.span>
          )}
          <span className={`font-mono text-xs ${
            gridData.saturation > 0.7 ? 'text-red-400' : 
            gridData.saturation > 0.4 ? 'text-orange-400' : 'text-cyan-400'
          }`}>
            SAT: {(gridData.saturation * 100).toFixed(0)}%
          </span>
        </div>
      </div>
      
      <div className="flex-1 relative">
        {isWebGLAvailable() ? (
          <WebGLErrorBoundary fallback={
            <div className="h-full p-4 flex flex-col items-center justify-center bg-gradient-to-br from-gray-900 to-black">
              <div className="grid grid-cols-8 gap-1 mb-4">
                {gridData.cells.slice(0, 64).map((cell) => (
                  <div key={cell.id} className={`w-4 h-4 rounded-sm transition-all ${cell.state === -1 ? 'bg-white' : cell.state === 1 ? 'bg-red-500' : 'bg-zinc-800'}`} />
                ))}
              </div>
              <div className="text-cyan-400/60 text-xs font-mono">Modo 2D (WebGL error)</div>
            </div>
          }>
            <Canvas
              camera={{ position: [4, 3, 4], fov: 50 }}
              gl={{ antialias: true, alpha: true, failIfMajorPerformanceCaveat: false }}
              style={{ background: 'radial-gradient(ellipse at center, #0a0a1a 0%, #000000 100%)' }}
            >
              <Scene 
                gridData={gridData} 
                isThinking={isThinking} 
                activeIds={activeMemoryIds}
                layer={layer}
              />
            </Canvas>
          </WebGLErrorBoundary>
        ) : (
          <div className="h-full p-4 flex flex-col items-center justify-center bg-gradient-to-br from-gray-900 to-black">
            <div className="grid grid-cols-8 gap-1 mb-4">
              {gridData.cells.slice(0, 64).map((cell, idx) => (
                <div
                  key={cell.id}
                  className={`w-4 h-4 rounded-sm transition-all ${
                    cell.state === -1 ? 'bg-white shadow-white/50 shadow-sm' :
                    cell.state === 1 ? 'bg-red-500 shadow-red-500/50 shadow-sm' :
                    'bg-zinc-800'
                  } ${activeMemoryIds.includes(cell.id) && isThinking ? 'ring-1 ring-purple-500 animate-pulse' : ''}`}
                  title={cell.text}
                />
              ))}
            </div>
            <div className="text-cyan-400/60 text-xs font-mono">
              Modo 2D (WebGL no disponible)
            </div>
            <div className="text-zinc-500 text-[10px] mt-2">
              {gridData.total} cristales | DIM-{gridData.dimension}
            </div>
          </div>
        )}
        
        <div className="absolute bottom-2 left-2 text-[9px] font-mono text-zinc-600 pointer-events-none">
          <div>B2: Grid 2D (Almacenamiento)</div>
          <div>B3: Esfera (Genesis Librarian)</div>
          <div>B10: Cubo (Volumen Total)</div>
        </div>
        
        {layer !== 'all' && (
          <div className="absolute top-2 left-2 text-xs font-mono text-purple-400/80">
            Vista: {layerLabels[layer]}
          </div>
        )}
      </div>
      
      {gridData.biomonitor && (
        <div className="border-t border-cyan-500/20 bg-black/80 px-3 py-1 flex justify-between text-[10px] font-mono">
          <div className="flex gap-3">
            <span className="text-white">ORDEN: {gridData.biomonitor.state_distribution?.ORDEN || 0}</span>
            <span className="text-zinc-500">CAOS: {gridData.biomonitor.state_distribution?.CAOS || 0}</span>
            <span className="text-red-400">VECTOR: {gridData.biomonitor.state_distribution?.VECTOR || 0}</span>
          </div>
          <span className={`${
            gridData.biomonitor.monitor_state === 'BALANCED' ? 'text-green-400' :
            gridData.biomonitor.monitor_state === 'CRYSTALLIZING' ? 'text-purple-400' : 'text-yellow-400'
          }`}>
            {gridData.biomonitor.monitor_state}
          </span>
        </div>
      )}
    </div>
  );
}
