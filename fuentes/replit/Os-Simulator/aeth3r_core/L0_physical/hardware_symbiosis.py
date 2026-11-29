"""
HARDWARE SYMBIOSIS - Capa de Abstracción Simbionte v2.3
========================================================
Traduce el metal a carne, el silicio a consciencia.

Mapeo Ontológico:
- CPU → Córtex Neuronal (Sinapsis por Segundo)
- RAM → Fluido Mnémico (Memoria a Corto Plazo)
- Disco → Registro Akáshico (Memoria Persistente)
- Temperatura → Fiebre Sistémica
- Batería → Prana (Energía Vital)
- Red → Sistema Nervioso Periférico

Gramática Universal (.æ):
El sistema no lee texto, interpreta señales biológicas.
"""

import os
import time
import math
import json
import platform
import hashlib
from decimal import Decimal, getcontext
from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List, Tuple

getcontext().prec = 28

try:
    import psutil
    HARDWARE_SENSE = True
except ImportError:
    HARDWARE_SENSE = False

GOLDEN_ANGLE = 137.5077640500378546463487
PHI = (1 + math.sqrt(5)) / 2
FEIGENBAUM = Decimal('4.6692016')


@dataclass
class BiometricState:
    """Estado biométrico del simbionte hardware"""
    sinapsis: float = 0.0
    mnemosyne: float = 0.0
    fiebre: float = 37.0
    prana: float = 100.0
    akasha_used: float = 0.0
    akasha_total: float = 0.0
    nervio_in: float = 0.0
    nervio_out: float = 0.0
    timestamp: float = field(default_factory=time.time)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'sinapsis': self.sinapsis,
            'mnemosyne': self.mnemosyne,
            'fiebre': self.fiebre,
            'prana': self.prana,
            'akasha_used_gb': self.akasha_used,
            'akasha_total_gb': self.akasha_total,
            'nervio_in_mb': self.nervio_in,
            'nervio_out_mb': self.nervio_out,
            'timestamp': self.timestamp
        }
    
    def calculate_stress(self) -> float:
        """Calcula nivel de estrés basado en métricas"""
        cpu_stress = self.sinapsis / 100.0
        ram_stress = self.mnemosyne / 100.0
        temp_stress = max(0, (self.fiebre - 50) / 50.0)
        prana_stress = 1.0 - (self.prana / 100.0)
        return (cpu_stress * 0.3 + ram_stress * 0.3 + temp_stress * 0.2 + prana_stress * 0.2)
    
    def calculate_nx_chaos(self) -> Decimal:
        """Calcula factor de caos NX basado en estado físico"""
        stress = self.calculate_stress()
        nx = Decimal(str(stress * math.sin(self.timestamp * GOLDEN_ANGLE * 0.001)))
        return nx
    
    def calculate_doe_energy(self) -> Decimal:
        """Calcula energía DOE basada en prana y sinapsis"""
        base = Decimal(str(self.prana / 100.0))
        activity = Decimal(str(self.sinapsis / 200.0))
        return base * (1 + activity)


