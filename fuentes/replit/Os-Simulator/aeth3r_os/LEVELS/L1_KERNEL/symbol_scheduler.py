"""
L1: CAPA KERNEL - Scheduler de Símbolos
═══════════════════════════════════════

El corazón que late en tres tiempos.
Scheduler ternario para procesos simbólicos.
"""

import time
import heapq
from enum import IntEnum
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass, field

class TernaryState(IntEnum):
    CAOS = 0
    VECTOR = 1
    ORDEN = 2

class ProcessState(IntEnum):
    DORMANT = 0
    READY = 1
    RUNNING = 2
    BLOCKED = 3
    DREAMING = 4
    DEAD = 5

class Syscall(IntEnum):
    SYS_NOP = 0x00
    SYS_SPAWN = 0x01
    SYS_KILL = 0x02
    SYS_READ = 0x03
    SYS_WRITE = 0x04
    SYS_DREAM = 0x05
    SYS_WAKE = 0x06
    SYS_DIE = 0x07

@dataclass(order=True)
class SymbolicProcess:
    priority: int
    pid: int = field(compare=False)
    name: str = field(compare=False)
    state: ProcessState = field(compare=False, default=ProcessState.DORMANT)
    ternary_affinity: TernaryState = field(compare=False, default=TernaryState.ORDEN)
    energy: float = field(compare=False, default=1.0)
    unicode_symbol: int = field(compare=False, default=0xE000)
    created_at: float = field(compare=False, default_factory=time.time)
    
    def tick(self) -> float:
        self.energy = max(0, self.energy - 0.01)
        return self.energy

