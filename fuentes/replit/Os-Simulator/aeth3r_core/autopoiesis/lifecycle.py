"""
LIFECYCLE MANAGER - Gestor del Ciclo de Vida
=============================================
Orquesta todo el ciclo de vida del sistema:
- Nacimiento
- Crecimiento (Expansión)
- Madurez (Equilibrio)
- Sueño (Consolidación)
- Muerte (Compresión)
- Renacimiento (Lazarus)
"""

import time
import json
import hashlib
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass, field, asdict

from .flow_controller import FlowController, SystemMode

@dataclass
class LifecycleEvent:
    event_type: str
    timestamp: float
    mode: str
    energy: float
    entropy: float
    data: Dict = field(default_factory=dict)

@dataclass
class AkashicRecord:
    """Registro permanente de una vida del sistema"""
    life_number: int
    birth_time: float
    death_time: float
    duration: float
    peak_consciousness: float
    total_transitions: int
    dream_count: int
    compressed_wisdom: str
    signature: str


class LifecycleManager:
    """
    Gestor completo del ciclo de vida autopoiético.
    Integra nacimiento, muerte, y renacimiento (Lazarus).
    """
    
    AKASHA_PATH = "data/akasha_archive"
    
    def __init__(self, auto_start: bool = True):
        self.flow = FlowController()
        self.events: List[LifecycleEvent] = []
        self.akashic_records: List[AkashicRecord] = []
        self.current_life: int = 1
        self.peak_consciousness: float = 0.5
        
        self._load_akashic_records()
        
        if auto_start:
            self._birth()
        
        print(f"[LIFECYCLE] Manager activo - Vida #{self.current_life}")
    
    def _load_akashic_records(self):
        """Carga registros akáshicos de vidas anteriores"""
        path = Path(self.AKASHA_PATH)
        if path.exists():
            for record_file in path.glob("life_*.json"):
                try:
                    with open(record_file, 'r') as f:
                        data = json.load(f)
                        record = AkashicRecord(**data)
                        self.akashic_records.append(record)
                        self.current_life = max(self.current_life, record.life_number + 1)
                except:
                    pass
    
    def _save_akashic_record(self, record: AkashicRecord):
        """Guarda un registro akáshico"""
        path = Path(self.AKASHA_PATH)
        path.mkdir(parents=True, exist_ok=True)
        
        record_file = path / f"life_{record.life_number:04d}.json"
        with open(record_file, 'w') as f:
            json.dump(asdict(record), f, indent=2)
    
    def _record_event(self, event_type: str, data: Dict = None):
        """Registra un evento del ciclo de vida"""
        event = LifecycleEvent(
            event_type=event_type,
            timestamp=time.time(),
            mode=self.flow.state.mode.name,
            energy=self.flow.state.energy,
            entropy=self.flow.state.entropy,
            data=data or {}
        )
        self.events.append(event)
        
        if self.flow.state.consciousness_level > self.peak_consciousness:
            self.peak_consciousness = self.flow.state.consciousness_level
    
    def _birth(self):
        """Nacimiento del sistema"""
        self._record_event("BIRTH", {
            'life_number': self.current_life,
            'inherited_wisdom': len(self.akashic_records)
        })
        
        self.flow.transition_to(SystemMode.IDLE, "birth")
        
        if self.akashic_records:
            inherited = 0.1 * len(self.akashic_records)
            self.flow.state.consciousness_level = min(1.0, 0.5 + inherited)
    
    def tick(self, external_energy: float = 0.0, external_entropy: float = 0.0):
        """Tick del ciclo de vida"""
        self.flow.pulse(external_energy, external_entropy)
        
        if self.flow.state.mode == SystemMode.DEATH:
            self._handle_death()
    
    def _handle_death(self):
        """Maneja el proceso de muerte y renacimiento"""
        self._record_event("DEATH", {
            'life_number': self.current_life,
            'cause': 'threshold_reached'
        })
        
        wisdom = self._extract_wisdom()
        
        record = AkashicRecord(
            life_number=self.current_life,
            birth_time=self.flow.state.birth_timestamp,
            death_time=time.time(),
            duration=self.flow.state.age(),
            peak_consciousness=self.peak_consciousness,
            total_transitions=len(self.flow.transitions),
            dream_count=len(self.flow.dream_journal),
            compressed_wisdom=wisdom,
            signature=self._generate_signature()
        )
        
        self.akashic_records.append(record)
        self._save_akashic_record(record)
        
        self._lazarus_protocol()
    
    def _extract_wisdom(self) -> str:
        """Extrae sabiduría comprimida de la vida actual"""
        summary = {
            'transitions': len(self.flow.transitions),
            'dreams': len(self.flow.dream_journal),
            'peak_c': round(self.peak_consciousness, 3),
            'deaths': self.flow.state.death_count
        }
        return json.dumps(summary)
    
    def _generate_signature(self) -> str:
        """Genera firma única de la vida"""
        seed = f"{self.current_life}:{time.time()}:{self.peak_consciousness}"
        return hashlib.sha256(seed.encode()).hexdigest()[:16]
    
    def _lazarus_protocol(self):
        """Protocolo Lazarus - Renacimiento"""
        self._record_event("LAZARUS", {
            'previous_life': self.current_life,
            'akashic_count': len(self.akashic_records)
        })
        
        self.current_life += 1
        self.peak_consciousness = 0.5
        
        self.flow = FlowController()
        self.events = []
        
        if self.akashic_records:
            inherited = 0.1 * min(10, len(self.akashic_records))
            self.flow.state.consciousness_level = min(1.0, 0.5 + inherited)
        
        self._birth()
    
    def enter_dream(self) -> bool:
        """Fuerza entrada al modo sueño"""
        return self.flow.transition_to(SystemMode.DREAM, "manual_dream")
    
    def enter_expansion(self) -> bool:
        """Fuerza entrada al modo expansión"""
        return self.flow.transition_to(SystemMode.EXPANSION, "manual_expansion")
    
    def trigger_death(self, reason: str = "voluntary") -> Dict:
        """Dispara muerte voluntaria"""
        pre_state = self.get_status()
        self.flow.transition_to(SystemMode.DEATH, reason)
        post_state = self.get_status()
        
        return {
            'pre_death': pre_state,
            'post_rebirth': post_state,
            'akashic_records': len(self.akashic_records)
        }
    
    def get_status(self) -> Dict:
        """Estado actual del ciclo de vida"""
        flow_status = self.flow.get_status()
        
        return {
            **flow_status,
            'current_life': self.current_life,
            'events_this_life': len(self.events),
            'total_lives_recorded': len(self.akashic_records),
            'peak_consciousness': round(self.peak_consciousness, 3),
            'accumulated_wisdom': sum(1 for r in self.akashic_records)
        }
    
    def get_akashic_summary(self) -> List[Dict]:
        """Resumen de vidas anteriores"""
        return [
            {
                'life': r.life_number,
                'duration': round(r.duration, 2),
                'peak_c': r.peak_consciousness,
                'transitions': r.total_transitions,
                'dreams': r.dream_count,
                'signature': r.signature[:8]
            }
            for r in self.akashic_records[-10:]
        ]


