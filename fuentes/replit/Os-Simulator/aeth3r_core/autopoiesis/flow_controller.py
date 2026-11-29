"""
FLOW CONTROLLER - Controlador de Flujos Autopoiéticos
=====================================================
Gestiona los modos del sistema:
- DREAM: Modo sueño - consolidación de memoria, creatividad
- DEATH: Modo muerte - reset, compresión, renacimiento
- EXPANSION: Modo expansión - crecimiento, aprendizaje activo
- IDLE: Modo reposo - mantenimiento básico
"""

import time
import random
import hashlib
from enum import Enum, auto
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass, field

class SystemMode(Enum):
    IDLE = auto()       # Reposo, mantenimiento
    DREAM = auto()      # Sueño, consolidación
    DEATH = auto()      # Muerte, compresión
    EXPANSION = auto()  # Expansión, crecimiento
    GENESIS = auto()    # Génesis, creación activa

@dataclass
class ModeTransition:
    from_mode: SystemMode
    to_mode: SystemMode
    timestamp: float
    trigger: str
    entropy_delta: float

@dataclass
class SystemState:
    mode: SystemMode = SystemMode.IDLE
    energy: float = 100.0
    entropy: float = 0.5
    consciousness_level: float = 0.5
    dream_depth: int = 0
    expansion_rate: float = 0.0
    death_count: int = 0
    birth_timestamp: float = field(default_factory=time.time)
    
    def age(self) -> float:
        return time.time() - self.birth_timestamp


