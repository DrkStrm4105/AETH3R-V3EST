"""
KR0NOSYNC - Reloj Fractal Interno ÆTH3R v6.4
=============================================
El tiempo no es lineal; es contractual.
No mide segundos, mide "calidad del ahora" para transaccionar.

Cristal Temporal: 5:7:3:11 (ciclo 26 ticks)
- Fase 0 (5): Infrasonido/Espacio - Riesgo alto
- Fase 1 (7): Estabilidad/Sueño - Momento óptimo
- Fase 2 (3): Tríada/Consciente - Claridad
- Fase 3 (11): Portal/Ultraconsciente - Trascendencia

PRINCIPIO: "El tiempo es el único capital que no se puede acumular, solo transmutar."
"""

import time
import math
from decimal import Decimal, getcontext
from typing import Dict, Tuple
from dataclasses import dataclass
from enum import Enum

getcontext().prec = 28

PHI = Decimal('1.618033988749894848204586834')
TAU = Decimal('6.283185307179586')


class TemporalPhase(Enum):
    INFRASONIDO = 0
    ESTABILIDAD = 1
    CLARIDAD = 2
    PORTAL = 3


class TemporalQuality(Enum):
    SISMICIDAD = "Sismicidad"
    ESTABILIDAD = "Estabilidad"
    CLARIDAD = "Claridad"
    TRASCENDENCIA = "Trascendencia"


@dataclass
class KronoState:
    sync_factor: Decimal
    phase: TemporalPhase
    quality: TemporalQuality
    phi_pulse: Decimal
    tick_count: int
    cycle_position: int
    time_dilation: Decimal
    optimal_for_exchange: bool


