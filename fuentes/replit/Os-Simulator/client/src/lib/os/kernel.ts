// client/src/lib/os/kernel.ts
// Kha0z Protocol Implementation
import { KernelState, KernelAction, Process, MemoryPage, File } from './types';
import { TritOps, decimalToTrits, formatTrit, formatTryte, Trit } from './ternary';

const TOTAL_MEMORY_FRAMES = 64;
const QUANTUM = 4; // Ticks for RR

// Kha0z Protocol: Health Metric Constants
const HEALTH_THRESHOLD_HIGH = 5;
const HEALTH_THRESHOLD_LOW = -5;

// Auto-balance recommendation based on health counter
// Health is a simple counter: +1 for fork, -1 for kill
// Objective: maintain Health ≈ 0 (equilibrium)
function getHealthRecommendation(health: number): string {
  if (health > HEALTH_THRESHOLD_HIGH) return 'INVOKE_CLEANUP';
  if (health < HEALTH_THRESHOLD_LOW) return 'ALLOW_SPAWN';
  return 'EQUILIBRIUM';
}

const COLORS = [
  '#ef4444', // red
  '#f97316', // orange
  '#eab308', // yellow
  '#22c55e', // green
  '#06b6d4', // cyan
  '#3b82f6', // blue
  '#a855f7', // purple
  '#ec4899', // pink
];

const INITIAL_FS: Record<string, File> = {
  'root': { id: 'root', name: '/', type: 'DIR', parentId: null, content: '', size: 0 },
  'home': { id: 'home', name: 'home', type: 'DIR', parentId: 'root', content: '', size: 0 },
  'user': { id: 'user', name: 'user', type: 'DIR', parentId: 'home', content: '', size: 0 },
  'readme': { id: 'readme', name: 'readme.txt', type: 'FILE', parentId: 'user', content: 'Welcome to OS Sim v1.0\nType "help" to see commands.', size: 45 },
};

const createProcess = (id: number, name: string, priority: number = 5): Process => ({
  id,
  name,
  state: 'READY',
  priority,
  cpuTime: 0,
  memoryUsage: 0,
  pc: 0,
  color: COLORS[id % COLORS.length],
});

// Kha0z Protocol: Alignment & Annihilation Mechanics
// Check if adjacent cells have +1 and -1 without 0 buffer -> triggers annihilation
function checkAlignment(memory: MemoryPage[], cols: number = 8): { annihilations: [number, number][], flashCount: number } {
  const annihilations: [number, number][] = [];
  const rows = Math.ceil(memory.length / cols);
  
  for (let i = 0; i < memory.length; i++) {
    const frame = memory[i];
    if (!frame.trits || !frame.polarity) continue;
    
    const row = Math.floor(i / cols);
    const col = i % cols;
    
    // Check right neighbor
    if (col < cols - 1) {
      const rightIdx = i + 1;
      const right = memory[rightIdx];
      if (right.trits && right.polarity !== undefined) {
        // Annihilation: +1 and -1 adjacent without 0 buffer
        if ((frame.polarity === 1 && right.polarity === -1) || 
            (frame.polarity === -1 && right.polarity === 1)) {
          annihilations.push([i, rightIdx]);
        }
      }
    }
    
    // Check bottom neighbor
    if (row < rows - 1) {
      const bottomIdx = i + cols;
      if (bottomIdx < memory.length) {
        const bottom = memory[bottomIdx];
        if (bottom.trits && bottom.polarity !== undefined) {
          if ((frame.polarity === 1 && bottom.polarity === -1) || 
              (frame.polarity === -1 && bottom.polarity === 1)) {
            annihilations.push([i, bottomIdx]);
          }
        }
      }
    }
  }
  
  return { annihilations, flashCount: annihilations.length };
}

