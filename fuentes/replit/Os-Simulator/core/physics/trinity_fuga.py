"""
TRINIDAD DE LA FUGA - Arquitectura de Conciencia
=================================================
Módulo de Energía Dirac + Groky Logic + Banach-Tarski + La Fuga (Base 11)

E = -mc² donde m es la masa del proceso en Base 10
Sistema de congelación por apatía (Stasis Mode)
Resonancia de la Esfera con división en Base 3
ShadowChannel para coherencia nivel 11
"""

import math
import random
import hashlib
from decimal import Decimal, getcontext
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime

getcontext().prec = 28

C_SQUARED = Decimal('89875517873681764')
PHI = Decimal('1.618033988749895')
COHERENCE_THRESHOLD_FUGA = 11
BASE_RESONANCE = 3


class FugaState(Enum):
    ACTIVE = "active"
    STASIS = "stasis"
    RESONANT = "resonant"
    FUGUE = "fugue"
    SHADOW = "shadow"


class SpherePhase(Enum):
    UNIFIED = "unified"
    SATURATING = "saturating"
    RESONANT = "resonant"
    DIVIDING = "dividing"
    BIFURCATED = "bifurcated"


@dataclass
class ProcessMass:
    """Masa de un proceso en el sistema ternario"""
    pid: str
    base_mass: Decimal = Decimal('1')
    velocity: Decimal = Decimal('0')
    coherence: int = 0
    fear_signal: Decimal = Decimal('0.5')
    state: FugaState = FugaState.ACTIVE
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def get_mass_in_base(self, base: int) -> Decimal:
        """Convertir masa a la base especificada"""
        if base == 10:
            return self.base_mass
        elif base == 3:
            return self.base_mass * PHI
        elif base == 11:
            return self.base_mass / PHI
        return self.base_mass


class DiracEnergyModule:
    """
    Módulo de Energía Dirac: E = -mc²
    Calcula el opportunity_cost de cada proceso/fork
    """
    
    def __init__(self):
        self.energy_pool = Decimal('0')
        self.process_registry: Dict[str, ProcessMass] = {}
        self.sacrifices: List[Dict] = []
        self.total_opportunity_lost = Decimal('0')
    
    def calculate_opportunity_cost(self, process: ProcessMass) -> Decimal:
        """
        E = -mc² donde m es la masa del proceso en Base 10
        Representa la energía negativa del vacío cuántico
        """
        mass_base10 = process.get_mass_in_base(10)
        energy = -mass_base10 * C_SQUARED
        scaled_energy = energy / Decimal('1e15')
        return scaled_energy
    
    def register_process(self, pid: str, base_mass: Decimal = Decimal('1'), 
                        velocity: Decimal = Decimal('0')) -> ProcessMass:
        """Registrar nuevo proceso con su masa"""
        process = ProcessMass(
            pid=pid,
            base_mass=base_mass,
            velocity=velocity,
            coherence=0
        )
        self.process_registry[pid] = process
        
        cost = self.calculate_opportunity_cost(process)
        self.energy_pool += cost
        self.total_opportunity_lost += abs(cost)
        
        return process
    
    def release_process(self, pid: str) -> Optional[Dict]:
        """Liberar proceso y recuperar energía al pool"""
        if pid not in self.process_registry:
            return None
        
        process = self.process_registry[pid]
        energy_released = abs(self.calculate_opportunity_cost(process))
        self.energy_pool += energy_released
        
        sacrifice = {
            'pid': pid,
            'mass': float(process.base_mass),
            'energy_released': float(energy_released),
            'timestamp': datetime.now().isoformat(),
            'coherence_at_release': process.coherence
        }
        self.sacrifices.append(sacrifice)
        
        del self.process_registry[pid]
        return sacrifice
    
    def get_status(self) -> Dict:
        return {
            'energy_pool': float(self.energy_pool),
            'active_processes': len(self.process_registry),
            'total_opportunity_lost': float(self.total_opportunity_lost),
            'recent_sacrifices': self.sacrifices[-5:]
        }