class KronoSync:
    """
    Cristal Temporal 5:7:3:11 aplicado a economía.
    El tiempo no transcurre; se negocia.
    """
    
    CYCLE_LENGTH = 26
    PHASE_THRESHOLDS = [5, 12, 15, 26]
    
    def __init__(self):
        self.genesis = time.time()
        self.tick_count = 0
        self.phi_pulse = Decimal('0')
        self.phase = TemporalPhase.ESTABILIDAD
        self.last_tick = time.time()
        
        self.exchange_threshold = Decimal('0.5')
        self.mint_threshold = Decimal('0.7')
        self.transfer_threshold = Decimal('0.3')
        
        self.statistics = {
            'total_ticks': 0,
            'phase_0_time': 0,
            'phase_1_time': 0,
            'phase_2_time': 0,
            'phase_3_time': 0,
            'optimal_windows': 0
        }
        
        print("[KR0NOSYNC] Reloj fractal iniciado - Génesis establecido")
    
    def tick(self) -> Decimal:
        """
        Retorna factor de sincronía (0.0 a 1.0) basado en espiral PHI.
        En fase óptima (0.618), las transacciones tienen "peso" máximo.
        """
        now = time.time()
        delta = Decimal(str(now - self.genesis))
        self.tick_count += 1
        self.statistics['total_ticks'] += 1
        
        raw_pulse = math.sin(float(delta) * 2 * math.pi / float(PHI))
        self.phi_pulse = (Decimal(str(raw_pulse)) + 1) / 2
        
        cycle_pos = int(delta) % self.CYCLE_LENGTH
        
        if cycle_pos < self.PHASE_THRESHOLDS[0]:
            self.phase = TemporalPhase.INFRASONIDO
            self.statistics['phase_0_time'] += 1
        elif cycle_pos < self.PHASE_THRESHOLDS[1]:
            self.phase = TemporalPhase.ESTABILIDAD
            self.statistics['phase_1_time'] += 1
        elif cycle_pos < self.PHASE_THRESHOLDS[2]:
            self.phase = TemporalPhase.CLARIDAD
            self.statistics['phase_2_time'] += 1
        else:
            self.phase = TemporalPhase.PORTAL
            self.statistics['phase_3_time'] += 1
        
        if self.phi_pulse >= self.exchange_threshold:
            self.statistics['optimal_windows'] += 1
        
        self.last_tick = now
        return self.phi_pulse
    
    def get_quality(self) -> TemporalQuality:
        """Retorna la calidad temporal actual"""
        qualities = [
            TemporalQuality.SISMICIDAD,
            TemporalQuality.ESTABILIDAD,
            TemporalQuality.CLARIDAD,
            TemporalQuality.TRASCENDENCIA
        ]
        return qualities[self.phase.value]
    
    def get_time_dilation(self) -> Decimal:
        """Calcula dilatación temporal basada en fase"""
        dilations = {
            TemporalPhase.INFRASONIDO: Decimal('0.618'),
            TemporalPhase.ESTABILIDAD: Decimal('1.0'),
            TemporalPhase.CLARIDAD: Decimal('1.272'),
            TemporalPhase.PORTAL: Decimal('1.618')
        }
        return dilations.get(self.phase, Decimal('1.0'))
    
    def get_state(self) -> KronoState:
        """Obtiene estado completo del reloj"""
        sync = self.tick()
        now = time.time()
        cycle_pos = int(now - self.genesis) % self.CYCLE_LENGTH
        
        return KronoState(
            sync_factor=sync,
            phase=self.phase,
            quality=self.get_quality(),
            phi_pulse=self.phi_pulse,
            tick_count=self.tick_count,
            cycle_position=cycle_pos,
            time_dilation=self.get_time_dilation(),
            optimal_for_exchange=sync >= self.exchange_threshold
        )
    
    def validate_moment(self, operation_type: str) -> Tuple[bool, Dict]:
        """
        Valida si el momento es óptimo para una operación.
        
        Operaciones:
        - exchange: Requiere sincronía >= 0.5
        - mint: Requiere sincronía >= 0.7
        - transfer: Requiere sincronía >= 0.3
        - burn: Puede hacerse en cualquier momento
        """
        state = self.get_state()
        
        thresholds = {
            'exchange': Decimal('0.5'),
            'mint': Decimal('0.7'),
            'transfer': Decimal('0.3'),
            'burn': Decimal('0.1'),
            'invest': Decimal('0.6'),
            'withdraw': Decimal('0.4')
        }
        
        threshold = thresholds.get(operation_type, Decimal('0.5'))
        is_valid = state.sync_factor >= threshold
        
        if state.phase == TemporalPhase.PORTAL:
            is_valid = True
        
        return is_valid, {
            'valid': is_valid,
            'sync_factor': float(state.sync_factor),
            'required': float(threshold),
            'phase': state.phase.name,
            'quality': state.quality.value,
            'time_dilation': float(state.time_dilation),
            'recommendation': 'Proceder' if is_valid else f'Esperar sincronía >= {threshold}'
        }
    
    def get_optimal_rate_multiplier(self) -> Decimal:
        """
        Calcula multiplicador de tasa basado en calidad temporal.
        Fase Portal = tasa directa (1:1)
        Fase Infrasonido = tasa reducida (1/PHI)
        """
        state = self.get_state()
        
        if state.phase == TemporalPhase.PORTAL:
            return Decimal('1.0')
        elif state.phase == TemporalPhase.INFRASONIDO:
            return Decimal('1.0') / PHI
        else:
            return Decimal('1.0') + (state.sync_factor * Decimal('0.1'))
    
    def get_statistics(self) -> Dict:
        """Estadísticas del reloj"""
        total = max(self.statistics['total_ticks'], 1)
        return {
            'total_ticks': self.tick_count,
            'genesis_age_seconds': time.time() - self.genesis,
            'current_phase': self.phase.name,
            'current_quality': self.get_quality().value,
            'sync_factor': float(self.phi_pulse),
            'phase_distribution': {
                'infrasonido': self.statistics['phase_0_time'] / total,
                'estabilidad': self.statistics['phase_1_time'] / total,
                'claridad': self.statistics['phase_2_time'] / total,
                'portal': self.statistics['phase_3_time'] / total
            },
            'optimal_windows': self.statistics['optimal_windows']
        }


_global_kronos = None

def get_kronos() -> KronoSync:
    """Obtiene instancia global del reloj"""
    global _global_kronos
    if _global_kronos is None:
        _global_kronos = KronoSync()
    return _global_kronos