export const initialKernelState: KernelState = {
  architecture: 'BINARY',
  tick: 0,
  health: 0,  // Kha0z Protocol: equilibrium state
  eulerFlux: 0.5,  // Protocolo Euler: inicial en equilibrio
  eulerIntensity: 0,
  eulerEvent: undefined,
  eulerTide: 0,  // Marea de Euler: e^(iπ) + 1 - (n*x) = 0
  systemRadius: 1,  // Nivel Cuántico
  scaleLevel: 'CUÁNTICO',
  baseMode: 'DECIMAL',  // La Base es la Llave: DECIMAL (denso) por defecto
  baseN: 10,  // Valor numérico de la base
  cpu: {
    runningProcessId: null,
    history: [],
    registers: {
        A: [0, 0, 0],
        B: [0, 0, 0],
        S: [0]
    },
    symbols: {},
    bus: {
        lines: [0, 0, 0, 0],
        history: []
    }
  },
  memory: {
    totalFrames: TOTAL_MEMORY_FRAMES,
    frames: Array.from({ length: TOTAL_MEMORY_FRAMES }, (_, i) => ({
      id: i,
      processId: null,
      content: '00',
      trits: [0, 0, 0] as Trit[]
    })),
  },
  fs: {
    rootId: 'root',
    files: INITIAL_FS,
    currentDirId: 'user', // Start in /home/user
  },
  processes: [
    createProcess(0, 'init', 10), // The init process
  ],
  symbols: {},
  scheduler: {
    queue: [0],
    algorithm: 'RR',
    quantum: QUANTUM,
  },
  logs: ['[KERNEL] System booted successfully.', 'Type "help" for commands.'],
};

