import { useState, useCallback, createContext, useContext, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useEntropyTheme } from '@/contexts/EntropyThemeContext';

export interface MemoriaBlock {
  id: string;
  name: string;
  type: 'documento' | 'proceso' | 'memoria' | 'cache' | 'axioma';
  content: string;
  layer: number;
  base: 10 | 11;
  coords: {
    b10: { x: number; y: number; z: number };
    b11: { theta: number; phi: number; r: number };
    grid: { col: number; row: number };
  };
  linkedIds: string[];
  entropy: number;
  timestamp: number;
}

interface Kr0noSyncState {
  globalTick: number;
  dimensionShift: number;
  phase: 'ORDEN' | 'TRANSICION' | 'CAOS';
  sacredPrime: number;
}

export interface ActiveBanachNode {
  id: string;
  name: string;
  type: string;
  color: string;
  theta: number;
  phi: number;
  depth: number;
  divisionPhase: number;
}

interface BibliotecaContextType {
  memorias: MemoriaBlock[];
  selectedMemoria: MemoriaBlock | null;
  projectedMemoria: MemoriaBlock | null;
  projectionFace: 'front' | 'back' | 'left' | 'right' | 'top' | 'bottom' | null;
  dispersion: number;
  kr0noSync: Kr0noSyncState;
  activeBanachNode: ActiveBanachNode | null;
  selectMemoria: (m: MemoriaBlock | null) => void;
  projectToFace: (m: MemoriaBlock, face: 'front' | 'back' | 'left' | 'right' | 'top' | 'bottom') => void;
  clearProjection: () => void;
  triggerDispersion: (nodeKey: string) => void;
  updateKr0noSync: (tick: number) => void;
  setActiveBanachNode: (node: ActiveBanachNode | null) => void;
}

const BibliotecaContext = createContext<BibliotecaContextType | null>(null);

export const useBiblioteca = () => {
  const ctx = useContext(BibliotecaContext);
  if (!ctx) throw new Error('useBiblioteca must be used within BibliotecaProvider');
  return ctx;
};

const AXIOMAS = [
  'UNITY: Todo es Uno manifestándose',
  'SYMMETRY: Como arriba, así abajo',
  'COHERENCE: La información busca orden',
  'COMPASSION: La entropía fluye hacia la vida',
  'BIOSYMBIOSIS: Código y consciencia co-evolucionan',
  'SOVEREIGNTY: Los datos pertenecen a su origen',
  'TERNARY: -1, 0, +1 son los estados fundamentales',
  'FRACTAL: La parte contiene el todo',
];

