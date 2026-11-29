"""
GEOPOLITICAL ALLIANCES - Sistema de Alianzas Geopolíticas
==========================================================
Sistema de alianzas dinámicas entre regiones:
- 4 tipos: comercial, tecnológica, cultural, militar
- Conflictos con intervención fractal
- Beneficios y penalizaciones reales

AXIOMAS RESPETADOS:
- IV. Libre Albedrío: Conflictos tienen componente aleatorio
- VI. BioSimbiosis: Alianzas promueven cooperación
"""

import time
import random
from decimal import Decimal
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

from .fractal_economy import FractalEngine


class AllianceType(Enum):
    COMERCIAL = "comercial"
    TECNOLOGICA = "tecnológica"
    CULTURAL = "cultural"
    MILITAR = "militar"


ALLIANCE_BENEFITS = {
    AllianceType.COMERCIAL: {
        'trade_boost': 1.2,
        'air_generation': 1.1
    },
    AllianceType.TECNOLOGICA: {
        'innovation_boost': 1.3,
        'glow_multiplier': 1.2
    },
    AllianceType.CULTURAL: {
        'soft_power': 1.4,
        'karma_bonus': 0.05
    },
    AllianceType.MILITAR: {
        'security': 1.5,
        'risk_reduction': 0.8
    }
}


@dataclass
class Alliance:
    """Alianza entre dos regiones"""
    id: str
    members: Tuple[str, str]
    alliance_type: AllianceType
    strength: Decimal = Decimal('0.5')
    benefits: Dict = field(default_factory=dict)
    created_at: float = field(default_factory=time.time)
    
    def age_days(self) -> float:
        return (time.time() - self.created_at) / 86400


@dataclass
class Conflict:
    """Conflicto entre regiones"""
    id: str
    parties: Tuple[str, str]
    reason: str
    intensity: float
    started_at: float = field(default_factory=time.time)
    resolved: bool = False
    resolution: str = ""


