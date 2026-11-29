import { useEffect, useState, useCallback, useRef } from 'react';
import { io, Socket } from 'socket.io-client';

export interface EcosystemState {
  step: number;
  nodeCount: number;
  globalPhase: string;
  globalPhi: number;
  globalEnergy: number;
  phaseDistribution: { observation: number; seed: number; collapse: number };
  emergenceCount: number;
  kleinTax: number;
  netFlow: number;
}

export interface KernelState {
  mode: string;
  heartbeatBpm: number;
  stress: number;
  prana: number;
  mnemosyne: number;
  fiebre: number;
  nxChaos: number;
  uptime: number;
}

export interface WitnessState {
  globalPhi: number;
  globalPhase: string;
  globalEnergy: number;
  interpretation: string;
}

export interface TimeCrystalState {
  tick: number;
  phases: { MIND: number; EARTH: number; SPIRIT: number; MASTER: number };
  compositePhase: number;
  harmonicHz: number;
  ticksToMajor: number;
  ticksToGrand: number;
  event: {
    level: string;
    resonances: string[];
    message: string;
    harmonicHz: number;
  } | null;
}

export interface CrystalEvent {
  tick: number;
  level: string;
  resonances: string[];
  message: string;
  harmonic_hz: number;
  timestamp: number;
}

export interface NX0Heartbeat {
  tick: number;
  ecosystem: EcosystemState;
  kernel: KernelState | null;
  omega: any;
  witness: WitnessState | null;
  timeCrystal: TimeCrystalState | null;
  triadicPhase: string;
  globalPhi: number;
  globalEnergy: number;
  phaseDistribution: { observation: number; seed: number; collapse: number };
  genesisQuadrant: string;
  timestamp: number;
}

export interface OmegaUpdate {
  tick: number;
  phase: string;
  portfolioValue: number;
  fundBalance: number;
  marketValuation: any;
  oscillatorDynamics: any;
  timestamp: number;
}

export interface EmergenceEvent {
  tick: number;
  count: number;
  phase: string;
  phi: number;
  timestamp: number;
}

export interface ActiveProcess {
  id: number;
  name: string;
  state: string;
  type: 'standard' | 'return_node';
  energy: number;
  entangled_with: number | null;
}

export interface SystemPulse {
  timestamp: number;
  tick: number;
  health: number;
  entropy: number;
  resonance: {
    bio: number;
    social: number;
    tech: number;
    cosmic: number;
  };
  stress: number;
  return_nodes_count: number;
  dirac_pool: number;
  bus: number[];
  active_processes: ActiveProcess[];
  qml: {
    prediction: string | null;
    probability: number;
    confidence: number;
  };
}

export interface DreamUpdate {
  timestamp: number;
  epoch: number;
  loss: number;
  accuracy: number;
  patterns_learned: string[];
  dream_state: string;
}

export interface UseSocketReturn {
  isConnected: boolean;
  lastPulse: SystemPulse | null;
  lastDream: DreamUpdate | null;
  lastHeartbeat: NX0Heartbeat | null;
  lastOmegaUpdate: OmegaUpdate | null;
  lastEmergence: EmergenceEvent | null;
  lastCrystalEvent: CrystalEvent | null;
  heartbeatTick: number;
  triadicPhase: string;
  genesisQuadrant: string;
  requestStatus: () => void;
  perturbNode: (nodeId: string, intensity?: number) => void;
  clientCount: number;
}

export function useSocket(): UseSocketReturn {
  const [isConnected, setIsConnected] = useState(false);
  const [lastPulse, setLastPulse] = useState<SystemPulse | null>(null);
  const [lastDream, setLastDream] = useState<DreamUpdate | null>(null);
  const [lastHeartbeat, setLastHeartbeat] = useState<NX0Heartbeat | null>(null);
  const [lastOmegaUpdate, setLastOmegaUpdate] = useState<OmegaUpdate | null>(null);
  const [lastEmergence, setLastEmergence] = useState<EmergenceEvent | null>(null);
  const [lastCrystalEvent, setLastCrystalEvent] = useState<CrystalEvent | null>(null);
  const [heartbeatTick, setHeartbeatTick] = useState(0);
  const [triadicPhase, setTriadicPhase] = useState('0');
  const [genesisQuadrant, setGenesisQuadrant] = useState('ORDEN');
  const [clientCount, setClientCount] = useState(0);
  const socketRef = useRef<Socket | null>(null);

  useEffect(() => {
    const socket = io({
      path: '/socket.io',
      transports: ['polling', 'websocket'],
      reconnection: true,
      reconnectionAttempts: Infinity,
      reconnectionDelay: 1000,
      reconnectionDelayMax: 5000,
      timeout: 10000,
      autoConnect: true
    });

    socketRef.current = socket;

    socket.on('connect', () => {
      console.log('[NX0] Conectado al Heartbeat Engine');
      setIsConnected(true);
    });

    socket.on('disconnect', () => {
      console.log('[NX0] Desconectado');
      setIsConnected(false);
    });
    
    socket.on('connect_error', (error) => {
      if (Math.random() < 0.1) {
        console.log('[NX0] Reconectando...', error.message);
      }
    });

    socket.on('connected', (data: { clients: number; tick?: number }) => {
      setClientCount(data.clients);
      if (data.tick) setHeartbeatTick(data.tick);
    });

    socket.on('nx0_heartbeat', (data: NX0Heartbeat) => {
      setLastHeartbeat(data);
      setHeartbeatTick(data.tick);
      setTriadicPhase(data.triadicPhase);
      setGenesisQuadrant(data.genesisQuadrant);
    });

    socket.on('omega_update', (data: OmegaUpdate) => {
      setLastOmegaUpdate(data);
    });

    socket.on('emergence_event', (data: EmergenceEvent) => {
      setLastEmergence(data);
      console.log(`[NX0] EMERGENCE EVENT — Phase: ${data.phase}, Φ: ${data.phi.toFixed(4)}`);
    });

    socket.on('crystal_event', (data: CrystalEvent) => {
      setLastCrystalEvent(data);
      console.log(`[NX0] CRYSTAL EVENT — ${data.level}: ${data.message}`);
    });

    socket.on('system_pulse', (data: SystemPulse) => {
      setLastPulse(data);
    });

    socket.on('qml_dream', (data: DreamUpdate) => {
      setLastDream(data);
    });

    socket.on('system_status', (data: any) => {
      if (data.tick) setLastPulse(data);
    });

    socket.on('node_perturbed', (data: any) => {
      console.log(`[NX0] Node perturbed: ${data.nodeId}`);
    });

    return () => {
      socket.disconnect();
      socketRef.current = null;
    };
  }, []);

  const requestStatus = useCallback(() => {
    if (socketRef.current?.connected) {
      socketRef.current.emit('request_system_status');
    }
  }, []);

  const perturbNode = useCallback((nodeId: string, intensity: number = 0.5) => {
    if (socketRef.current?.connected) {
      socketRef.current.emit('perturb_node', { nodeId, intensity });
    }
  }, []);

  return {
    isConnected,
    lastPulse,
    lastDream,
    lastHeartbeat,
    lastOmegaUpdate,
    lastEmergence,
    lastCrystalEvent,
    heartbeatTick,
    triadicPhase,
    genesisQuadrant,
    requestStatus,
    perturbNode,
    clientCount
  };
}