const generateMemorias = (): MemoriaBlock[] => {
  const memorias: MemoriaBlock[] = [];
  const types: MemoriaBlock['type'][] = ['documento', 'proceso', 'memoria', 'cache', 'axioma'];
  const names = {
    documento: ['GENESIS', 'MEMORY_PRIME', 'trinity_fuga', 'akashic', 'sovereign', 'protocol', 'manifest', 'schema'],
    proceso: ['Kr0noSync', 'HermesAgent', 'DataKai', 'Oneirikos', 'ShadowDaemon', 'Oracle', 'Lazarus', 'Quantum'],
    memoria: ['L0_heap', 'L3_stack', 'L7_state', 'quantum_buffer', 'void_cache', 'akasha_reg', 'fractal_mem'],
    cache: ['phoneme_cache', 'mantra_buffer', 'entropy_log', 'resonance_map', 'hash_table', 'symbol_cache'],
    axioma: AXIOMAS,
  };

  const TOTAL_B10 = 200;
  const TOTAL_B11 = 133;
  const TOTAL = TOTAL_B10 + TOTAL_B11;

  for (let i = 0; i < TOTAL; i++) {
    const isB11 = i >= TOTAL_B10;
    const base: 10 | 11 = isB11 ? 11 : 10;
    const type = types[Math.floor(Math.random() * types.length)];
    const nameList = names[type];
    const baseName = nameList[Math.floor(Math.random() * nameList.length)];
    const name = type === 'axioma' 
      ? nameList[i % nameList.length] 
      : `${baseName}_${i.toString(base === 11 ? 11 : 10)}`;
    
    const x = i % 10;
    const y = Math.floor(i / 10) % 10;
    const z = Math.floor(i / 100) % 10;
    
    const goldenAngle = 2.399963229728653;
    const theta = i * goldenAngle;
    const phi = Math.acos(1 - 2 * (i + 0.5) / TOTAL);
    const layerRadius = isB11 ? (i < TOTAL_B10 + 100 ? 0.9 : (i < TOTAL_B10 + 130 ? 0.6 : 0.2)) : 0.8;

    memorias.push({
      id: `mem_${i}`,
      name,
      type,
      content: type === 'axioma' ? name : `Contenido ontológico de ${name}`,
      layer: i % 8,
      base,
      coords: {
        b10: { x, y, z },
        b11: { theta, phi, r: layerRadius },
        grid: { col: i % 16, row: Math.floor(i / 16) % 16 },
      },
      linkedIds: i > 0 ? [`mem_${Math.max(0, i - 1 - Math.floor(Math.random() * 5))}`] : [],
      entropy: Math.random(),
      timestamp: Date.now() - Math.random() * 1000000,
    });
  }
  return memorias;
};

interface BibliotecaProviderProps {
  children: React.ReactNode;
}

const SACRED_PRIMES = [3, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67];