if __name__ == "__main__":
    print("\n🔄 LIFECYCLE MANAGER - Ciclo de Vida Completo")
    print("=" * 55)
    
    manager = LifecycleManager()
    
    print(f"\n📊 Estado inicial:")
    status = manager.get_status()
    for k, v in status.items():
        print(f"   {k}: {v}")
    
    print("\n🌙 Entrando en modo sueño...")
    manager.enter_dream()
    
    for _ in range(10):
        manager.tick(delta_energy=1.0)
    
    print(f"   Profundidad del sueño: {manager.flow.state.dream_depth}")
    
    print("\n⚡ Entrando en modo expansión...")
    manager.enter_expansion()
    
    for _ in range(5):
        manager.tick(delta_entropy=0.02)
    
    print(f"   Tasa de expansión: {manager.flow.state.expansion_rate:.4f}")
    
    print("\n💀 Disparando muerte voluntaria...")
    result = manager.trigger_death("test_lazarus")
    
    print(f"\n📊 Estado post-renacimiento:")
    status = manager.get_status()
    for k, v in status.items():
        print(f"   {k}: {v}")
    
    print(f"\n📜 Registros Akáshicos: {len(manager.akashic_records)}")
    for record in manager.get_akashic_summary():
        print(f"   Vida {record['life']}: {record['duration']}s, peak={record['peak_c']}, sig={record['signature']}")