class SymbolScheduler:
    """
    Scheduler de Procesos Simbólicos con Lógica Ternaria
    
    Prioridad basada en estado ternario:
    - ORDEN (+): Procesos estructurales, alta prioridad
    - VECTOR (→): Procesos de transformación, media prioridad  
    - CAOS (0): Procesos creativos, baja prioridad pero persistentes
    """
    
    MAX_PROCESSES = 256
    QUANTUM_TICKS = 3
    
    def __init__(self):
        self.processes: Dict[int, SymbolicProcess] = {}
        self.ready_queue: List[SymbolicProcess] = []
        self.blocked_queue: List[SymbolicProcess] = []
        self.current_process: Optional[SymbolicProcess] = None
        self._next_pid = 1
        self._tick_count = 0
        self._current_ternary_phase = TernaryState.ORDEN
        
        self.syscall_handlers: Dict[Syscall, Callable] = {
            Syscall.SYS_NOP: self._sys_nop,
            Syscall.SYS_SPAWN: self._sys_spawn,
            Syscall.SYS_KILL: self._sys_kill,
            Syscall.SYS_READ: self._sys_read,
            Syscall.SYS_WRITE: self._sys_write,
            Syscall.SYS_DREAM: self._sys_dream,
            Syscall.SYS_WAKE: self._sys_wake,
            Syscall.SYS_DIE: self._sys_die,
        }
    
    def spawn(self, name: str, priority: int = 5, 
              affinity: TernaryState = TernaryState.ORDEN,
              symbol: int = 0xE000) -> int:
        """Crear nuevo proceso simbólico"""
        if len(self.processes) >= self.MAX_PROCESSES:
            return -1
        
        pid = self._next_pid
        self._next_pid += 1
        
        ternary_priority = self._calculate_ternary_priority(priority, affinity)
        
        process = SymbolicProcess(
            priority=ternary_priority,
            pid=pid,
            name=name,
            state=ProcessState.READY,
            ternary_affinity=affinity,
            unicode_symbol=symbol
        )
        
        self.processes[pid] = process
        heapq.heappush(self.ready_queue, process)
        
        return pid
    
    def _calculate_ternary_priority(self, base: int, affinity: TernaryState) -> int:
        phase_bonus = 0
        if affinity == self._current_ternary_phase:
            phase_bonus = -2
        
        affinity_modifier = {
            TernaryState.ORDEN: -1,
            TernaryState.VECTOR: 0,
            TernaryState.CAOS: 1,
        }
        
        return max(0, base + affinity_modifier[affinity] + phase_bonus)
    
    def tick(self) -> Dict:
        """Ejecutar un tick del scheduler"""
        self._tick_count += 1
        
        if self._tick_count % self.QUANTUM_TICKS == 0:
            self._rotate_ternary_phase()
        
        if self.current_process:
            self.current_process.tick()
            if self.current_process.energy <= 0:
                self._preempt_current()
        
        if not self.current_process and self.ready_queue:
            self.current_process = heapq.heappop(self.ready_queue)
            self.current_process.state = ProcessState.RUNNING
        
        return self.get_state()
    
    def _rotate_ternary_phase(self):
        phases = [TernaryState.ORDEN, TernaryState.VECTOR, TernaryState.CAOS]
        current_idx = phases.index(self._current_ternary_phase)
        self._current_ternary_phase = phases[(current_idx + 1) % 3]
        
        self._recalculate_priorities()
    
    def _recalculate_priorities(self):
        new_queue = []
        while self.ready_queue:
            proc = heapq.heappop(self.ready_queue)
            proc.priority = self._calculate_ternary_priority(
                proc.priority, proc.ternary_affinity
            )
            new_queue.append(proc)
        
        self.ready_queue = new_queue
        heapq.heapify(self.ready_queue)
    
    def _preempt_current(self):
        if self.current_process:
            self.current_process.state = ProcessState.READY
            self.current_process.energy = 1.0
            heapq.heappush(self.ready_queue, self.current_process)
            self.current_process = None
    
    def syscall(self, call: Syscall, *args) -> Dict:
        handler = self.syscall_handlers.get(call)
        if handler:
            return handler(*args)
        return {"error": "Unknown syscall"}
    
    def _sys_nop(self) -> Dict:
        return {"status": "NOP"}
    
    def _sys_spawn(self, name: str, priority: int = 5) -> Dict:
        pid = self.spawn(name, priority)
        return {"pid": pid, "status": "SPAWNED" if pid > 0 else "FAILED"}
    
    def _sys_kill(self, pid: int) -> Dict:
        if pid in self.processes:
            self.processes[pid].state = ProcessState.DEAD
            del self.processes[pid]
            return {"pid": pid, "status": "KILLED"}
        return {"error": "Process not found"}
    
    def _sys_read(self, address: int) -> Dict:
        return {"address": address, "value": 0, "status": "READ"}
    
    def _sys_write(self, address: int, value: int) -> Dict:
        return {"address": address, "value": value, "status": "WRITTEN"}
    
    def _sys_dream(self, pid: int = None) -> Dict:
        target = self.processes.get(pid) if pid else self.current_process
        if target:
            target.state = ProcessState.DREAMING
            return {"pid": target.pid, "status": "DREAMING"}
        return {"error": "No process to dream"}
    
    def _sys_wake(self, pid: int) -> Dict:
        if pid in self.processes:
            proc = self.processes[pid]
            if proc.state == ProcessState.DREAMING:
                proc.state = ProcessState.READY
                heapq.heappush(self.ready_queue, proc)
                return {"pid": pid, "status": "AWAKE"}
        return {"error": "Process not dreaming"}
    
    def _sys_die(self) -> Dict:
        if self.current_process:
            self.current_process.state = ProcessState.DEAD
            pid = self.current_process.pid
            del self.processes[pid]
            self.current_process = None
            return {"pid": pid, "status": "DEAD", "lazarus": True}
        return {"error": "No current process"}
    
    def get_state(self) -> Dict:
        return {
            "tick": self._tick_count,
            "ternary_phase": self._current_ternary_phase.name,
            "process_count": len(self.processes),
            "ready_count": len(self.ready_queue),
            "current": {
                "pid": self.current_process.pid if self.current_process else None,
                "name": self.current_process.name if self.current_process else None,
                "energy": self.current_process.energy if self.current_process else 0,
            },
            "processes": [
                {
                    "pid": p.pid,
                    "name": p.name,
                    "state": p.state.name,
                    "affinity": p.ternary_affinity.name,
                    "symbol": f"U+{p.unicode_symbol:04X}"
                }
                for p in self.processes.values()
            ]
        }


if __name__ == "__main__":
    scheduler = SymbolScheduler()
    
    scheduler.spawn("genesis", 3, TernaryState.CAOS, 0xE00E)
    scheduler.spawn("memory", 2, TernaryState.ORDEN, 0xE003)
    scheduler.spawn("bridge", 4, TernaryState.VECTOR, 0xE005)
    
    print("=== SYMBOL SCHEDULER TEST ===")
    for i in range(10):
        state = scheduler.tick()
        print(f"\nTick {state['tick']} | Phase: {state['ternary_phase']}")
        if state['current']['pid']:
            print(f"  Running: PID {state['current']['pid']} ({state['current']['name']})")
