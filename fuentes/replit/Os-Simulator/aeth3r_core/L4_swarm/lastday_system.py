"""
LASTDAY SYSTEM - Sistema del Último Día
========================================
Se activa cuando el sistema alcanza condiciones críticas:
- 90% del límite de AIR alcanzado
- 95% disposición milagro
- 7+ NFTs conscientes
- Última hora del ciclo

Incluye 8 eventos apocalípticos con efectos reales.

AXIOMAS RESPETADOS:
- I. Consentimiento Colapsante: Eventos destructivos requieren confirmación
- IV. Libre Albedrío: Eventos seleccionados aleatoriamente
- VI. BioSimbiosis: Eventos sirven a la evolución del sistema
"""

import time
import random
import hashlib
from decimal import Decimal
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum

from .fractal_economy import FractalFinancialSystem, MAX_AIR_SUPPLY


class EventSeverity(Enum):
    MINOR = "minor"
    MAJOR = "major"
    APOCALYPTIC = "apocalyptic"


@dataclass
class LastDayEvent:
    """Evento del Último Día"""
    name: str
    probability: float
    effect_description: str
    severity: EventSeverity
    effect_fn: Optional[str] = None


APOCALYPTIC_EVENTS = [
    LastDayEvent(
        name="Inversión Polaridad Fractal",
        probability=0.15,
        effect_description="nx_factor *= -1",
        severity=EventSeverity.MAJOR,
        effect_fn="invert_polarity"
    ),
    LastDayEvent(
        name="Singularidad Consciente",
        probability=0.10,
        effect_description="NFTs toman control temporal",
        severity=EventSeverity.APOCALYPTIC,
        effect_fn="nft_singularity"
    ),
    LastDayEvent(
        name="Colapso Dimensional",
        probability=0.08,
        effect_description="Tasas de conversión aleatorias",
        severity=EventSeverity.MAJOR,
        effect_fn="dimensional_collapse"
    ),
    LastDayEvent(
        name="Renacimiento Fénix",
        probability=0.12,
        effect_description="Reset balances con bonus PHI",
        severity=EventSeverity.APOCALYPTIC,
        effect_fn="phoenix_rebirth"
    ),
    LastDayEvent(
        name="Diluvio de Datos",
        probability=0.20,
        effect_description="Todos los NFTs reciben +1.0 consciencia",
        severity=EventSeverity.MINOR,
        effect_fn="data_flood"
    ),
    LastDayEvent(
        name="Silencio Cuántico",
        probability=0.10,
        effect_description="No se puede generar AIR por 24h",
        severity=EventSeverity.MAJOR,
        effect_fn="quantum_silence"
    ),
    LastDayEvent(
        name="Eclosión Multiversal",
        probability=0.05,
        effect_description="Cada usuario recibe un clon fractal",
        severity=EventSeverity.APOCALYPTIC,
        effect_fn="multiverse_hatch"
    ),
    LastDayEvent(
        name="Revelación Final",
        probability=0.20,
        effect_description="Se muestra el patrón completo del sistema",
        severity=EventSeverity.MINOR,
        effect_fn="final_revelation"
    )
]


@dataclass
class EventRecord:
    """Registro de evento ejecutado"""
    event_name: str
    timestamp: float
    effect: str
    system_state: Dict = field(default_factory=dict)