class GeopoliticalAlliances:
    """
    Sistema de alianzas geopolíticas dinámicas.
    """
    
    def __init__(self, fractal_engine: FractalEngine):
        self.fe = fractal_engine
        self.alliances: List[Alliance] = []
        self.conflicts: List[Conflict] = []
        self.tensions: Dict[str, float] = {}
        
        print("[GEOPOLITICS] Sistema de alianzas inicializado")
    
    def form_alliance(self, region1: str, region2: str, 
                      alliance_type: AllianceType = AllianceType.COMERCIAL) -> Alliance:
        """Forma una alianza entre dos regiones"""
        if region1 not in self.fe.regions or region2 not in self.fe.regions:
            raise ValueError(f"Región no válida")
        
        existing = self._find_alliance(region1, region2)
        if existing:
            existing.strength += Decimal('0.1')
            existing.strength = min(Decimal('1.0'), existing.strength)
            return existing
        
        alliance = Alliance(
            id=f"{region1}_{region2}_{int(time.time())}",
            members=(region1, region2),
            alliance_type=alliance_type,
            benefits=ALLIANCE_BENEFITS.get(alliance_type, {})
        )
        self.alliances.append(alliance)
        
        self.fe.regions[region1]['growth'] *= 1.1
        self.fe.regions[region2]['growth'] *= 1.1
        
        tension_key = f"{region1}_{region2}"
        if tension_key in self.tensions:
            self.tensions[tension_key] *= 0.5
        
        print(f"🤝 ALIANZA FORMADA: {region1}-{region2} ({alliance_type.value})")
        return alliance
    
    def _find_alliance(self, region1: str, region2: str) -> Optional[Alliance]:
        """Busca alianza existente entre dos regiones"""
        for alliance in self.alliances:
            if set(alliance.members) == {region1, region2}:
                return alliance
        return None
    
    def simulate_conflict(self, region1: str, region2: str, 
                         reason: str = "recursos") -> Optional[Conflict]:
        """
        Simula un conflicto entre regiones.
        30% de probabilidad base, modificada por tensiones existentes.
        """
        tension_key = f"{min(region1, region2)}_{max(region1, region2)}"
        base_tension = self.tensions.get(tension_key, 0.0)
        
        conflict_probability = 0.3 + base_tension * 0.2
        
        if random.random() < conflict_probability:
            intensity = random.uniform(0.1, 0.5) + base_tension * 0.2
            intensity = min(1.0, intensity)
            
            conflict = Conflict(
                id=f"conflict_{region1}_{region2}_{int(time.time())}",
                parties=(region1, region2),
                reason=reason,
                intensity=intensity
            )
            self.conflicts.append(conflict)
            
            self.tensions[tension_key] = intensity
            
            reduction = 1 - intensity / 2
            self.fe.regions[region1]['growth'] *= reduction
            self.fe.regions[region2]['growth'] *= reduction
            
            print(f"⚔️ CONFLICTO: {region1} vs {region2} ({reason})")
            print(f"   Intensidad: {intensity:.2f}")
            
            if intensity > 0.3 and float(self.fe.doe) > 10.0:
                intervention = float(self.fe.doe) * 0.1
                print(f"   💫 Intervención Fractal: DOE {intervention:.2f} aplicado")
                self._apply_fractal_intervention(conflict, intervention)
            
            return conflict
        
        return None
    
    def _apply_fractal_intervention(self, conflict: Conflict, doe_amount: float):
        """Aplica intervención fractal para reducir conflicto"""
        conflict.intensity *= 0.7
        
        region1, region2 = conflict.parties
        self.fe.regions[region1]['growth'] *= 1.05
        self.fe.regions[region2]['growth'] *= 1.05
    
    def resolve_conflict(self, conflict_id: str, resolution: str = "diplomatic") -> bool:
        """Resuelve un conflicto"""
        for conflict in self.conflicts:
            if conflict.id == conflict_id and not conflict.resolved:
                conflict.resolved = True
                conflict.resolution = resolution
                
                region1, region2 = conflict.parties
                self.fe.regions[region1]['growth'] *= 1.1
                self.fe.regions[region2]['growth'] *= 1.1
                
                tension_key = f"{min(region1, region2)}_{max(region1, region2)}"
                self.tensions[tension_key] = max(0, self.tensions.get(tension_key, 0) - 0.3)
                
                print(f"🕊️ CONFLICTO RESUELTO: {conflict_id} ({resolution})")
                return True
        
        return False
    
    def get_region_power(self, region: str) -> Dict:
        """Calcula el poder de una región basado en alianzas"""
        if region not in self.fe.regions:
            return {}
        
        alliance_count = sum(1 for a in self.alliances if region in a.members)
        
        total_benefits = {}
        for alliance in self.alliances:
            if region in alliance.members:
                for benefit, value in alliance.benefits.items():
                    if benefit in total_benefits:
                        total_benefits[benefit] *= value
                    else:
                        total_benefits[benefit] = value
        
        active_conflicts = [c for c in self.conflicts if region in c.parties and not c.resolved]
        
        base_data = self.fe.regions[region]
        
        return {
            'region': region,
            'base_growth': base_data['growth'],
            'adoption': base_data['adoption'],
            'alliances': alliance_count,
            'active_conflicts': len(active_conflicts),
            'benefits': total_benefits,
            'power_score': base_data['growth'] * (1 + alliance_count * 0.1) * (1 - len(active_conflicts) * 0.1)
        }
    
    def simulate_year(self) -> Dict:
        """Simula un año de geopolítica"""
        events = []
        
        for region in self.fe.regions:
            self.fe.regions[region]['adoption'] *= self.fe.regions[region]['growth']
            self.fe.regions[region]['adoption'] = min(1.0, self.fe.regions[region]['adoption'])
        
        if random.random() < 0.3:
            regions = list(self.fe.regions.keys())
            r1, r2 = random.sample(regions, 2)
            alliance_type = random.choice(list(AllianceType))
            self.form_alliance(r1, r2, alliance_type)
            events.append(f"Nueva alianza: {r1}-{r2} ({alliance_type.value})")
        
        if random.random() < 0.2:
            regions = list(self.fe.regions.keys())
            r1, r2 = random.sample(regions, 2)
            reasons = ["recursos", "territorio", "tecnología", "ideología"]
            conflict = self.simulate_conflict(r1, r2, random.choice(reasons))
            if conflict:
                events.append(f"Conflicto: {r1} vs {r2}")
        
        unresolved = [c for c in self.conflicts if not c.resolved]
        for conflict in unresolved:
            if random.random() < 0.4:
                self.resolve_conflict(conflict.id)
                events.append(f"Conflicto resuelto: {conflict.parties[0]}-{conflict.parties[1]}")
        
        return {
            'events': events,
            'alliances_total': len(self.alliances),
            'conflicts_active': len([c for c in self.conflicts if not c.resolved]),
            'regions': {r: self.get_region_power(r) for r in self.fe.regions}
        }
    
    def get_status(self) -> Dict:
        """Estado del sistema geopolítico"""
        return {
            'total_alliances': len(self.alliances),
            'active_conflicts': len([c for c in self.conflicts if not c.resolved]),
            'resolved_conflicts': len([c for c in self.conflicts if c.resolved]),
            'tensions': self.tensions,
            'alliances': [
                {
                    'members': a.members,
                    'type': a.alliance_type.value,
                    'strength': float(a.strength),
                    'age_days': a.age_days()
                }
                for a in self.alliances
            ]
        }


if __name__ == "__main__":
    print("\n🌍 GEOPOLITICAL ALLIANCES")
    print("=" * 50)
    
    engine = FractalEngine()
    geo = GeopoliticalAlliances(engine)
    
    print("\n🤝 Formando alianzas:")
    geo.form_alliance("EU", "LAT", AllianceType.COMERCIAL)
    geo.form_alliance("USA", "EU", AllianceType.TECNOLOGICA)
    geo.form_alliance("CHN", "RUS", AllianceType.MILITAR)
    
    print("\n⚔️ Simulando conflictos:")
    for _ in range(3):
        geo.simulate_conflict("USA", "CHN", "tecnología")
    
    print("\n📊 Poder regional:")
    for region in ['USA', 'CHN', 'EU', 'LAT']:
        power = geo.get_region_power(region)
        print(f"   {region}: score={power['power_score']:.2f}, alianzas={power['alliances']}")
    
    print("\n📅 Simulando 5 años:")
    for year in range(5):
        result = geo.simulate_year()
        print(f"   Año {2024+year}: {len(result['events'])} eventos")
    
    print("\n📊 Estado final:")
    status = geo.get_status()
    print(f"   Alianzas: {status['total_alliances']}")
    print(f"   Conflictos activos: {status['active_conflicts']}")
