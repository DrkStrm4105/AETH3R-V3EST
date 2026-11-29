// client/src/lib/os/types.ts

import { Trit } from './ternary';

export type ProcessState = 'READY' | 'RUNNING' | 'BLOCKED' | 'TERMINATED';

export interface Process {
  id: number;
  name: string;
  state: ProcessState;
  priority: number; 
  cpuTime: number; 
  memoryUsage: number; 
  pc: number; 
  color: string;
  // Quantum Extensions
  quantum?: {
      spin: Trit; // -1 (Down), 0 (Superposition/Null), +1 (Up)
      coherence: number; // 0-100%
      entangledWith?: number; // PID
  };
}

export interface MemoryPage {
  id: number;
  processId: number | null; 
  content: string; 
  // Ternary visualization data
  trits?: Trit[]; 
  polarity?: Trit; // Dominant polarity of the block
  // === FÍSICA DE FUGA: Modo PHANTOM ===
  isPhantom?: boolean; // Si true, existe en memoria pero es invisible al radar visual
}

export interface File {
  id: string;
  name: string;
  type: 'FILE' | 'DIR';
  parentId: string | null;
  content: string;
  size: number;
}

export type BaseMode = 'BINARY' | 'TERNARY' | 'DECIMAL' | 'SECRET';

export interface KernelState {
  architecture: 'BINARY' | 'TERNARY';
  tick: number;
  health: number;  // Kha0z Protocol: ∑(process states), objetivo ≈ 0
  eulerFlux: number;  // Protocolo Euler: pulso matemático π/e (0-1)
  eulerIntensity?: number;  // Intensidad escalar (-radius a +radius)
  eulerEvent?: 'SPARK' | 'DECAY' | 'RESONANCE';  // Evento espontáneo actual
  eulerTide?: number;  // Marea de Euler: e^(iπ) + 1 - (n*x) = 0
  systemRadius: number;  // Scaling Fractal: 1=Cuántico, 10=Sistémico, 100=Cósmico
  scaleLevel: string;  // Nombre del nivel actual
  baseMode: BaseMode;  // La Base es la Llave: BINARY (sutil) o DECIMAL (denso)
  baseN: number;  // Valor numérico de la base: 2 o 10
  cpu: {
    runningProcessId: number | null;
    history: { tick: number; processId: number | null }[];
    // Ternary Registers
    registers: {
        A: Trit[]; // Accumulator
        B: Trit[]; // General
        S: Trit[]; // Status/Flags (- = Error, 0 = OK, + = Running)
    };
    // User-defined symbols for ternary values
    symbols: Record<string, Trit[]>;
    // Explicit Ternary Bus History
    bus: {
        lines: Trit[]; // Current state of lines
        history: { tick: number; lines: Trit[] }[];
    };
  };
  memory: {
    totalFrames: number;
    frames: MemoryPage[];
  };
  fs: {
    rootId: string;
    files: Record<string, File>;
    currentDirId: string;
  };
  processes: Process[];
  symbols: Record<string, Trit[]>; // User-defined symbols/variables
  // POST-0Z: Quantum particles including return nodes
  particles?: Array<{
    id: number;
    spin: number;
    entangledWithId?: number;
    type?: 'process' | 'return_node';
  }>;
  scheduler: {
    queue: number[]; 
    algorithm: 'RR' | 'FCFS';
    quantum: number;
  };
  logs: string[];
}

export type KernelAction = 
  | { type: 'TICK' }
  | { type: 'SWITCH_ARCH'; arch: 'BINARY' | 'TERNARY' }
  | { type: 'FORK'; name: string; priority?: number }
  | { type: 'KILL'; pid: number }
  | { type: 'EXEC'; pid: number; ticks: number } 
  | { type: 'MEM_ALLOC'; pid: number; pages: number }
  | { type: 'MEM_FREE'; pid: number }
  | { type: 'FS_MKFILE'; name: string; content?: string }
  | { type: 'FS_MKDIR'; name: string }
  | { type: 'FS_RM'; name: string }
  | { type: 'RESET' }
  | { type: 'LOAD_SCENARIO'; scenario: 'BOOT' | 'HIGH_LOAD' | 'FRAGMENTED' | 'TERNARY_DEMO' }
  // Persistence
  | { type: 'PERSIST_SAVE' }
  | { type: 'PERSIST_LOAD' }
  // Ternary Commands
  | { type: 'TRIT_SET_REG'; reg: 'A' | 'B'; value: number | string } 
  | { type: 'TRIT_OP'; op: 'NOT' | 'AND' | 'OR' | 'SUM' | 'MUL' | 'CMP' } 
  | { type: 'TRIT_LOG_TRUTH'; op: 'AND' | 'OR' | 'SUM' | 'MUL' | 'CMP' }
  | { type: 'SYM_ADD'; name: string; value: number }
  | { type: 'SYM_LIST' }
  | { type: 'SYM_SHOW'; name: string }
  | { type: 'GATE_EXEC'; gate: string; args: string[] }
  | { type: 'LOG_REGS' }
  // Quantum / Advanced Ternary
  | { type: 'QUANTUM_ALLOC'; pid: number; polarity: Trit; blocks: number }
  | { type: 'QUANTUM_MEASURE'; pid: number }
  | { type: 'QUANTUM_ENTANGLE'; pid1: number; pid2: number }
  | { type: 'STL_TEST_START' }
  | { type: 'API_RESPONSE'; data: { reply: string; glitch?: boolean; quantumState?: any; state?: any; euler_event?: string; flash_annihilation?: boolean } }
  | { type: 'SWITCH_BASE'; mode: BaseMode }  // La Base es la Llave
  | { type: 'CHECK_ALIGNMENT' }  // Kha0z Protocol: check for annihilation events
  | { type: 'FLASH_ANNIHILATION' }  // Kha0z Protocol: trigger visual flash from backend
  | { type: 'ADD_LOG'; message: string }  // Loop kernel: echo de fases en el terminal