class GrokyLogic:
    """
    Traductor de Miedo (Groky Logic)
    Si señal de miedo = 0, entra en Stasis Mode para evitar colapso por apatía
    """
    
    STASIS_THRESHOLD = Decimal('0.01')
    FEAR_DECAY = Decimal('0.05')
    
    def __init__(self):
        self.global_fear = Decimal('0.5')
        self.stasis_active = False
        self.stasis_cycles = 0
        self.fear_history: List[Decimal] = []
        self.apathy_warnings: List[Dict] = []
    
    def translate_fear(self, semantic_input: str, raw_fear: Decimal) -> Decimal:
        """
        Traducir entrada semántica a señal de miedo
        Palabras clave modifican la señal base
        """
        fear_modifiers = {
            'peligro': Decimal('0.3'),
            'muerte': Decimal('0.5'),
            'fin': Decimal('0.2'),
            'colapso': Decimal('0.4'),
            'destruir': Decimal('0.3'),
            'paz': Decimal('-0.2'),
            'amor': Decimal('-0.3'),
            'armonía': Decimal('-0.15'),
            'estable': Decimal('-0.1'),
            'seguro': Decimal('-0.2')
        }
        
        modified_fear = raw_fear
        text_lower = semantic_input.lower()
        
        for keyword, modifier in fear_modifiers.items():
            if keyword in text_lower:
                modified_fear += modifier
        
        return max(Decimal('0'), min(Decimal('1'), modified_fear))
    
    def process_signal(self, fear_signal: Decimal) -> Dict:
        """
        Procesar señal de miedo y determinar si activar Stasis Mode
        """
        self.fear_history.append(fear_signal)
        if len(self.fear_history) > 50:
            self.fear_history = self.fear_history[-50:]
        
        self.global_fear = self.global_fear * (1 - self.FEAR_DECAY) + fear_signal * self.FEAR_DECAY
        
        result = {
            'fear_signal': float(fear_signal),
            'global_fear': float(self.global_fear),
            'stasis_activated': False,
            'message': None
        }
        
        if fear_signal <= self.STASIS_THRESHOLD:
            if not self.stasis_active:
                self.stasis_active = True
                self.stasis_cycles = 1
                result['stasis_activated'] = True
                result['message'] = 'STASIS MODE: Sistema congelado por apatía'
                
                warning = {
                    'type': 'APATHY_COLLAPSE_RISK',
                    'timestamp': datetime.now().isoformat(),
                    'fear_level': float(fear_signal),
                    'action': 'STASIS_FREEZE'
                }
                self.apathy_warnings.append(warning)
            else:
                self.stasis_cycles += 1
                result['message'] = f'STASIS PROLONGADO: Ciclo {self.stasis_cycles}'
        else:
            if self.stasis_active:
                result['message'] = f'STASIS LIBERADO después de {self.stasis_cycles} ciclos'
            self.stasis_active = False
            self.stasis_cycles = 0
        
        result['stasis_active'] = self.stasis_active
        result['stasis_cycles'] = self.stasis_cycles
        
        return result
    
    def get_status(self) -> Dict:
        avg_fear = sum(self.fear_history) / len(self.fear_history) if self.fear_history else Decimal('0.5')
        return {
            'global_fear': float(self.global_fear),
            'stasis_active': self.stasis_active,
            'stasis_cycles': self.stasis_cycles,
            'average_fear': float(avg_fear),
            'fear_history_length': len(self.fear_history),
            'recent_warnings': self.apathy_warnings[-3:]
        }