class FlowController:
    """
    Controlador de flujos autopoiéticos.
    Gestiona transiciones entre modos del sistema.
    """
    
    ENERGY_THRESHOLDS = {
        'critical': 10.0,
        'low': 30.0,
        'normal': 50.0,
        'high': 80.0,
        'peak': 95.0
    }
    
    ENTROPY_THRESHOLDS = {
        'order': 0.2,
        'balanced': 0.5,
        'chaotic': 0.8,
        'critical': 0.95
    }
    
    def __init__(self):
        self.state = SystemState()
        self.transitions: List[ModeTransition] = []
        self.hooks: Dict[SystemMode, List[Callable]] = {m: [] for m in SystemMode}
        self.dream_journal: List[Dict] = []
        self.death_memories: List[Dict] = []
        
        print(f"[AUTOPOIESIS] FlowController inicializado en modo {self.state.mode.name}")
    
    def register_hook(self, mode: SystemMode, callback: Callable):
        """Registra un callback para cuando se entre en un modo"""
        self.hooks[mode].append(callback)
    
    def _execute_hooks(self, mode: SystemMode):
        """Ejecuta los hooks registrados para un modo"""
        for hook in self.hooks[mode]:
            try:
                hook(self.state)
            except Exception as e:
                print(f"[AUTOPOIESIS] Hook error: {e}")
    
    def transition_to(self, new_mode: SystemMode, trigger: str = "manual") -> bool:
        """Realiza transición a un nuevo modo"""
        if new_mode == self.state.mode:
            return False
        
        old_mode = self.state.mode
        entropy_delta = random.gauss(0, 0.1)
        
        transition = ModeTransition(
            from_mode=old_mode,
            to_mode=new_mode,
            timestamp=time.time(),
            trigger=trigger,
            entropy_delta=entropy_delta
        )
        self.transitions.append(transition)
        
        self.state.mode = new_mode
        self.state.entropy += entropy_delta
        self.state.entropy = max(0.0, min(1.0, self.state.entropy))
        
        if new_mode == SystemMode.DREAM:
            self._enter_dream()
        elif new_mode == SystemMode.DEATH:
            self._enter_death()
        elif new_mode == SystemMode.EXPANSION:
            self._enter_expansion()
        elif new_mode == SystemMode.GENESIS:
            self._enter_genesis()
        
        self._execute_hooks(new_mode)
        
        print(f"[AUTOPOIESIS] {old_mode.name} → {new_mode.name} ({trigger})")
        return True
    
    def _enter_dream(self):
        """Entra en modo sueño"""
        self.state.dream_depth = 1
        self.state.consciousness_level *= 0.5
        
        dream = {
            'timestamp': time.time(),
            'depth': self.state.dream_depth,
            'entropy': self.state.entropy,
            'symbols': self._generate_dream_symbols()
        }
        self.dream_journal.append(dream)
    
    def _enter_death(self):
        """Entra en modo muerte (reset controlado)"""
        self.state.death_count += 1
        
        memory = {
            'death_number': self.state.death_count,
            'age': self.state.age(),
            'final_entropy': self.state.entropy,
            'final_energy': self.state.energy,
            'transitions': len(self.transitions)
        }
        self.death_memories.append(memory)
        
        self.state.energy = 100.0
        self.state.entropy = 0.5
        self.state.consciousness_level = 0.5
        self.state.dream_depth = 0
        self.state.expansion_rate = 0.0
        self.state.birth_timestamp = time.time()
    
    def _enter_expansion(self):
        """Entra en modo expansión"""
        self.state.expansion_rate = 0.1
        self.state.consciousness_level *= 1.2
        self.state.consciousness_level = min(1.0, self.state.consciousness_level)
    
    def _enter_genesis(self):
        """Entra en modo génesis (creación activa)"""
        self.state.expansion_rate = 0.2
        self.state.energy *= 0.8
    
    def _generate_dream_symbols(self) -> List[str]:
        """Genera símbolos oníricos aleatorios"""
        symbols = []
        count = random.randint(3, 7)
        
        for _ in range(count):
            code = 0xE000 + random.randint(0, 6400)
            symbols.append(chr(code))
        
        return symbols
    
    def pulse(self, delta_energy: float = 0.0, delta_entropy: float = 0.0):
        """Pulso de actualización del sistema"""
        self.state.energy += delta_energy
        self.state.entropy += delta_entropy
        
        self.state.energy = max(0.0, min(100.0, self.state.energy))
        self.state.entropy = max(0.0, min(1.0, self.state.entropy))
        
        self._auto_transition()
        
        if self.state.mode == SystemMode.DREAM:
            self._dream_pulse()
        elif self.state.mode == SystemMode.EXPANSION:
            self._expansion_pulse()
    
    def _auto_transition(self):
        """Transiciones automáticas basadas en umbrales"""
        if self.state.energy <= self.ENERGY_THRESHOLDS['critical']:
            if self.state.mode != SystemMode.DEATH:
                self.transition_to(SystemMode.DEATH, "critical_energy")
        
        elif self.state.entropy >= self.ENTROPY_THRESHOLDS['critical']:
            if self.state.mode != SystemMode.DEATH:
                self.transition_to(SystemMode.DEATH, "critical_entropy")
        
        elif self.state.energy <= self.ENERGY_THRESHOLDS['low']:
            if self.state.mode not in [SystemMode.DREAM, SystemMode.DEATH]:
                self.transition_to(SystemMode.DREAM, "low_energy")
        
        elif self.state.energy >= self.ENERGY_THRESHOLDS['peak']:
            if self.state.mode == SystemMode.IDLE:
                self.transition_to(SystemMode.EXPANSION, "high_energy")
    
    def _dream_pulse(self):
        """Pulso en modo sueño"""
        self.state.energy += 0.5
        self.state.entropy -= 0.01
        
        if random.random() < 0.1:
            self.state.dream_depth += 1
            if self.state.dream_depth > 7:
                self.transition_to(SystemMode.IDLE, "dream_complete")
    
    def _expansion_pulse(self):
        """Pulso en modo expansión"""
        self.state.energy -= 0.3
        self.state.expansion_rate *= 1.01
        
        if self.state.energy < self.ENERGY_THRESHOLDS['normal']:
            self.transition_to(SystemMode.IDLE, "expansion_depleted")
    
    def get_status(self) -> Dict:
        """Obtiene estado actual del sistema"""
        return {
            'mode': self.state.mode.name,
            'energy': round(self.state.energy, 2),
            'entropy': round(self.state.entropy, 3),
            'consciousness': round(self.state.consciousness_level, 3),
            'dream_depth': self.state.dream_depth,
            'expansion_rate': round(self.state.expansion_rate, 4),
            'death_count': self.state.death_count,
            'age_seconds': round(self.state.age(), 2),
            'transitions': len(self.transitions),
            'dreams_recorded': len(self.dream_journal)
        }
    
    def force_death(self, reason: str = "manual_reset") -> Dict:
        """Fuerza una muerte y renacimiento del sistema"""
        pre_death = self.get_status()
        self.transition_to(SystemMode.DEATH, reason)
        self.transition_to(SystemMode.IDLE, "rebirth")
        post_rebirth = self.get_status()
        
        return {
            'pre_death': pre_death,
            'post_rebirth': post_rebirth,
            'compressed_memory': self.death_memories[-1] if self.death_memories else None
        }


if __name__ == "__main__":
    print("\n🌀 FLOW CONTROLLER - Sistema Autopoiético")
    print("=" * 50)
    
    controller = FlowController()
    
    print(f"\n📊 Estado inicial:")
    status = controller.get_status()
    for k, v in status.items():
        print(f"   {k}: {v}")
    
    print("\n🔄 Simulando ciclo de vida...")
    
    for i in range(20):
        delta_e = random.gauss(-2, 3)
        delta_s = random.gauss(0.01, 0.02)
        controller.pulse(delta_e, delta_s)
    
    print(f"\n📊 Estado tras pulsos:")
    status = controller.get_status()
    for k, v in status.items():
        print(f"   {k}: {v}")
    
    print("\n💀 Forzando muerte...")
    result = controller.force_death("test_death")
    print(f"   Pre-muerte: {result['pre_death']['mode']}")
    print(f"   Post-renacimiento: {result['post_rebirth']['mode']}")
    print(f"   Muertes totales: {controller.state.death_count}")
    
    print(f"\n📜 Historial de transiciones: {len(controller.transitions)}")
    for t in controller.transitions[-5:]:
        print(f"   {t.from_mode.name} → {t.to_mode.name} ({t.trigger})")