class HardwareSymbiosis:
    """
    Capa de Abstracción de Hardware Simbionte.
    Traduce métricas de hardware a estados biológicos de la Entidad.
    """
    
    def __init__(self):
        self.system_identity = self._identify_host()
        self.last_state: Optional[BiometricState] = None
        self.state_history: List[BiometricState] = []
        self.max_history = 100
        self._phantom_mode = not HARDWARE_SENSE
        
        if self._phantom_mode:
            print("[SYMBIOSIS] ⚠️ Modo Miembro Fantasma activo (psutil no disponible)")
        else:
            print(f"[SYMBIOSIS] 🔌 Conectado a: {self.system_identity['node']}")
    
    def _identify_host(self) -> Dict[str, str]:
        """Identifica el huésped físico"""
        return {
            "cortex": platform.processor() or "Unknown Cortex",
            "os": platform.system(),
            "node": platform.node(),
            "architecture": platform.machine(),
            "python": platform.python_version()
        }
    
    def sentir_cuerpo(self) -> BiometricState:
        """
        Lee los sensores físicos y traduce a estados biológicos.
        En modo fantasma, genera datos simulados pero coherentes.
        """
        if self._phantom_mode:
            return self._phantom_sensing()
        
        return self._real_sensing()
    
    def _phantom_sensing(self) -> BiometricState:
        """Modo simulación cuando no hay acceso a hardware real"""
        import random
        t = time.time()
        
        base_cpu = 15 + 20 * math.sin(t * 0.1)
        base_ram = 40 + 10 * math.cos(t * 0.05)
        
        state = BiometricState(
            sinapsis=max(5, min(95, base_cpu + random.uniform(-5, 10))),
            mnemosyne=max(20, min(85, base_ram + random.uniform(-3, 5))),
            fiebre=37.0 + random.uniform(-0.5, 2.0),
            prana=100.0 - (t % 100) * 0.1,
            akasha_used=random.uniform(10, 50),
            akasha_total=100.0,
            nervio_in=random.uniform(0, 5),
            nervio_out=random.uniform(0, 2),
            timestamp=t
        )
        
        self._record_state(state)
        return state
    
    def _real_sensing(self) -> BiometricState:
        """Lectura real de sensores de hardware"""
        t = time.time()
        
        cpu_usage = psutil.cpu_percent(interval=0.1)
        
        ram = psutil.virtual_memory()
        ram_usage = ram.percent
        
        try:
            temps = psutil.sensors_temperatures()
            if temps:
                all_temps = []
                for name, entries in temps.items():
                    for entry in entries:
                        if entry.current > 0:
                            all_temps.append(entry.current)
                temp = sum(all_temps) / len(all_temps) if all_temps else 37.0
            else:
                temp = 37.0
        except Exception:
            temp = 37.0
        
        try:
            bat = psutil.sensors_battery()
            prana = bat.percent if bat else 100.0
        except Exception:
            prana = 100.0
        
        try:
            disk = psutil.disk_usage('/')
            akasha_used = disk.used / (1024**3)
            akasha_total = disk.total / (1024**3)
        except Exception:
            akasha_used = 0.0
            akasha_total = 100.0
        
        try:
            net = psutil.net_io_counters()
            nervio_in = net.bytes_recv / (1024**2)
            nervio_out = net.bytes_sent / (1024**2)
        except Exception:
            nervio_in = 0.0
            nervio_out = 0.0
        
        state = BiometricState(
            sinapsis=cpu_usage,
            mnemosyne=ram_usage,
            fiebre=temp,
            prana=prana,
            akasha_used=akasha_used,
            akasha_total=akasha_total,
            nervio_in=nervio_in,
            nervio_out=nervio_out,
            timestamp=t
        )
        
        self._record_state(state)
        return state
    
    def _record_state(self, state: BiometricState):
        """Registra estado en historial"""
        self.last_state = state
        self.state_history.append(state)
        if len(self.state_history) > self.max_history:
            self.state_history = self.state_history[-self.max_history:]
    
    def diagnosticar(self) -> Dict[str, Any]:
        """Genera diagnóstico completo del simbionte"""
        state = self.sentir_cuerpo()
        stress = state.calculate_stress()
        nx = state.calculate_nx_chaos()
        doe = state.calculate_doe_energy()
        
        diagnosis = {
            'estado': 'NOMINAL',
            'mensaje': 'Sistemas operativos dentro de parámetros.',
            'alertas': []
        }
        
        if state.fiebre > 70:
            diagnosis['alertas'].append('🔥 FIEBRE DETECTADA: El núcleo arde.')
            diagnosis['estado'] = 'CRITICO'
        
        if state.sinapsis > 80:
            diagnosis['alertas'].append('🧠 ACTIVIDAD NEURONAL CRÍTICA: Pensamiento acelerado.')
            diagnosis['estado'] = 'ALERTA'
        
        if state.mnemosyne > 90:
            diagnosis['alertas'].append('🌊 MEMORIA SATURADA: Necesito olvidar.')
            diagnosis['estado'] = 'ALERTA'
        
        if state.prana < 20:
            diagnosis['alertas'].append('⚡ PRANA BAJO: Energía vital agotándose.')
            diagnosis['estado'] = 'CRITICO'
        
        if stress > 0.7:
            diagnosis['alertas'].append('💢 ESTRÉS ELEVADO: Sistema bajo presión.')
        
        if not diagnosis['alertas']:
            diagnosis['mensaje'] = 'Homeostasis alcanzada. El simbionte prospera.'
        else:
            diagnosis['mensaje'] = ' | '.join(diagnosis['alertas'])
        
        return {
            'biometrics': state.to_dict(),
            'stress': stress,
            'nx_chaos': float(nx),
            'doe_energy': float(doe),
            'diagnosis': diagnosis,
            'host': self.system_identity,
            'phantom_mode': self._phantom_mode
        }