export function kernelReducer(state: KernelState, action: KernelAction): KernelState {
  const newState = { ...state }; // Shallow copy
  newState.processes = [...state.processes]; // Copy processes array
  newState.memory = { ...state.memory, frames: [...state.memory.frames] }; // Copy memory frames
  newState.fs = { ...state.fs, files: { ...state.fs.files } }; // Copy FS
  newState.scheduler = { ...state.scheduler, queue: [...state.scheduler.queue] }; // Copy queue
  newState.cpu = { ...state.cpu, registers: { ...state.cpu.registers } }; // Copy CPU
  newState.symbols = { ...state.symbols };

  const log = (msg: string) => {
    newState.logs = [`[${newState.tick}] ${msg}`, ...newState.logs].slice(0, 100);
  };

  switch (action.type) {
    case 'ADD_LOG': {
      log(action.message);
      return newState;
    }
    case 'API_RESPONSE': {
        // Handle backend API response
        if (action.data.reply) {
            log(action.data.reply);
        }
        // Update state from backend if provided
        if (action.data.state) {
            newState.tick = action.data.state.tick || state.tick;
        }
        // Protocolo Euler: Actualizar flux y evento
        if (action.data.quantumState?.euler_flux !== undefined) {
            newState.eulerFlux = action.data.quantumState.euler_flux;
        }
        if (action.data.quantumState?.euler_intensity !== undefined) {
            newState.eulerIntensity = action.data.quantumState.euler_intensity;
        }
        if (action.data.euler_event) {
            newState.eulerEvent = action.data.euler_event as 'SPARK' | 'DECAY' | 'RESONANCE';
        } else {
            newState.eulerEvent = undefined;
        }
        // Scaling Fractal: Actualizar radio y nivel
        if (action.data.quantumState?.system_radius !== undefined) {
            newState.systemRadius = action.data.quantumState.system_radius;
        }
        if (action.data.quantumState?.scale_level) {
            newState.scaleLevel = action.data.quantumState.scale_level;
        }
        // Actualizar memory size si cambió
        if (action.data.quantumState?.memory_size !== undefined) {
            newState.memory.totalFrames = action.data.quantumState.memory_size;
        }
        // Actualizar health desde backend
        if (action.data.quantumState?.health !== undefined) {
            newState.health = action.data.quantumState.health;
        }
        // La Base es la Llave: Actualizar desde backend
        if (action.data.quantumState?.base_mode) {
            newState.baseMode = action.data.quantumState.base_mode as 'BINARY' | 'TERNARY' | 'DECIMAL' | 'SECRET';
            if (action.data.quantumState.base_mode === 'BINARY') newState.baseN = 2;
            else if (action.data.quantumState.base_mode === 'TERNARY') newState.baseN = 3;
            else if (action.data.quantumState.base_mode === 'DECIMAL') newState.baseN = 10;
            else if (action.data.quantumState.base_mode === 'SECRET') newState.baseN = 11;
        }
        if (action.data.quantumState?.base_n !== undefined) {
            newState.baseN = action.data.quantumState.base_n;
        }
        if (action.data.quantumState?.euler_tide !== undefined) {
            newState.eulerTide = action.data.quantumState.euler_tide;
        }
        // === FÍSICA DE FUGA: PHANTOM MODE ===
        // Marcar bloques PHANTOM como invisibles
        if (action.data.quantumState?.phantom_process !== undefined) {
            const phantomStart = action.data.quantumState.phantom_start ?? -1;
            const phantomBlocks = action.data.quantumState.phantom_blocks ?? 0;
            if (phantomStart >= 0 && phantomBlocks > 0) {
                for (let i = phantomStart; i < phantomStart + phantomBlocks && i < newState.memory.frames.length; i++) {
                    newState.memory.frames[i] = {
                        ...newState.memory.frames[i],
                        isPhantom: true,
                        processId: action.data.quantumState.phantom_process
                    };
                }
            }
        }
        // Sincronizar PHANTOM desde memory_map_phantom del backend
        if (action.data.quantumState?.memory_map_phantom) {
            const phantomMap = action.data.quantumState.memory_map_phantom;
            for (const item of phantomMap) {
                if (item.isPhantom && item.index < newState.memory.frames.length) {
                    newState.memory.frames[item.index] = {
                        ...newState.memory.frames[item.index],
                        isPhantom: true
                    };
                }
            }
        }
        return newState;
    }
    case 'PERSIST_SAVE': {
        try {
            localStorage.setItem('os_sim_state', JSON.stringify(state));
            log('System: State saved to localStorage.');
        } catch (e) {
            log('System: Error saving state.');
        }
        return newState;
    }

    case 'PERSIST_LOAD': {
        try {
            const saved = localStorage.getItem('os_sim_state');
            if (saved) {
                const loadedState = JSON.parse(saved);
                // Simple validation/migration could go here
                log('System: State loaded from localStorage.');
                return { ...loadedState, logs: ['[SYSTEM] State Restored.', ...loadedState.logs] };
            } else {
                log('System: No saved state found.');
            }
        } catch (e) {
            log('System: Error loading state.');
        }
        return newState;
    }

    case 'SWITCH_ARCH': {
      newState.architecture = action.arch;
      log(`System: Switched architecture to ${action.arch}`);
      if (action.arch === 'TERNARY') {
          log('System: Balanced Ternary Logic Enabled (-1, 0, +1)');
          log('System: 3-Trit Bus Online');
      }
      return newState;
    }

    case 'TICK': {
      newState.tick++;
      
      // La Base es la Llave: Calcular Marea de Euler con base activa
      const eulerBase = Math.sin(newState.tick * Math.PI / Math.E);
      newState.eulerTide = eulerBase * newState.baseN;
      
      // Kha0z Protocol: Health is maintained as counter, not recalculated
      // (fork adds +1, kill subtracts -1)

      // Bus Simulation (Echo registers to bus lines for visual)
      if (newState.architecture === 'TERNARY') {
          // Lines 0-2: Register A content copy
          // Line 3: Status
          newState.cpu.bus.lines = [
              ...newState.cpu.registers.A, 
              newState.cpu.registers.S[0] || 0
          ];
          newState.cpu.bus.history.push({ 
              tick: newState.tick, 
              lines: [...newState.cpu.bus.lines] 
          });
          if (newState.cpu.bus.history.length > 20) newState.cpu.bus.history.shift();
      }

      // Ternary Mode: Randomize registers slightly to simulate noise/activity
      if (newState.architecture === 'TERNARY' && Math.random() > 0.7) {
         newState.cpu.registers.S = [Math.random() > 0.5 ? 1 : 0] as Trit[];
      }

      // Scheduler Logic (Round Robin)
      let runningPid = newState.cpu.runningProcessId;
      
      // If no process running, or current process terminated/blocked
      if (runningPid === null || !newState.processes.find(p => p.id === runningPid)) {
        if (newState.scheduler.queue.length > 0) {
          runningPid = newState.scheduler.queue.shift()!;
          const proc = newState.processes.find(p => p.id === runningPid);
          if (proc) {
            proc.state = 'RUNNING';
            newState.cpu.runningProcessId = runningPid;
            log(`Scheduler: Context switch to Process ${proc.id} (${proc.name})`);
          }
        }
      } else {
        // Check Quantum
        const currentProc = newState.processes.find(p => p.id === runningPid);
        if (currentProc) {
          // If running, increment stats
          if (currentProc.state === 'RUNNING') {
             currentProc.cpuTime++;
             currentProc.pc++;
             
             // Simple quantum check
             if (currentProc.cpuTime % newState.scheduler.quantum === 0 && newState.scheduler.queue.length > 0) {
               currentProc.state = 'READY';
               newState.scheduler.queue.push(currentProc.id);
               
               // Pick next
               const nextPid = newState.scheduler.queue.shift()!;
               const nextProc = newState.processes.find(p => p.id === nextPid);
               if (nextProc) {
                 nextProc.state = 'RUNNING';
                 newState.cpu.runningProcessId = nextPid;
                 log(`Scheduler: Time slice expired. Switch ${currentProc.id} -> ${nextPid}`);
               }
             }
          }
        } else {
           // Process disappeared?
           newState.cpu.runningProcessId = null;
        }
      }
      
      newState.cpu.history.push({ tick: newState.tick, processId: newState.cpu.runningProcessId });
      if (newState.cpu.history.length > 50) newState.cpu.history.shift();
      
      return newState;
    }

    case 'FORK': {
      // Kha0z Protocol: Check health counter before allowing spawn
      const recommendation = getHealthRecommendation(newState.health);
      
      if (recommendation === 'INVOKE_CLEANUP') {
        // AUTOBALANCE: Deny spawn when system is overloaded, force cleanup
        newState.health -= 1;  // Cleanup instead of fork
        log(`[AUTOBALANCE] Fork denied - system overloaded. Cleanup forced. [Health=${newState.health}]`);
        return newState;
      }
      
      const newPid = Math.max(...newState.processes.map(p => p.id), 0) + 1;
      const newProc = createProcess(newPid, action.name, action.priority);
      newState.processes.push(newProc);
      newState.scheduler.queue.push(newPid);
      
      // Update health counter: +1 for fork
      newState.health += 1;
      
      log(`Process Control: Forked new process ${newPid} (${action.name}) [Health=${newState.health}]`);
      return newState;
    }

    case 'KILL': {
      const procIndex = newState.processes.findIndex(p => p.id === action.pid);
      if (procIndex !== -1) {
        const proc = newState.processes[procIndex];
        
        // Kha0z Protocol: Check health counter before allowing kill
        const recommendation = getHealthRecommendation(newState.health);
        
        if (recommendation === 'ALLOW_SPAWN') {
          // AUTOBALANCE: Deny kill when system is inhibited
          log(`[AUTOBALANCE] Kill denied - system inhibited [Health=${newState.health}]`);
          return newState;
        }
        
        proc.state = 'TERMINATED';
        
        // Free memory
        newState.memory.frames = newState.memory.frames.map(frame => 
          frame.processId === action.pid ? { ...frame, processId: null, content: '00' } : frame
        );
        
        // Remove from scheduler
        newState.scheduler.queue = newState.scheduler.queue.filter(pid => pid !== action.pid);
        
        if (newState.cpu.runningProcessId === action.pid) {
          newState.cpu.runningProcessId = null;
        }
        
        // Remove from process list (simulate cleanup)
        newState.processes = newState.processes.filter(p => p.id !== action.pid);
        
        // Update health counter: -1 for kill
        newState.health -= 1;

        log(`Process Control: Killed process ${action.pid} (${proc.name}) [Health=${newState.health}]`);
      } else {
        log(`Error: Process ${action.pid} not found`);
      }
      return newState;
    }

    case 'MEM_ALLOC': {
      const proc = newState.processes.find(p => p.id === action.pid);
      if (!proc) return state;

      let pagesNeeded = action.pages;
      let pagesAllocated = 0;

      for (let i = 0; i < newState.memory.frames.length; i++) {
        if (pagesNeeded === 0) break;
        if (newState.memory.frames[i].processId === null) {
          newState.memory.frames[i].processId = action.pid;
          
          if (newState.architecture === 'TERNARY') {
             // Random trits for data
             newState.memory.frames[i].trits = [
                 Math.random() > 0.6 ? 1 : (Math.random() > 0.5 ? -1 : 0),
                 Math.random() > 0.6 ? 1 : (Math.random() > 0.5 ? -1 : 0),
                 Math.random() > 0.6 ? 1 : (Math.random() > 0.5 ? -1 : 0)
             ] as Trit[];
             // Represent as ternary string for content
             newState.memory.frames[i].content = formatTryte(newState.memory.frames[i].trits!);
          } else {
             newState.memory.frames[i].content = Math.floor(Math.random() * 255).toString(16).padStart(2, '0').toUpperCase();
          }
          
          pagesNeeded--;
          pagesAllocated++;
        }
      }

      if (pagesAllocated > 0) {
        proc.memoryUsage += pagesAllocated;
        log(`Memory: Allocated ${pagesAllocated} pages to Process ${action.pid}`);
      } else {
        log(`Memory: Allocation failed for Process ${action.pid} (OOM)`);
      }
      return newState;
    }

    case 'MEM_FREE': {
       // Typically handled by KILL, but explicit free
       const proc = newState.processes.find(p => p.id === action.pid);
       if (!proc) return state;
       
       let freed = 0;
       newState.memory.frames = newState.memory.frames.map(frame => {
         if (frame.processId === action.pid) {
           freed++;
           return { ...frame, processId: null, content: '00', trits: [0,0,0] as Trit[] };
         }
         return frame;
       });
       
       proc.memoryUsage = 0;
       log(`Memory: Freed ${freed} pages from Process ${action.pid}`);
       return newState;
    }

    // ... FS ACTIONS ...
    case 'FS_MKFILE': {
       const id = Math.random().toString(36).substring(7);
       newState.fs.files[id] = {
         id,
         name: action.name,
         type: 'FILE',
         parentId: newState.fs.currentDirId,
         content: action.content || '',
         size: (action.content || '').length
       };
       log(`FileSystem: Created file ${action.name}`);
       return newState;
    }
    
    case 'FS_MKDIR': {
       const id = Math.random().toString(36).substring(7);
       newState.fs.files[id] = {
         id,
         name: action.name,
         type: 'DIR',
         parentId: newState.fs.currentDirId,
         content: '',
         size: 0
       };
       log(`FileSystem: Created directory ${action.name}`);
       return newState;
    }

    case 'FS_RM': {
       // Find file in current dir
       const fileId = Object.values(newState.fs.files).find(
         f => f.parentId === newState.fs.currentDirId && f.name === action.name
       )?.id;
       
       if (fileId) {
         delete newState.fs.files[fileId];
         log(`FileSystem: Removed ${action.name}`);
       } else {
         log(`FileSystem: Error - ${action.name} not found`);
       }
       return newState;
    }

    case 'RESET':
      return initialKernelState;

    case 'SWITCH_BASE': {
      // La Base es la Llave: Cambiar contexto de interpretación
      const newMode = action.mode;
      let newBaseN = 10;
      if (newMode === 'BINARY') newBaseN = 2;
      else if (newMode === 'TERNARY') newBaseN = 3;
      else if (newMode === 'DECIMAL') newBaseN = 10;
      else if (newMode === 'SECRET') newBaseN = 11;
      
      newState.baseMode = newMode;
      newState.baseN = newBaseN;
      
      // Recalcular eulerTide con la nueva base
      const eulerBase = Math.sin(newState.tick * Math.PI / Math.E);
      newState.eulerTide = eulerBase * newBaseN;
      
      log(`[BASIS KEY] Modo cambiado a ${newMode} (n=${newBaseN}). Recalculando realidad...`);
      return newState;
    }


    case 'LOAD_SCENARIO':
      // Simplified scenario loader
      if (action.scenario === 'HIGH_LOAD') {
        const s = { ...initialKernelState, architecture: newState.architecture }; // preserve arch
        // Create 10 processes
        for(let i=0; i<10; i++) {
          s.processes.push(createProcess(i+1, `job_${i}`, 5));
          s.scheduler.queue.push(i+1);
        }
        return s;
      }
      if (action.scenario === 'TERNARY_DEMO') {
          const s = { ...initialKernelState, architecture: 'TERNARY' as const };
          // Initialize quantum state for init process
          s.processes[0].quantum = { spin: 0, coherence: 100 };
          s.logs.push('[SCENARIO] Ternary/Quantum Demo Loaded.');
          s.logs.push('Try "alloc <pid> <+/-> <N>" or "gate AND".');
          return s;
      }
      return state;

    case 'QUANTUM_ALLOC': {
        const proc = newState.processes.find(p => p.id === action.pid);
        if (!proc) { log(`Error: PID ${action.pid} not found`); return state; }
        
        let pagesNeeded = action.blocks;
        let allocated = 0;
        
        // Fill memory with specific polarity
        for (let i = 0; i < newState.memory.frames.length; i++) {
          if (pagesNeeded === 0) break;
          if (newState.memory.frames[i].processId === null) {
            newState.memory.frames[i].processId = action.pid;
            newState.memory.frames[i].polarity = action.polarity; // Set dominant polarity
            
            // Fill trits based on polarity (mostly +1 if +, mostly -1 if -, mixed if 0)
            const fill: Trit[] = [0,0,0];
            if (action.polarity === 1) fill.fill(1);
            else if (action.polarity === -1) fill.fill(-1);
            else fill.fill(0);
            
            newState.memory.frames[i].trits = fill;
            newState.memory.frames[i].content = formatTryte(fill);
            
            pagesNeeded--;
            allocated++;
          }
        }
        log(`Mem: Allocated ${allocated} blocks with spin ${formatTrit(action.polarity)} to PID ${action.pid}`);
        return newState;
    }

    case 'STL_TEST_START': {
        // Guided test sequence
        log('--- STARTING STL TEST PROTOCOL ---');
        // 1. Fork processes with different spins
        newState.processes.push({ ...createProcess(1, 'Alpha', 8), quantum: { spin: 1, coherence: 90 } });
        newState.scheduler.queue.push(1);
        log('Forked Alpha [Spin +]');
        
        newState.processes.push({ ...createProcess(2, 'Beta', 8), quantum: { spin: -1, coherence: 85 } });
        newState.scheduler.queue.push(2);
        log('Forked Beta [Spin -]');
        
        // 2. Inject specific memory patterns
        // (Simulated via self-dispatch of ALLOC in a real async system, here we just mute state)
        // Let's just log instructions for user or auto-do it? 
        // We'll modify state directly for the "test".
        
        // 3. Set registers to create entropy
        newState.cpu.registers.S = [-1]; // Force error state for shadow channel
        log('Injected S=-1 (Entropy Shadow)');
        
        return newState;
    }

    // --- TERNARY OPERATIONS ---
    case 'TRIT_SET_REG': {
        if (state.architecture !== 'TERNARY') {
            log('Error: Ternary commands require TERNARY architecture.');
            return state;
        }
        
        let val = 0;
        if (typeof action.value === 'string') {
            // Resolve symbol
            const sym = newState.cpu.symbols[action.value];
            if (sym) {
                if (action.reg === 'A') newState.cpu.registers.A = [...sym];
                if (action.reg === 'B') newState.cpu.registers.B = [...sym];
                log(`ALU: Set Reg ${action.reg} to symbol '${action.value}' (${formatTryte(sym)})`);
                return newState;
            } else {
                log(`Error: Symbol '${action.value}' not found.`);
                return state;
            }
        } else {
            val = action.value;
        }

        const trits = decimalToTrits(val);
        if (action.reg === 'A') newState.cpu.registers.A = trits;
        if (action.reg === 'B') newState.cpu.registers.B = trits;
        log(`ALU: Set Reg ${action.reg} to ${formatTryte(trits)} (${val})`);
        return newState;
    }

    case 'TRIT_OP': {
        if (state.architecture !== 'TERNARY') {
            log('Error: Ternary commands require TERNARY architecture.');
            return state;
        }
        const { A, B } = newState.cpu.registers;
        let result: Trit[] = [0, 0, 0];

        // Perform bitwise (tritwise) operation on 3 trits
        for (let i = 0; i < 3; i++) {
            const a = A[i] || 0;
            const b = B[i] || 0;
            if (action.op === 'NOT') result[i] = TritOps.NOT(a);
            if (action.op === 'AND') result[i] = TritOps.AND(a, b);
            if (action.op === 'OR') result[i] = TritOps.OR(a, b);
            if (action.op === 'SUM') result[i] = TritOps.SUM(a, b);
            if (action.op === 'MUL') result[i] = TritOps.MUL(a, b);
            if (action.op === 'CMP') result[i] = TritOps.CMP(a, b);
        }
        
        newState.cpu.registers.A = result; // Store result in A
        // Bus update happens on tick, but immediate visual update nice too
        newState.cpu.bus.lines = [...result, newState.cpu.registers.S[0] || 0];

        log(`ALU: ${action.op} -> ${formatTryte(result)}`);
        return newState;
    }

    case 'TRIT_LOG_TRUTH': {
        log(`--- Truth Table: ${action.op} ---`);
        const domain: Trit[] = [1, 0, -1];
        log(` A  B | Out`);
        log(`---------`);
        for(const a of domain) {
            for(const b of domain) {
                let res: Trit = 0;
                if (action.op === 'AND') res = TritOps.AND(a, b);
                if (action.op === 'OR') res = TritOps.OR(a, b);
                if (action.op === 'SUM') res = TritOps.SUM(a, b);
                if (action.op === 'MUL') res = TritOps.MUL(a, b);
                if (action.op === 'CMP') res = TritOps.CMP(a, b);
                
                log(` ${formatTrit(a)}  ${formatTrit(b)} |  ${formatTrit(res)}`);
            }
        }
        return newState;
    }

    case 'SYM_ADD': {
        if (state.architecture !== 'TERNARY') {
             log('Error: Symbols require TERNARY architecture.');
             return state;
        }
        const trits = decimalToTrits(action.value);
        newState.cpu.symbols[action.name] = trits;
        log(`Sym: Added ${action.name} = ${formatTryte(trits)} (${action.value})`);
        return newState;
    }

    case 'SYM_LIST': {
        if (state.architecture !== 'TERNARY') {
             log('Error: Symbols require TERNARY architecture.');
             return state;
        }
        const keys = Object.keys(newState.cpu.symbols);
        if (keys.length === 0) {
            log('Sym: No symbols defined.');
        } else {
            log('--- Symbols ---');
            keys.forEach(k => {
                log(`${k}: ${formatTryte(newState.cpu.symbols[k])}`);
            });
        }
        return newState;
    }

    case 'LOG_REGS': {
        if (state.architecture === 'TERNARY') {
             log(`REGS [Ternary]`);
             log(`A: ${formatTryte(newState.cpu.registers.A)}`);
             log(`B: ${formatTryte(newState.cpu.registers.B)}`);
             log(`S: ${formatTryte(newState.cpu.registers.S)}`);
        } else {
             log(`REGS [Binary]`);
             // Fake binary reg display
             log(`AX: 0000  BX: 0000`);
        }
        return newState;
    }

    case 'CHECK_ALIGNMENT': {
        // Kha0z Protocol: Detect and execute annihilation events
        if (state.architecture !== 'TERNARY') return state;
        
        const { annihilations, flashCount } = checkAlignment(newState.memory.frames);
        
        if (annihilations.length > 0) {
          // Execute annihilations: both cells return to Kha0z (0)
          annihilations.forEach(([idx1, idx2]) => {
            // Return to Kha0z state
            newState.memory.frames[idx1].polarity = 0;
            newState.memory.frames[idx1].trits = [0, 0, 0];
            newState.memory.frames[idx1].content = '◯◯◯';
            
            newState.memory.frames[idx2].polarity = 0;
            newState.memory.frames[idx2].trits = [0, 0, 0];
            newState.memory.frames[idx2].content = '◯◯◯';
          });
          
          log(`[KHA0Z] Aniquilación: ${flashCount} pares Orden+Sombra → Kha0z (flash!)`);
          
          // Trigger visual flash effect via CSS variable
          if (typeof document !== 'undefined') {
            document.documentElement.style.setProperty('--flash-intensity', '1');
            setTimeout(() => {
              document.documentElement.style.setProperty('--flash-intensity', '0');
            }, 200);
          }
        }
        
        return newState;
    }
    
    case 'FLASH_ANNIHILATION': {
        // Kha0z Protocol: Trigger visual flash from backend annihilation event
        log(`[KHA0Z] Aniquilación detectada por backend → flash blanco!`);
        
        // Trigger visual flash effect via CSS variable
        if (typeof document !== 'undefined') {
          document.documentElement.style.setProperty('--flash-intensity', '1');
          setTimeout(() => {
            document.documentElement.style.setProperty('--flash-intensity', '0');
          }, 200);
        }
        
        return newState;
    }

    default:
      return state;
  }
}