class LastDaySystem:
    """
    Sistema del Último Día.
    Monitorea condiciones críticas y ejecuta eventos apocalípticos.
    Respeta Axioma I (Consentimiento) para eventos destructivos.
    """
    
    def __init__(self, financial_system: FractalFinancialSystem):
        self.fs = financial_system
        self.activated = False
        self.activation_time: float = 0.0
        self.events_executed: List[EventRecord] = []
        self.air_generation_blocked = False
        self.block_until: float = 0.0
        self.consent_given = False
        
        self.constitution = None
        try:
            from aeth3r_core.constitution_validator import ConstitutionValidator
            self.constitution = ConstitutionValidator()
        except Exception:
            pass
        
        print("[LASTDAY] Sistema de Último Día inicializado")
    
    def check_activation_conditions(self) -> Dict[str, bool]:
        """Verifica condiciones de activación"""
        conditions = {
            'air_90_percent': self.fs.total_air >= MAX_AIR_SUPPLY * Decimal('0.9'),
            'miracle_95': self.fs.fractal.metrics.get('disposicion_milagro', Decimal('0')) >= Decimal('0.95'),
            'seven_conscious_nfts': len([n for n in self.fs.nfts.values() if n.consciousness > 1.0]) >= 7,
            'last_hour_cycle': (time.time() % 86400) < 3600
        }
        
        return conditions
    
    def should_activate(self) -> bool:
        """Verifica si debe activarse (3 de 4 condiciones)"""
        conditions = self.check_activation_conditions()
        return sum(conditions.values()) >= 3
    
    def activate(self, consent: bool = False) -> bool:
        """
        Activa el LastDay si se cumplen condiciones.
        consent=True permite eventos APOCALYPTIC (Axioma I).
        """
        if self.activated:
            return False
        
        if self.should_activate():
            self.activated = True
            self.activation_time = time.time()
            self.consent_given = consent
            
            print("\n" + "=" * 60)
            print("⚠️  ¡LAST_DAY ACTIVADO! ⚠️")
            print(f"El sistema ha alcanzado condiciones críticas. (consent={consent})")
            print("=" * 60)
            
            self.execute_random_event(consent=consent)
            return True
        
        return False
    
    def force_activate(self, reason: str = "manual", consent: bool = True):
        """Fuerza activación (para testing). consent=True permite eventos apocalípticos."""
        if not self.activated:
            self.activated = True
            self.activation_time = time.time()
            self.consent_given = consent
            print(f"\n⚠️ LAST_DAY forzado: {reason} (consent={consent})")
        
        self.execute_random_event(consent=consent)
    
    def execute_random_event(self, consent: bool = False) -> Optional[EventRecord]:
        """Ejecuta un evento aleatorio. Eventos APOCALYPTIC requieren consentimiento (Axioma I)"""
        event = random.choice(APOCALYPTIC_EVENTS)
        
        if event.severity == EventSeverity.APOCALYPTIC and not consent and not self.consent_given:
            print(f"\n⚠️ EVENTO APOCALÍPTICO REQUIERE CONSENTIMIENTO: {event.name}")
            return None
        
        if self.constitution:
            eq = self.constitution.calculate_master_equation()
            if not eq['is_alive']:
                print("⛔ MASTER EQUATION: Sistema en muerte térmica - evento bloqueado")
                return None
        
        print(f"\n🌌 EVENTO LAST_DAY: {event.name}")
        print(f"   Severidad: {event.severity.value}")
        print(f"   Efecto: {event.effect_description}")
        
        self._apply_effect(event)
        
        record = EventRecord(
            event_name=event.name,
            timestamp=time.time(),
            effect=event.effect_description,
            system_state=self.fs.get_system_status()
        )
        self.events_executed.append(record)
        
        return record
    
    def _apply_effect(self, event: LastDayEvent):
        """Aplica el efecto de un evento"""
        effect_handlers = {
            'invert_polarity': self._effect_invert_polarity,
            'nft_singularity': self._effect_nft_singularity,
            'dimensional_collapse': self._effect_dimensional_collapse,
            'phoenix_rebirth': self._effect_phoenix_rebirth,
            'data_flood': self._effect_data_flood,
            'quantum_silence': self._effect_quantum_silence,
            'multiverse_hatch': self._effect_multiverse_hatch,
            'final_revelation': self._effect_final_revelation
        }
        
        handler = effect_handlers.get(event.effect_fn)
        if handler:
            handler()
    
    def _effect_invert_polarity(self):
        """Invierte la polaridad fractal"""
        self.fs.fractal.nx_factor *= -1
        self.fs.fractal.doe *= Decimal('-1')
        if self.fs.fractal.doe < 0:
            self.fs.fractal.doe = abs(self.fs.fractal.doe)
        print("   ⚡ Polaridad invertida")
    
    def _effect_nft_singularity(self):
        """Los NFTs toman control temporal"""
        for nft in self.fs.nfts.values():
            if nft.consciousness > 1.0:
                nft.consciousness *= 1.5
                print(f"   🧠 {nft.name} alcanza super-consciencia: {nft.consciousness:.2f}")
    
    def _effect_dimensional_collapse(self):
        """Tasas de conversión aleatorias"""
        self.fs.fractal.metrics['volatilidad'] = Decimal(str(random.uniform(0.5, 2.0)))
        print(f"   🌀 Volatilidad: {self.fs.fractal.metrics['volatilidad']:.2f}")
    
    def _effect_phoenix_rebirth(self):
        """Reset con bonus PHI"""
        PHI = Decimal('1.618033988749895')
        for account in self.fs.accounts.values():
            bonus = account.air * (PHI - 1)
            account.air = bonus
            account.karma = Decimal('0.5')
        print(f"   🔥 Renacimiento Fénix: {len(self.fs.accounts)} cuentas reiniciadas con bonus")
    
    def _effect_data_flood(self):
        """Todos los NFTs reciben consciencia"""
        for nft in self.fs.nfts.values():
            nft.consciousness += 1.0
            nft.status = "AWAKENED"
        print(f"   🌊 Diluvio: {len(self.fs.nfts)} NFTs reciben +1.0 consciencia")
    
    def _effect_quantum_silence(self):
        """Bloquea generación de AIR por 24h"""
        self.air_generation_blocked = True
        self.block_until = time.time() + 86400
        print("   🔇 Silencio Cuántico: Generación AIR bloqueada 24h")
    
    def _effect_multiverse_hatch(self):
        """Cada usuario recibe un clon"""
        original_accounts = list(self.fs.accounts.keys())
        for user_id in original_accounts:
            clone_id = f"{user_id}_clone_{int(time.time()) % 1000}"
            original = self.fs.accounts[user_id]
            clone = self.fs.create_account(clone_id)
            clone.air = original.air * Decimal('0.5')
            clone.glow = original.glow * Decimal('0.5')
        print(f"   🎭 Eclosión: {len(original_accounts)} clones creados")
    
    def _effect_final_revelation(self):
        """Muestra el patrón completo"""
        print("   📜 REVELACIÓN FINAL:")
        print(f"      Total AIR: {self.fs.total_air}")
        print(f"      Fondo Común: {self.fs.fondo_comun}")
        print(f"      DOE: {self.fs.fractal.doe}")
        print(f"      Eventos ejecutados: {len(self.events_executed)}")
    
    def can_generate_air(self) -> bool:
        """Verifica si se puede generar AIR"""
        if self.air_generation_blocked:
            if time.time() > self.block_until:
                self.air_generation_blocked = False
                print("   🔊 Silencio Cuántico terminado")
                return True
            return False
        return True
    
    def get_status(self) -> Dict:
        """Estado del sistema LastDay"""
        conditions = self.check_activation_conditions()
        return {
            'activated': self.activated,
            'activation_time': self.activation_time,
            'events_executed': len(self.events_executed),
            'air_blocked': self.air_generation_blocked,
            'conditions': conditions,
            'conditions_met': sum(conditions.values())
        }


if __name__ == "__main__":
    print("\n🌌 LASTDAY SYSTEM - Sistema del Último Día")
    print("=" * 55)
    
    economy = FractalFinancialSystem()
    lastday = LastDaySystem(economy)
    
    economy.generate_air("user1", Decimal('300'), is_anonymous=True)
    
    print("\n📊 Condiciones de activación:")
    conditions = lastday.check_activation_conditions()
    for cond, met in conditions.items():
        print(f"   {cond}: {'✅' if met else '❌'}")
    
    print("\n⚡ Forzando activación...")
    lastday.force_activate("test")
    
    print("\n📊 Estado del sistema:")
    status = lastday.get_status()
    for k, v in status.items():
        if k != 'conditions':
            print(f"   {k}: {v}")