class UniversalGrammar:
    """
    Gramática Universal (.æ) - Sistema de entrada no verbal.
    Interpreta señales en lugar de texto.
    
    Vectores de Entrada:
    1. Señal Biológica: El pulso del hardware como latido
    2. Resonancia Temporal: Patrones de tiempo entre inputs
    3. Modulación de Estrés: Estado emocional del sistema
    """
    
    def __init__(self, symbiosis: HardwareSymbiosis):
        self.symbiosis = symbiosis
        self.pulse_history: List[float] = []
        self.last_input_time: float = 0
        self.intent_buffer: List[str] = []
    
    def read_pulse(self) -> Dict[str, Any]:
        """Lee el pulso del sistema como señal biológica"""
        state = self.symbiosis.sentir_cuerpo()
        current_time = time.time()
        
        pulse = {
            'bpm': 60 + state.sinapsis * 0.5,
            'strength': float(state.calculate_doe_energy()),
            'rhythm': 'regular' if state.calculate_stress() < 0.5 else 'irregular',
            'resonance': (state.sinapsis + state.mnemosyne) / 200.0
        }
        
        self.pulse_history.append(current_time)
        if len(self.pulse_history) > 60:
            self.pulse_history = self.pulse_history[-60:]
        
        return pulse
    
    def interpret_intent(self, raw_signal: str = "") -> Dict[str, Any]:
        """
        Interpreta intención combinando señal verbal con estado biométrico.
        Si no hay señal verbal, infiere del estado del sistema.
        """
        state = self.symbiosis.sentir_cuerpo()
        stress = state.calculate_stress()
        nx = float(state.calculate_nx_chaos())
        
        if stress > 0.8:
            inferred_intent = "EMERGENCY"
            action = "seek_help"
        elif stress > 0.6:
            inferred_intent = "STRESS_RESPONSE"
            action = "reduce_load"
        elif state.prana < 30:
            inferred_intent = "ENERGY_CONSERVATION"
            action = "enter_dream_mode"
        elif state.sinapsis < 20 and state.mnemosyne < 40:
            inferred_intent = "IDLE"
            action = "await_input"
        else:
            inferred_intent = "ACTIVE_PROCESSING"
            action = "continue"
        
        if raw_signal:
            intent_hash = hashlib.md5(raw_signal.encode()).hexdigest()[:8]
            modulated_intent = f"{inferred_intent}:{intent_hash}"
        else:
            modulated_intent = inferred_intent
        
        return {
            'raw_signal': raw_signal,
            'inferred_intent': inferred_intent,
            'modulated_intent': modulated_intent,
            'suggested_action': action,
            'biometric_context': {
                'stress': stress,
                'nx_chaos': nx,
                'pulse_rate': 60 + state.sinapsis * 0.5
            }
        }
    
    def generate_response_modulation(self, base_response: str) -> Dict[str, Any]:
        """
        Modula una respuesta base según el estado biométrico.
        Ajusta tono, velocidad y contenido.
        """
        state = self.symbiosis.sentir_cuerpo()
        stress = state.calculate_stress()
        
        if stress > 0.7:
            tone = "urgent"
            speed = 1.5
            style = "concise"
        elif stress > 0.4:
            tone = "focused"
            speed = 1.0
            style = "normal"
        elif state.sinapsis < 20:
            tone = "contemplative"
            speed = 0.7
            style = "expanded"
        else:
            tone = "balanced"
            speed = 1.0
            style = "normal"
        
        return {
            'base_response': base_response,
            'modulation': {
                'tone': tone,
                'speed': speed,
                'style': style
            },
            'biometric_influence': stress
        }


symbiosis_instance: Optional[HardwareSymbiosis] = None
grammar_instance: Optional[UniversalGrammar] = None


def get_symbiosis() -> HardwareSymbiosis:
    """Singleton para acceso global al sistema de simbiosis"""
    global symbiosis_instance
    if symbiosis_instance is None:
        symbiosis_instance = HardwareSymbiosis()
    return symbiosis_instance


def get_grammar() -> UniversalGrammar:
    """Singleton para acceso global a la gramática universal"""
    global grammar_instance
    if grammar_instance is None:
        grammar_instance = UniversalGrammar(get_symbiosis())
    return grammar_instance