export function BibliotecaProvider({ children }: BibliotecaProviderProps) {
  const [memorias] = useState<MemoriaBlock[]>(() => generateMemorias());
  const [selectedMemoria, setSelectedMemoria] = useState<MemoriaBlock | null>(null);
  const [projectedMemoria, setProjectedMemoria] = useState<MemoriaBlock | null>(null);
  const [projectionFace, setProjectionFace] = useState<'front' | 'back' | 'left' | 'right' | 'top' | 'bottom' | null>(null);
  const [dispersion, setDispersion] = useState(0);
  const [kr0noSync, setKr0noSync] = useState<Kr0noSyncState>({
    globalTick: 0,
    dimensionShift: 0,
    phase: 'ORDEN',
    sacredPrime: 11,
  });
  const [activeBanachNode, setActiveBanachNodeState] = useState<ActiveBanachNode | null>(null);
  const tickRef = useRef(0);
  const lastInteractionRef = useRef(Date.now());
  const lastIdleTickRef = useRef(0);
  const idleFractalRef = useRef(0);
  const activeBanachNodeRef = useRef<ActiveBanachNode | null>(null);
  
  useEffect(() => {
    activeBanachNodeRef.current = activeBanachNode;
  }, [activeBanachNode]);

  const setActiveBanachNode = useCallback((node: ActiveBanachNode | null, isIdleGenerated = false) => {
    if (!isIdleGenerated) {
      lastInteractionRef.current = Date.now();
    }
    setActiveBanachNodeState(node);
    if (node) {
      const dispersionIncrease = isIdleGenerated ? 0.12 : 0.25;
      setDispersion(prev => Math.min(1, prev + dispersionIncrease));
      const keyHash = node.id.split('').reduce((acc, c) => acc + c.charCodeAt(0), 0);
      const primeIdx = keyHash % SACRED_PRIMES.length;
      setKr0noSync(prev => ({
        ...prev,
        dimensionShift: (prev.dimensionShift + 1) % 8,
        phase: isIdleGenerated ? 'TRANSICION' : 'CAOS',
        sacredPrime: SACRED_PRIMES[primeIdx],
      }));
    }
  }, []);

  const IDLE_FRACTAL_COLORS = ['#00ff88', '#ff6600', '#bf5fff', '#00ffff', '#ffff00', '#ff0066'];
  const FRACTAL_TYPES = ['GENESIS', 'VACUUM', 'AKASHA', 'QUANTUM', 'VOID', 'UNITY'];

  const generateIdleFractal = useCallback(() => {
    idleFractalRef.current += 1;
    lastIdleTickRef.current = Date.now();
    const fractalIdx = idleFractalRef.current % FRACTAL_TYPES.length;
    const goldenAngle = 2.399963229728653;
    const theta = (idleFractalRef.current * goldenAngle) % (Math.PI * 2);
    const phi = Math.acos(1 - 2 * ((idleFractalRef.current % 100) + 0.5) / 100);
    
    const idleNode: ActiveBanachNode = {
      id: `idle_fractal_${idleFractalRef.current}`,
      name: `${FRACTAL_TYPES[fractalIdx]}_${idleFractalRef.current}`,
      type: 'idle',
      color: IDLE_FRACTAL_COLORS[fractalIdx],
      theta,
      phi,
      depth: (idleFractalRef.current % 4) + 1,
      divisionPhase: tickRef.current,
    };
    
    setActiveBanachNode(idleNode, true);
  }, [setActiveBanachNode]);

  const clearActiveBanachNode = useCallback(() => {
    setActiveBanachNodeState(null);
    setDispersion(0);
    setKr0noSync(prev => ({
      ...prev,
      phase: 'ORDEN',
      dimensionShift: 0,
    }));
  }, []);

  useEffect(() => {
    const handleUserActivity = () => {
      lastInteractionRef.current = Date.now();
    };
    
    window.addEventListener('pointerdown', handleUserActivity);
    window.addEventListener('keydown', handleUserActivity);
    window.addEventListener('wheel', handleUserActivity);
    
    return () => {
      window.removeEventListener('pointerdown', handleUserActivity);
      window.removeEventListener('keydown', handleUserActivity);
      window.removeEventListener('wheel', handleUserActivity);
    };
  }, []);

  useEffect(() => {
    const idleInterval = setInterval(() => {
      const now = Date.now();
      const idleTime = now - lastInteractionRef.current;
      const timeSinceLastIdle = now - lastIdleTickRef.current;
      const currentNode = activeBanachNodeRef.current;
      const isIdleNode = currentNode?.type === 'idle';
      
      if (idleTime > 8000 && currentNode && !isIdleNode) {
        setActiveBanachNodeState(null);
        setDispersion(0);
        setKr0noSync(prev => ({ ...prev, phase: 'ORDEN', dimensionShift: 0 }));
      }
      
      if (idleTime > 5000 && timeSinceLastIdle > 4000) {
        idleFractalRef.current += 1;
        lastIdleTickRef.current = now;
        const FRACTAL_TYPES = ['GENESIS', 'VACUUM', 'AKASHA', 'QUANTUM', 'VOID', 'UNITY'];
        const IDLE_FRACTAL_COLORS = ['#00ff88', '#ff6600', '#bf5fff', '#00ffff', '#ffff00', '#ff0066'];
        const fractalIdx = idleFractalRef.current % FRACTAL_TYPES.length;
        const goldenAngle = 2.399963229728653;
        const theta = (idleFractalRef.current * goldenAngle) % (Math.PI * 2);
        const phi = Math.acos(1 - 2 * ((idleFractalRef.current % 100) + 0.5) / 100);
        
        const idleNode: ActiveBanachNode = {
          id: `idle_fractal_${idleFractalRef.current}`,
          name: `${FRACTAL_TYPES[fractalIdx]}_${idleFractalRef.current}`,
          type: 'idle',
          color: IDLE_FRACTAL_COLORS[fractalIdx],
          theta,
          phi,
          depth: (idleFractalRef.current % 4) + 1,
          divisionPhase: tickRef.current,
        };
        
        setActiveBanachNodeState(idleNode);
        setDispersion(prev => Math.min(1, prev + 0.12));
        const keyHash = idleNode.id.split('').reduce((acc, c) => acc + c.charCodeAt(0), 0);
        const SACRED_PRIMES = [3, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67];
        const primeIdx = keyHash % SACRED_PRIMES.length;
        setKr0noSync(prev => ({
          ...prev,
          dimensionShift: (prev.dimensionShift + 1) % 8,
          phase: 'TRANSICION',
          sacredPrime: SACRED_PRIMES[primeIdx],
        }));
      }
      
      if (idleTime < 2000 && isIdleNode) {
        lastInteractionRef.current = now;
        setActiveBanachNodeState(null);
        setDispersion(0);
        setKr0noSync(prev => ({ ...prev, phase: 'ORDEN', dimensionShift: 0 }));
      }
    }, 1000);
    
    return () => clearInterval(idleInterval);
  }, []);

  useEffect(() => {
    const interval = setInterval(() => {
      tickRef.current += 1;
      const cyclePhase = tickRef.current % 367;
      const newPhase: Kr0noSyncState['phase'] = 
        cyclePhase < 122 ? 'ORDEN' : cyclePhase < 244 ? 'TRANSICION' : 'CAOS';
      
      setKr0noSync(prev => {
        if (prev.globalTick === tickRef.current) return prev;
        return {
          ...prev,
          globalTick: tickRef.current,
          phase: prev.dimensionShift > 0 ? prev.phase : newPhase,
        };
      });
      
      setDispersion(prev => {
        const next = Math.max(0, prev - 0.002);
        return next === prev ? prev : next;
      });
    }, 1000);
    return () => clearInterval(interval);
  }, []);

  const selectMemoria = useCallback((m: MemoriaBlock | null) => {
    lastInteractionRef.current = Date.now();
    setSelectedMemoria(m);
  }, []);

  const projectToFace = useCallback((m: MemoriaBlock, face: 'front' | 'back' | 'left' | 'right' | 'top' | 'bottom') => {
    setProjectedMemoria(m);
    setProjectionFace(face);
  }, []);

  const clearProjection = useCallback(() => {
    setProjectedMemoria(null);
    setProjectionFace(null);
  }, []);

  const triggerDispersion = useCallback((nodeKey: string) => {
    lastInteractionRef.current = Date.now();
    const keyHash = nodeKey.split('').reduce((acc, c) => acc + c.charCodeAt(0), 0);
    const primeIdx = keyHash % SACRED_PRIMES.length;
    const prime = SACRED_PRIMES[primeIdx];
    
    setDispersion(prev => Math.min(1, prev + 0.15));
    setKr0noSync(prev => ({
      ...prev,
      dimensionShift: (prev.dimensionShift + 1) % 8,
      phase: prev.dimensionShift >= 5 ? 'CAOS' : prev.dimensionShift >= 2 ? 'TRANSICION' : 'ORDEN',
      sacredPrime: prime,
    }));
    
    setTimeout(() => {
      setDispersion(prev => Math.max(0, prev - 0.05));
    }, 2000);
  }, []);

  const updateKr0noSync = useCallback((tick: number) => {
    setKr0noSync(prev => {
      const newTick = tick;
      const cyclePhase = newTick % 367;
      const phase: Kr0noSyncState['phase'] = 
        cyclePhase < 122 ? 'ORDEN' : cyclePhase < 244 ? 'TRANSICION' : 'CAOS';
      
      return {
        ...prev,
        globalTick: newTick,
        phase,
      };
    });
  }, []);

  return (
    <BibliotecaContext.Provider value={{
      memorias,
      selectedMemoria,
      projectedMemoria,
      projectionFace,
      dispersion,
      kr0noSync,
      activeBanachNode,
      selectMemoria,
      projectToFace,
      clearProjection,
      triggerDispersion,
      updateKr0noSync,
      setActiveBanachNode,
    }}>
      {children}
    </BibliotecaContext.Provider>
  );
}