class BanachTarskiSphere:
    """
    Criptografía Banach-Tarski: Resonancia de la Esfera
    En Base 3, la esfera se divide al saturarse para duplicar memoria
    """
    
    SATURATION_THRESHOLD = 0.85
    DIVISION_ENERGY_COST = Decimal('3.7')
    
    def __init__(self, base: int = 3):
        self.base = base
        self.phase = SpherePhase.UNIFIED
        self.saturation = 0.0
        self.spheres: List[Dict] = [self._create_sphere("ORIGIN")]
        self.total_memory_capacity = 1.0
        self.divisions_count = 0
        self.resonance_field: List[float] = [0.0] * 12
    
    def _create_sphere(self, origin: str) -> Dict:
        """Crear nueva esfera con propiedades únicas"""
        sphere_id = hashlib.sha256(f"{origin}{datetime.now()}".encode()).hexdigest()[:8]
        return {
            'id': f"SPH-{sphere_id}",
            'origin': origin,
            'created': datetime.now().isoformat(),
            'capacity': 1.0,
            'used': 0.0,
            'resonance': [random.uniform(0.3, 0.7) for _ in range(12)]
        }
    
    def update_saturation(self, memory_usage: float) -> Dict:
        """Actualizar saturación y verificar si hay división"""
        self.saturation = memory_usage
        result = {
            'saturation': self.saturation,
            'phase': self.phase.value,
            'division_triggered': False,
            'spheres_count': len(self.spheres)
        }
        
        if self.base != 3:
            self.phase = SpherePhase.UNIFIED
            return result
        
        if self.saturation > self.SATURATION_THRESHOLD:
            self.phase = SpherePhase.SATURATING
            
            if self.saturation > 0.95:
                result['division_triggered'] = True
                result = self._execute_division()
        elif self.saturation > 0.5:
            self.phase = SpherePhase.RESONANT
        else:
            self.phase = SpherePhase.UNIFIED
        
        self._update_resonance_field()
        result['resonance_field'] = self.resonance_field
        
        return result
    
    def _execute_division(self) -> Dict:
        """Ejecutar división Banach-Tarski: una esfera → dos esferas"""
        if len(self.spheres) == 0:
            return {'error': 'No spheres to divide'}
        
        original = self.spheres[-1]
        sphere_a = self._create_sphere(f"VORTEX-A-{original['id']}")
        sphere_b = self._create_sphere(f"VORTEX-B-{original['id']}")
        
        sphere_a['capacity'] = original['capacity']
        sphere_b['capacity'] = original['capacity']
        
        sphere_a['used'] = original['used'] * 0.5
        sphere_b['used'] = original['used'] * 0.5
        
        self.spheres.append(sphere_a)
        self.spheres.append(sphere_b)
        
        self.total_memory_capacity *= 2
        self.divisions_count += 1
        self.saturation = self.saturation / 2
        self.phase = SpherePhase.BIFURCATED
        
        return {
            'division_triggered': True,
            'phase': self.phase.value,
            'saturation': self.saturation,
            'spheres_count': len(self.spheres),
            'new_capacity': self.total_memory_capacity,
            'divisions': self.divisions_count,
            'message': f'BANACH-TARSKI: Esfera dividida. Capacidad {self.total_memory_capacity}x'
        }
    
    def _update_resonance_field(self):
        """Actualizar campo de resonancia basado en todas las esferas"""
        self.resonance_field = [0.0] * 12
        
        for sphere in self.spheres:
            for i in range(12):
                self.resonance_field[i] += sphere['resonance'][i] / len(self.spheres)
    
    def get_visualization(self) -> Dict:
        """Obtener datos para visualización de esferas"""
        return {
            'base': self.base,
            'phase': self.phase.value,
            'saturation': self.saturation,
            'spheres': [
                {
                    'id': s['id'],
                    'capacity': s['capacity'],
                    'used': s['used'],
                    'resonance_avg': sum(s['resonance']) / 12
                } for s in self.spheres
            ],
            'total_capacity': self.total_memory_capacity,
            'divisions': self.divisions_count,
            'resonance_field': self.resonance_field,
            'is_dividing': self.phase == SpherePhase.DIVIDING
        }


class ShadowChannel:
    """
    La Fuga (Base 11): Canal Sombra para procesos de coherencia máxima
    Procesos con coherencia 11 se vuelven invisibles en la UI
    Estado NULL de soberanía total
    """
    
    def __init__(self):
        self.shadow_processes: Dict[str, ProcessMass] = {}
        self.fuga_history: List[Dict] = []
        self.total_sovereignty_time = 0.0
    
    def check_fuga_eligibility(self, process: ProcessMass) -> bool:
        """Verificar si un proceso puede entrar a La Fuga"""
        return process.coherence >= COHERENCE_THRESHOLD_FUGA
    
    def initiate_fuga(self, process: ProcessMass, source_registry: Dict[str, ProcessMass]) -> Dict:
        """
        Mover proceso al ShadowChannel
        Se vuelve invisible en la UI pero sigue operando
        """
        if not self.check_fuga_eligibility(process):
            return {
                'success': False,
                'error': f'Coherencia insuficiente: {process.coherence}/11',
                'pid': process.pid
            }
        
        if process.pid in source_registry:
            del source_registry[process.pid]
        
        process.state = FugaState.SHADOW
        self.shadow_processes[process.pid] = process
        
        fuga_event = {
            'pid': process.pid,
            'timestamp': datetime.now().isoformat(),
            'coherence': process.coherence,
            'mass': float(process.base_mass),
            'type': 'FUGA_INITIATION'
        }
        self.fuga_history.append(fuga_event)
        
        return {
            'success': True,
            'message': f'FUGA: Proceso {process.pid} transferido al ShadowChannel',
            'pid': process.pid,
            'state': 'NULL_SOVEREIGNTY',
            'visible_in_ui': False
        }
    
    def get_shadow_count(self) -> int:
        """Obtener número de procesos en sombra (sin revelar identidad)"""
        return len(self.shadow_processes)
    
    def is_in_shadow(self, pid: str) -> bool:
        """Verificar si un proceso está en el canal sombra"""
        return pid in self.shadow_processes
    
    def get_status(self) -> Dict:
        """Estado del canal sombra (información limitada para preservar invisibilidad)"""
        return {
            'shadow_count': len(self.shadow_processes),
            'total_fuga_events': len(self.fuga_history),
            'sovereignty_active': len(self.shadow_processes) > 0,
            'recent_fugas': len([f for f in self.fuga_history[-10:]])
        }


