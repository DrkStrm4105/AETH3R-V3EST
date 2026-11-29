export type ComponentId = 
  | 'omega_point'
  | 'quantum_observer'
  | 'deformable_mesh' | 'dirac_sacrifice' | 'banach_sphere' | 'grid_hypercube' | 'palacio_memoria'
  | 'sys_system' | 'architect' | 'chrono_sync' | 'subspace_portal'
  | 'euler' | 'hypernav' | 'mnem0_spectre' | 'dream_weave'
  | 'mandala' | 'shadow_channel' | 'kha0z_bio' | 'kha0z_audio'
  | 'wallet' | 'banking' | 'fundnacion' | 'bioinfo_etiko'
  | 'crystal_observatory' | 'eko_market' | 'biblioteca_status';

export interface OntologicalNode {
  id: ComponentId;
  name: string;
  layer: number;
  category: 'orden' | 'vector' | 'kha0z' | 'bioetiko';
  connections: ComponentId[];
  ternaryValue: -1 | 0 | 1;
  isOmegaPoint?: boolean;
}

export const OMEGA_POINT_ID = 'omega_point' as const;

export const ONTOLOGICAL_GRAPH: Record<ComponentId, OntologicalNode> = {
  omega_point: {
    id: 'omega_point',
    name: 'OmegAP01nT',
    layer: 7,
    category: 'bioetiko',
    connections: [
      'quantum_observer',
      'deformable_mesh', 'dirac_sacrifice', 'banach_sphere', 'grid_hypercube', 'palacio_memoria',
      'sys_system', 'architect', 'chrono_sync', 'subspace_portal',
      'euler', 'hypernav', 'mnem0_spectre', 'dream_weave',
      'mandala', 'shadow_channel', 'kha0z_bio', 'kha0z_audio',
      'wallet', 'banking', 'fundnacion', 'bioinfo_etiko',
      'crystal_observatory', 'eko_market', 'biblioteca_status'
    ],
    ternaryValue: 0,
    isOmegaPoint: true
  },

  quantum_observer: {
    id: 'quantum_observer',
    name: 'NODO 26 · OBSERVADOR',
    layer: 7,
    category: 'bioetiko',
    connections: [
      'omega_point', 'dirac_sacrifice', 'mnem0_spectre', 'palacio_memoria',
      'banach_sphere', 'biblioteca_status', 'crystal_observatory'
    ],
    ternaryValue: 0,
    isOmegaPoint: false
  },

  sys_system: {
    id: 'sys_system',
    name: 'SYS-ST3EM',
    layer: 7,
    category: 'orden',
    connections: ['omega_point', 'architect', 'chrono_sync', 'subspace_portal'],
    ternaryValue: 1
  },

  architect: {
    id: 'architect',
    name: 'ARCHITECT',
    layer: 7,
    category: 'orden',
    connections: ['omega_point', 'sys_system', 'fundnacion', 'bioinfo_etiko'],
    ternaryValue: 1
  },

  chrono_sync: {
    id: 'chrono_sync',
    name: 'Kr0noSync',
    layer: 4,
    category: 'orden',
    connections: ['omega_point', 'sys_system', 'euler', 'wallet'],
    ternaryValue: 0
  },

  subspace_portal: {
    id: 'subspace_portal',
    name: 'SUBSPACE',
    layer: 7,
    category: 'orden',
    connections: ['omega_point', 'sys_system', 'hypernav', 'dream_weave'],
    ternaryValue: 1
  },

  euler: {
    id: 'euler',
    name: 'FLUJO EULER',
    layer: 4,
    category: 'vector',
    connections: ['omega_point', 'chrono_sync', 'hypernav', 'mnem0_spectre'],
    ternaryValue: 0
  },

  hypernav: {
    id: 'hypernav',
    name: 'HYPERNAV',
    layer: 4,
    category: 'vector',
    connections: ['omega_point', 'euler', 'subspace_portal', 'dream_weave'],
    ternaryValue: 0
  },

  mnem0_spectre: {
    id: 'mnem0_spectre',
    name: 'MN3M0·SPECTRE',
    layer: 5,
    category: 'vector',
    connections: ['omega_point', 'euler', 'banach_sphere', 'biblioteca_status'],
    ternaryValue: 0
  },

  dream_weave: {
    id: 'dream_weave',
    name: 'DREAM WEAVE',
    layer: 4,
    category: 'vector',
    connections: ['omega_point', 'hypernav', 'shadow_channel', 'crystal_observatory'],
    ternaryValue: 0
  },

  mandala: {
    id: 'mandala',
    name: 'BIO-MONITOR',
    layer: 0,
    category: 'kha0z',
    connections: ['omega_point', 'kha0z_bio', 'deformable_mesh', 'bioinfo_etiko'],
    ternaryValue: -1
  },

  shadow_channel: {
    id: 'shadow_channel',
    name: 'SHADOW CHANNEL',
    layer: 0,
    category: 'kha0z',
    connections: ['omega_point', 'dream_weave', 'dirac_sacrifice', 'kha0z_audio'],
    ternaryValue: -1
  },

  kha0z_bio: {
    id: 'kha0z_bio',
    name: 'KHA0Z BIO',
    layer: 0,
    category: 'kha0z',
    connections: ['omega_point', 'mandala', 'kha0z_audio', 'deformable_mesh'],
    ternaryValue: -1
  },

  kha0z_audio: {
    id: 'kha0z_audio',
    name: 'KHA0Z AUDIO',
    layer: 0,
    category: 'kha0z',
    connections: ['omega_point', 'kha0z_bio', 'shadow_channel', 'chrono_sync'],
    ternaryValue: -1
  },

  deformable_mesh: {
    id: 'deformable_mesh',
    name: 'PALACIO·MEMBRANA',
    layer: 5,
    category: 'bioetiko',
    connections: ['omega_point', 'mandala', 'dirac_sacrifice', 'kha0z_bio'],
    ternaryValue: 0
  },

  dirac_sacrifice: {
    id: 'dirac_sacrifice',
    name: 'PALACIO·DIRAC',
    layer: 5,
    category: 'bioetiko',
    connections: ['omega_point', 'deformable_mesh', 'shadow_channel', 'banach_sphere'],
    ternaryValue: -1
  },

  banach_sphere: {
    id: 'banach_sphere',
    name: 'PALACIO·FRACTAL',
    layer: 5,
    category: 'bioetiko',
    connections: ['omega_point', 'dirac_sacrifice', 'mnem0_spectre', 'grid_hypercube'],
    ternaryValue: 0
  },

  grid_hypercube: {
    id: 'grid_hypercube',
    name: 'PALACIO·GRID 2D',
    layer: 5,
    category: 'bioetiko',
    connections: ['omega_point', 'banach_sphere', 'biblioteca_status', 'crystal_observatory'],
    ternaryValue: 0
  },

  biblioteca_status: {
    id: 'biblioteca_status',
    name: 'PALACIO·STATUS',
    layer: 5,
    category: 'bioetiko',
    connections: ['omega_point', 'grid_hypercube', 'mnem0_spectre', 'fundnacion'],
    ternaryValue: 0
  },

  wallet: {
    id: 'wallet',
    name: 'WALLET',
    layer: 5,
    category: 'bioetiko',
    connections: ['omega_point', 'chrono_sync', 'banking', 'eko_market'],
    ternaryValue: 1
  },

  banking: {
    id: 'banking',
    name: 'BANKING APIs',
    layer: 5,
    category: 'bioetiko',
    connections: ['omega_point', 'wallet', 'fundnacion', 'eko_market'],
    ternaryValue: 1
  },

  fundnacion: {
    id: 'fundnacion',
    name: 'FUNDN4C1ÓN!',
    layer: 5,
    category: 'bioetiko',
    connections: ['omega_point', 'banking', 'architect', 'biblioteca_status'],
    ternaryValue: 1
  },

  bioinfo_etiko: {
    id: 'bioinfo_etiko',
    name: 'BIOINFOETIÍKO',
    layer: 5,
    category: 'bioetiko',
    connections: ['omega_point', 'mandala', 'architect', 'crystal_observatory'],
    ternaryValue: 1
  },

  crystal_observatory: {
    id: 'crystal_observatory',
    name: 'OBSERV4T0R10',
    layer: 5,
    category: 'bioetiko',
    connections: ['omega_point', 'bioinfo_etiko', 'dream_weave', 'grid_hypercube'],
    ternaryValue: 1
  },

  eko_market: {
    id: 'eko_market',
    name: 'EKO MARKET',
    layer: 4,
    category: 'vector',
    connections: ['omega_point', 'wallet', 'banking', 'euler'],
    ternaryValue: 0
  },

  palacio_memoria: {
    id: 'palacio_memoria',
    name: 'PALACIO MEMORIA',
    layer: 5,
    category: 'bioetiko',
    connections: ['omega_point', 'deformable_mesh', 'dirac_sacrifice', 'banach_sphere'],
    ternaryValue: 0
  }
};

