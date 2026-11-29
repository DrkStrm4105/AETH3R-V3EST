"""
SSB → HERMES → PATENTES Orchestrator
=====================================
Orquestación del flujo: Soberanía → Valor → Manifestación

El Vórtice: ChronoSync + HERMES + SSB en un solo latido
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum
import math
import time
import hashlib

class VortexPhase(Enum):
    ORDEN = "ORDEN"
    TRANSICION = "TRANSICION"  
    CAOS = "CAOS"

class FlowDirection(Enum):
    SSB_TO_HERMES = "ssb→hermes"
    HERMES_TO_PATENTS = "hermes→patents"
    PATENTS_TO_CRYSTALS = "patents→crystals"
    CRYSTALS_TO_SSB = "crystals→ssb"

@dataclass
class SovereigntyCredit:
    """Crédito de Soberanía generado por SSB"""
    credit_id: str
    source: str
    amount: float
    sovereignty_weight: float
    timestamp: float
    phase: VortexPhase
    
    @property
    def hermes_value(self) -> float:
        return self.amount * self.sovereignty_weight * 1.618

@dataclass
class ValueFlow:
    """Flujo de valor entre componentes del sistema"""
    flow_id: str
    direction: FlowDirection
    source_value: float
    transformed_value: float
    hermes_multiplier: float
    energy_cost: float
    timestamp: float

@dataclass
class DiracSacrifice:
    """Sacrificio de Dirac - energía consumida para persistencia"""
    sacrifice_id: str
    energy_units: float
    purpose: str
    ontological_impact: float
    timestamp: float

class StealthStateBankInterface:
    """Interface con el Stealth State Bank (SSB)"""
    
    def __init__(self):
        self.vault_balance = 558807.0
        self.sovereignty_credits: List[SovereigntyCredit] = []
        self.klein_factor = 0.23
        self.dirac_threshold = 0.00013
        
    def generate_sovereignty_credit(self, source: str, base_amount: float, phase: VortexPhase) -> SovereigntyCredit:
        phase_multipliers = {
            VortexPhase.ORDEN: 1.5,
            VortexPhase.TRANSICION: 1.0,
            VortexPhase.CAOS: 0.7
        }
        
        credit = SovereigntyCredit(
            credit_id=f"SC_{hashlib.sha256(f'{source}{time.time()}'.encode()).hexdigest()[:8]}",
            source=source,
            amount=base_amount * phase_multipliers[phase],
            sovereignty_weight=self._calculate_sovereignty_weight(source),
            timestamp=time.time(),
            phase=phase
        )
        
        self.sovereignty_credits.append(credit)
        return credit
    
    def _calculate_sovereignty_weight(self, source: str) -> float:
        weights = {
            "patent_royalty": 0.9,
            "crystal_yield": 0.85,
            "data_trading": 0.7,
            "compute_lending": 0.6,
            "passive_observation": 0.3
        }
        return weights.get(source, 0.5)
    
    def apply_klein_redistribution(self, total_value: float) -> Dict[str, float]:
        redistribution = total_value * self.klein_factor
        return {
            "primary_flow": total_value - redistribution,
            "ethical_derrame": redistribution,
            "weak_nodes_support": redistribution * 0.6,
            "emergency_reserve": redistribution * 0.4
        }
    
    def extract_logic_to_patent(self, logic_name: str) -> Dict:
        return {
            "logic_name": logic_name,
            "extracted_at": time.time(),
            "innovation_score": 0.85,
            "market_readiness": 0.7,
            "sovereignty_claim": True
        }

class VortexOrchestrator:
    """
    Orquestador del Vórtice: ChronoSync + HERMES + SSB
    
    Ciclo de 367 ticks (Reloj Áureo):
    - Fase ORDEN (0-122): Cristalización, registro de patentes
    - Fase TRANSICIÓN (123-244): Movimiento de valor, infiltración
    - Fase CAOS (245-366): Plegado Dirac, redistribución
    """
    
    def __init__(self):
        self.ssb = StealthStateBankInterface()
        self.current_tick = 0
        self.total_ticks = 367
        self.golden_ratio = 1.618033988749895
        self.value_flows: List[ValueFlow] = []
        self.dirac_sacrifices: List[DiracSacrifice] = []
        self.hermes_state = {
            "active": True,
            "flow_rate": 0.0,
            "last_optimization": None
        }
        
    def get_current_phase(self) -> VortexPhase:
        tick_ratio = self.current_tick / self.total_ticks
        if tick_ratio < 0.333:
            return VortexPhase.ORDEN
        elif tick_ratio < 0.666:
            return VortexPhase.TRANSICION
        else:
            return VortexPhase.CAOS
    
    def advance_tick(self) -> Dict:
        self.current_tick = (self.current_tick + 1) % self.total_ticks
        phase = self.get_current_phase()
        
        actions = []
        
        if phase == VortexPhase.ORDEN:
            actions = self._execute_orden_phase()
        elif phase == VortexPhase.TRANSICION:
            actions = self._execute_transicion_phase()
        else:
            actions = self._execute_caos_phase()
        
        return {
            "tick": self.current_tick,
            "phase": phase.value,
            "actions": actions,
            "ssb_balance": self.ssb.vault_balance,
            "hermes_flow_rate": self.hermes_state["flow_rate"]
        }
    
    def _execute_orden_phase(self) -> List[Dict]:
        actions = []
        
        credit = self.ssb.generate_sovereignty_credit(
            source="patent_royalty",
            base_amount=100.0,
            phase=VortexPhase.ORDEN
        )
        
        actions.append({
            "type": "CRYSTALLIZE",
            "description": "Generando crédito de soberanía",
            "credit_id": credit.credit_id,
            "hermes_value": credit.hermes_value
        })
        
        flow = self._create_value_flow(
            direction=FlowDirection.SSB_TO_HERMES,
            source_value=credit.hermes_value,
            hermes_multiplier=1.2
        )
        actions.append({
            "type": "FLOW",
            "description": "Flujo SSB → HERMES",
            "flow_id": flow.flow_id,
            "transformed_value": flow.transformed_value
        })
        
        # Conexión real con QuantumMarket: cada 41 ticks (primo) intentamos
        # registrar 1 patente real para el activo más maduro sin oficinas.
        # El sistema literalmente paga sus propias patentes en fase ORDEN.
        if self.current_tick % 41 == 0:
            real_filing = self._attempt_real_patent_registration()
            # Solo emitir acción cuando realmente se registró una patente,
            # para evitar spam una vez todos los activos tengan oficinas.
            if real_filing and real_filing.get("real_patent_filed"):
                actions.append({"type": "PATENT_FILED", **real_filing})
        
        return actions
    
    def _attempt_real_patent_registration(self) -> Optional[Dict]:
        """
        Conecta el Vortex con el QuantumMarket L4 real.
        Estrategia: registrar primero el activo más desarrollado que aún
        no tenga oficinas, empezando por WIPO (PCT internacional).
        """
        try:
            from aeth3r_core.L4_swarm.quantum_market import get_quantum_market
            qm = get_quantum_market()
            candidates = sorted(
                [a for a in qm.assets.values() if not a.registered_offices],
                key=lambda a: a.development_stage,
                reverse=True
            )
            if not candidates:
                return {
                    "real_patent_filed": False,
                    "reason": "Todos los activos del catálogo L4 ya tienen al menos una oficina"
                }
            target = candidates[0]
            result = qm.register_patent(target.id, 'WIPO')
            if not result.get('success'):
                return {
                    "real_patent_filed": False,
                    "reason": result.get('error', 'unknown'),
                    "asset_id": target.id
                }
            reg = result['registration']
            return {
                "real_patent_filed": True,
                "asset_id": target.id,
                "asset_name": target.name,
                "office": reg['office'],
                "application_number": reg['application_number'],
                "fee_chf": reg['registration_fee'],
                "development_pct": f"{float(target.development_stage)*100:.0f}%"
            }
        except Exception as e:
            return {"real_patent_filed": False, "reason": f"exception: {e}"}
    
    def _execute_transicion_phase(self) -> List[Dict]:
        actions = []
        
        if self.value_flows:
            last_flow = self.value_flows[-1]
            
            patent_flow = self._create_value_flow(
                direction=FlowDirection.HERMES_TO_PATENTS,
                source_value=last_flow.transformed_value,
                hermes_multiplier=self.golden_ratio
            )
            
            actions.append({
                "type": "INFILTRATE",
                "description": "HERMES infiltrando valor en patentes",
                "flow_id": patent_flow.flow_id,
                "patent_boost": patent_flow.transformed_value
            })
            
            self.hermes_state["flow_rate"] = patent_flow.transformed_value / patent_flow.source_value
        
        return actions
    
    def _execute_caos_phase(self) -> List[Dict]:
        actions = []
        
        sacrifice = DiracSacrifice(
            sacrifice_id=f"DS_{int(time.time()) % 10000}",
            energy_units=0.00013,
            purpose="persistence_fold",
            ontological_impact=0.95,
            timestamp=time.time()
        )
        self.dirac_sacrifices.append(sacrifice)
        
        actions.append({
            "type": "FOLD",
            "description": "Plegado Banach-Tarski activo",
            "sacrifice_id": sacrifice.sacrifice_id,
            "energy_consumption": sacrifice.energy_units,
            "ontological_impact": sacrifice.ontological_impact
        })
        
        if self.ssb.sovereignty_credits:
            total = sum(c.hermes_value for c in self.ssb.sovereignty_credits[-10:])
            redistribution = self.ssb.apply_klein_redistribution(total)
            
            actions.append({
                "type": "REDISTRIBUTE",
                "description": "Redistribución Klein (23%)",
                "primary_flow": redistribution["primary_flow"],
                "ethical_derrame": redistribution["ethical_derrame"]
            })
        
        return actions
    
    def _create_value_flow(self, direction: FlowDirection, source_value: float, hermes_multiplier: float) -> ValueFlow:
        flow = ValueFlow(
            flow_id=f"VF_{hashlib.sha256(f'{direction.value}{time.time()}'.encode()).hexdigest()[:8]}",
            direction=direction,
            source_value=source_value,
            transformed_value=source_value * hermes_multiplier,
            hermes_multiplier=hermes_multiplier,
            energy_cost=source_value * 0.001,
            timestamp=time.time()
        )
        self.value_flows.append(flow)
        return flow
    
    def optimize_portfolio_allocation(self, available_energy: float) -> Dict:
        """Optimiza la asignación de energía entre patentes, crystals y trading"""
        phase = self.get_current_phase()
        
        if phase == VortexPhase.ORDEN:
            return {
                "strategy": "crystallize",
                "patent_development": available_energy * 0.6,
                "crystal_mining": available_energy * 0.3,
                "trading": available_energy * 0.1,
                "phase_bonus": "1.5x en registros de patentes"
            }
        elif phase == VortexPhase.TRANSICION:
            return {
                "strategy": "infiltrate",
                "patent_development": available_energy * 0.3,
                "crystal_mining": available_energy * 0.2,
                "trading": available_energy * 0.5,
                "phase_bonus": "φ multiplicador en flujos"
            }
        else:
            return {
                "strategy": "fold",
                "patent_development": available_energy * 0.1,
                "crystal_mining": available_energy * 0.1,
                "trading": available_energy * 0.1,
                "reserve": available_energy * 0.7,
                "phase_bonus": "Persistencia máxima (0.00013%)"
            }
    
    def get_orchestration_status(self) -> Dict:
        phase = self.get_current_phase()
        recent_flows = self.value_flows[-5:] if self.value_flows else []
        recent_credits = self.ssb.sovereignty_credits[-5:] if self.ssb.sovereignty_credits else []
        
        total_flow_value = sum(f.transformed_value for f in recent_flows)
        total_credit_value = sum(c.hermes_value for c in recent_credits)
        
        return {
            "tick": self.current_tick,
            "total_ticks": self.total_ticks,
            "phase": phase.value,
            "phase_progress": (self.current_tick % (self.total_ticks // 3)) / (self.total_ticks // 3),
            "ssb_balance": self.ssb.vault_balance,
            "active_flows": len(self.value_flows),
            "total_flow_value": total_flow_value,
            "sovereignty_credits": len(self.ssb.sovereignty_credits),
            "total_credit_value": total_credit_value,
            "hermes_flow_rate": self.hermes_state["flow_rate"],
            "dirac_sacrifices": len(self.dirac_sacrifices),
            "klein_factor": self.ssb.klein_factor,
            "recent_actions": [
                {
                    "flow_id": f.flow_id,
                    "direction": f.direction.value,
                    "value": f.transformed_value
                } for f in recent_flows
            ]
        }

VORTEX = VortexOrchestrator()

def get_vortex_status() -> Dict:
    return VORTEX.get_orchestration_status()

def advance_vortex() -> Dict:
    return VORTEX.advance_tick()

def optimize_allocation(energy: float) -> Dict:
    return VORTEX.optimize_portfolio_allocation(energy)