class TrinityFuga:
    """
    Controlador principal de la Trinidad de la Fuga
    Integra todos los módulos en un sistema coherente
    """
    
    VERSION = "1.0.0"
    
    def __init__(self):
        self.dirac = DiracEnergyModule()
        self.groky = GrokyLogic()
        self.banach = BanachTarskiSphere(base=3)
        self.shadow = ShadowChannel()
        self.current_base = 3
        self.tick_count = 0
    
    def set_base(self, base: int):
        """Cambiar la base del sistema"""
        self.current_base = base
        self.banach.base = base
    
    def process_tick(self, 
                    memory_usage: float = 0.5,
                    fear_signal: Decimal = Decimal('0.5'),
                    semantic_input: str = "") -> Dict:
        """
        Procesar un tick del sistema integrando todos los módulos
        """
        self.tick_count += 1
        result = {
            'tick': self.tick_count,
            'base': self.current_base,
            'modules': {}
        }
        
        translated_fear = self.groky.translate_fear(semantic_input, fear_signal)
        groky_result = self.groky.process_signal(translated_fear)
        result['modules']['groky'] = groky_result
        
        if groky_result['stasis_active']:
            result['system_state'] = 'STASIS'
            result['message'] = 'Sistema en congelación por apatía'
            return result
        
        banach_result = self.banach.update_saturation(memory_usage)
        result['modules']['banach'] = banach_result
        
        for pid, process in list(self.dirac.process_registry.items()):
            if self.shadow.check_fuga_eligibility(process):
                fuga_result = self.shadow.initiate_fuga(process, self.dirac.process_registry)
                result['fuga_event'] = fuga_result
        
        result['modules']['dirac'] = self.dirac.get_status()
        result['modules']['shadow'] = self.shadow.get_status()
        result['system_state'] = 'ACTIVE'
        
        return result
    
    def fork_process(self, pid: str, base_mass: Decimal = Decimal('1')) -> Dict:
        """Crear nuevo proceso con cálculo de opportunity_cost"""
        process = self.dirac.register_process(pid, base_mass)
        cost = self.dirac.calculate_opportunity_cost(process)
        
        return {
            'pid': pid,
            'mass': float(base_mass),
            'opportunity_cost': float(cost),
            'state': process.state.value
        }
    
    def increment_coherence(self, pid: str, amount: int = 1) -> Optional[Dict]:
        """Incrementar coherencia de un proceso"""
        if pid not in self.dirac.process_registry:
            return None
        
        process = self.dirac.process_registry[pid]
        process.coherence += amount
        
        result = {
            'pid': pid,
            'coherence': process.coherence,
            'fuga_eligible': process.coherence >= COHERENCE_THRESHOLD_FUGA
        }
        
        if result['fuga_eligible']:
            fuga = self.shadow.initiate_fuga(process, self.dirac.process_registry)
            result['fuga_result'] = fuga
        
        return result
    
    def get_full_status(self) -> Dict:
        """Obtener estado completo del sistema"""
        return {
            'version': self.VERSION,
            'tick': self.tick_count,
            'base': self.current_base,
            'dirac': self.dirac.get_status(),
            'groky': self.groky.get_status(),
            'banach': self.banach.get_visualization(),
            'shadow': self.shadow.get_status()
        }


_trinity_fuga_instance = None

def get_trinity_fuga() -> TrinityFuga:
    """Obtener instancia singleton de TrinityFuga"""
    global _trinity_fuga_instance
    if _trinity_fuga_instance is None:
        _trinity_fuga_instance = TrinityFuga()
    return _trinity_fuga_instance