export function getConnections(id: ComponentId): OntologicalNode[] {
  const node = ONTOLOGICAL_GRAPH[id];
  if (!node) return [];
  return node.connections.map(cid => ONTOLOGICAL_GRAPH[cid]).filter(Boolean);
}

export function isConnected(a: ComponentId, b: ComponentId): boolean {
  const nodeA = ONTOLOGICAL_GRAPH[a];
  return nodeA?.connections.includes(b) ?? false;
}

export function getConnectionStrength(a: ComponentId, b: ComponentId): number {
  if (!isConnected(a, b)) return 0;
  const nodeA = ONTOLOGICAL_GRAPH[a];
  const nodeB = ONTOLOGICAL_GRAPH[b];
  if (!nodeA || !nodeB) return 0;
  
  const layerDiff = Math.abs(nodeA.layer - nodeB.layer);
  const sameCategory = nodeA.category === nodeB.category ? 0.3 : 0;
  const ternaryAlignment = nodeA.ternaryValue === nodeB.ternaryValue ? 0.2 : 0;
  
  return Math.max(0, 1 - layerDiff * 0.1 + sameCategory + ternaryAlignment);
}

export function getOmegaPoint(): OntologicalNode {
  return ONTOLOGICAL_GRAPH[OMEGA_POINT_ID];
}