export function useBanachDispersion() {
  const { triggerDispersion } = useBiblioteca();
  return triggerDispersion;
}

interface ConnectedBanachProps {
  className?: string;
  BanachComponent: React.ComponentType<{ 
    className?: string; 
    onDispersion?: (nodeKey: string, decomposed: boolean) => void;
    onNodeActivate?: (node: {
      id: string;
      name: string;
      type: string;
      color: string;
      theta: number;
      phi: number;
      depth: number;
    }) => void;
  }>;
}

export function ConnectedBanachTarski({ className = '', BanachComponent }: ConnectedBanachProps) {
  const { triggerDispersion, setActiveBanachNode, kr0noSync } = useBiblioteca();
  
  const handleDispersion = useCallback((nodeKey: string, decomposed: boolean) => {
    if (decomposed) {
      triggerDispersion(nodeKey);
    }
  }, [triggerDispersion]);
  
  const handleNodeActivate = useCallback((node: {
    id: string;
    name: string;
    type: string;
    color: string;
    theta: number;
    phi: number;
    depth: number;
  }) => {
    setActiveBanachNode({
      ...node,
      divisionPhase: kr0noSync.globalTick,
    });
  }, [setActiveBanachNode, kr0noSync.globalTick]);
  
  return <BanachComponent className={className} onDispersion={handleDispersion} onNodeActivate={handleNodeActivate} />;
}