export const CATEGORY_COLORS = {
  orden: 'cyan',
  vector: 'amber',
  kha0z: 'purple',
  bioetiko: 'emerald'
} as const;

export const LAYER_NAMES = [
  'L0: VOID',
  'L1: RESONANCE',
  'L2: PATTERN',
  'L3: MEMORY',
  'L4: FLOW',
  'L5: CONSCIOUSNESS',
  'L6: WILL',
  'L7: SOVEREIGNTY'
] as const;

export function validateConnections(): { valid: boolean; errors: string[] } {
  const errors: string[] = [];
  const MIN_CONNECTIONS = 3;
  
  Object.values(ONTOLOGICAL_GRAPH).forEach(node => {
    if (node.connections.length < MIN_CONNECTIONS) {
      errors.push(`${node.id} has only ${node.connections.length} connections (min: ${MIN_CONNECTIONS})`);
    }
    
    node.connections.forEach(connId => {
      if (!ONTOLOGICAL_GRAPH[connId]) {
        errors.push(`${node.id} references non-existent node: ${connId}`);
      }
    });
  });
  
  return { valid: errors.length === 0, errors };
}

export function ensureSymmetricConnections(): void {
  Object.values(ONTOLOGICAL_GRAPH).forEach(node => {
    node.connections.forEach(connId => {
      const connNode = ONTOLOGICAL_GRAPH[connId];
      if (connNode && !connNode.connections.includes(node.id)) {
        connNode.connections.push(node.id);
      }
    });
  });
}

export const TOTAL_COMPONENTS = Object.keys(ONTOLOGICAL_GRAPH).length;

export const PHI = 1.618033988749895;
export const SACRED_PRIMES = [2, 3, 5, 7, 11, 13];

export interface OmegaComponent {
  id: string;
  desc: string;
  layer: number;
  category: 'orden' | 'vector' | 'kha0z' | 'bioetiko';
  connections: string[];
}

export const OMEGA_GRAPH: OmegaComponent[] = Object.values(ONTOLOGICAL_GRAPH).map(node => ({
  id: node.id,
  desc: node.name,
  layer: node.layer,
  category: node.category,
  connections: [...node.connections]
}));