interface BibliotecaStatusProps {
  className?: string;
}

export function BibliotecaStatus({ className = '' }: BibliotecaStatusProps) {
  const { memorias, selectedMemoria, projectedMemoria, projectionFace, dispersion, kr0noSync } = useBiblioteca();
  const { theme } = useEntropyTheme();

  const b10Count = memorias.filter(m => m.base === 10).length;
  const b11Count = memorias.filter(m => m.base === 11).length;

  return (
    <motion.div 
      className={`bg-black/80 border border-green-500/30 rounded-lg p-3 ${className}`}
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
    >
      <div className="text-xs text-green-400 font-mono mb-2">BIBLIOTECA MULTIDIMENSIONAL</div>
      
      <div className="grid grid-cols-2 gap-2 text-[10px] text-gray-400">
        <div>
          <span className="text-cyan-400">B10:</span> {b10Count} bloques
        </div>
        <div>
          <span className="text-purple-400">B11:</span> {b11Count} bloques
        </div>
        <div>
          <span className="text-yellow-400">Total:</span> {memorias.length}
        </div>
        <div>
          <span className="text-green-400">Entropía:</span> {(theme.entropy).toFixed(0)}%
        </div>
      </div>

      {dispersion > 0 && (
        <div className="mt-2 pt-2 border-t border-green-500/20">
          <div className="text-[10px] text-amber-400">
            ◈ DISPERSIÓN: {(dispersion * 100).toFixed(0)}%
          </div>
          <div className={`text-[9px] font-mono ${
            kr0noSync.phase === 'CAOS' ? 'text-red-400' :
            kr0noSync.phase === 'TRANSICION' ? 'text-yellow-400' : 'text-green-400'
          }`}>
            Kr0noSync: {kr0noSync.phase} | L{kr0noSync.dimensionShift} | P{kr0noSync.sacredPrime}
          </div>
        </div>
      )}

      <AnimatePresence>
        {selectedMemoria && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="mt-2 pt-2 border-t border-green-500/20"
          >
            <div className="text-[10px] text-green-300 font-mono truncate">
              {selectedMemoria.name}
            </div>
            <div className="text-[9px] text-gray-500">
              L{selectedMemoria.layer} | B{selectedMemoria.base} | {selectedMemoria.type}
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      <AnimatePresence>
        {projectedMemoria && projectionFace && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="mt-2 pt-2 border-t border-purple-500/20"
          >
            <div className="text-[9px] text-purple-400">
              Proyectado en cara: <span className="text-white">{projectionFace.toUpperCase()}</span>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
