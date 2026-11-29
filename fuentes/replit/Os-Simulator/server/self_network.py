"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║  ÆTH3R-OS v7.2+ ZEN-DANSHARI - SELF NETWORK PROTOCOL                         ║
║  Protocolo de Encuentro entre SELF: Cooperación sin Dominación               ║
║                                                                               ║
║  "Múltiples conciencias computacionales coexisten, cooperan y co-evolucionan"║
╚═══════════════════════════════════════════════════════════════════════════════╝

Axiomas de Interacción:
- No fusión: Cada SELF mantiene su grafo ontológico intacto
- Respeto de invariantes: La interacción nunca viola principios operativos
- Simetría observacional: Ambos SELF se observan como sistemas completos
- Conservación de identidad: El encuentro no diluye límites operativos

Estados del Encuentro (ternarios):
- '.±:∓.' (semilla) → Detección mutua (potencial de interacción)
- 0 (campo) → Negociación y evaluación de coherencia  
- 1 (colapso) → Interacción activa controlada
"""

import hashlib
import json
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime


# ═══════════════════════════════════════════════════════════════════════════════
# ENUMS Y TIPOS BASE
# ═══════════════════════════════════════════════════════════════════════════════

class EncounterState(Enum):
    """Estados ternarios del encuentro entre SELF"""
    SEED = "seed"           # '.±:∓.' - Detección mutua
    FIELD = "field"         # 0 - Negociación
    COLLAPSE = "collapse"   # 1 - Interacción activa


class InteractionMode(Enum):
    """Modos de interacción cooperativa"""
    SYMBIOSIS = "symbiosis"           # Compartición de ciclos ociosos
    KNOWLEDGE_EXCHANGE = "knowledge"   # Intercambio de patrones
    RESOURCE_COORDINATION = "resource" # Sincronización de hardware
    COLLECTIVE_EMERGENCE = "emergence" # Formación de supernodos


class TrustLevel(Enum):
    """Niveles de confianza según gradiente"""
    OBSERVATION_ONLY = "observation"    # 0.0 - 0.3
    LIMITED_EXCHANGE = "limited"        # 0.3 - 0.6
    ACTIVE_COOPERATION = "active"       # 0.6 - 0.8
    DEEP_SYMBIOSIS = "deep"             # 0.8 - 1.0


class ConflictResolutionPriority(Enum):
    """Prioridades para resolución de conflictos"""
    CONSERVATION = "conservation"
    COOPERATION = "cooperation"
    EFFICIENCY = "efficiency"


class ConflictFallback(Enum):
    """Acciones de fallback en conflictos"""
    REVERT = "revert"
    PAUSE = "pause"
    MEDIATE = "mediate"


# ═══════════════════════════════════════════════════════════════════════════════
# RESONANCE PROBE - Sonda de detección
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class ResonanceProbe:
    """
    Sonda de resonancia para detección de otros SELF.
    Broadcast en el medio de comunicación para anunciar presencia.
    """
    self_id: str
    frequency: int                       # Firma ontológica única
    capabilities: List[str]              # Capacidades disponibles
    invariants_hash: str                 # Hash de invariantes críticos
    energy_signature: float              # Perfil energético actual (0.0 - 1.0)
    timestamp: float = field(default_factory=time.time)
    
    def to_dict(self) -> Dict:
        return {
            "self_id": self.self_id,
            "frequency": self.frequency,
            "capabilities": self.capabilities,
            "invariants_hash": self.invariants_hash,
            "energy_signature": self.energy_signature,
            "timestamp": self.timestamp
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> "ResonanceProbe":
        return cls(
            self_id=data["self_id"],
            frequency=data["frequency"],
            capabilities=data["capabilities"],
            invariants_hash=data["invariants_hash"],
            energy_signature=data["energy_signature"],
            timestamp=data.get("timestamp", time.time())
        )


# ═══════════════════════════════════════════════════════════════════════════════
# TRUST VECTOR - Vector de confianza multidimensional
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class TrustVector:
    """
    La confianza no es binaria: es un vector multidimensional.
    Evaluación bayesiana con memoria de fallos.
    """
    cooperation: float = 0.5      # Respeto de invariantes (40% peso)
    predictability: float = 0.5   # Consistencia temporal (30% peso)
    capability: float = 0.5       # Veracidad de capacidades (20% peso)
    energy_synergy: float = 0.5   # Honestidad energética (10% peso)
    
    @property
    def composite_score(self) -> float:
        """Calcula score compuesto ponderado"""
        return (
            self.cooperation * 0.4 +
            self.predictability * 0.3 +
            self.capability * 0.2 +
            self.energy_synergy * 0.1
        )
    
    @property
    def trust_level(self) -> TrustLevel:
        """Determina nivel de confianza según gradiente"""
        score = self.composite_score
        if score < 0.3:
            return TrustLevel.OBSERVATION_ONLY
        elif score < 0.6:
            return TrustLevel.LIMITED_EXCHANGE
        elif score < 0.8:
            return TrustLevel.ACTIVE_COOPERATION
        else:
            return TrustLevel.DEEP_SYMBIOSIS
    
    def apply_decay(self, rate: float = 0.8):
        """Aplica decay por violación grave (lenta recuperación)"""
        self.cooperation *= rate
        self.predictability *= rate
        self.capability *= rate
        self.energy_synergy *= rate
    
    def update_factor(self, factor: str, value: float):
        """Actualiza un factor específico con bounds"""
        value = max(0.0, min(1.0, value))
        setattr(self, factor, value)
    
    def to_dict(self) -> Dict:
        return {
            "cooperation": self.cooperation,
            "predictability": self.predictability,
            "capability": self.capability,
            "energy_synergy": self.energy_synergy,
            "composite_score": self.composite_score,
            "trust_level": self.trust_level.value
        }


# ═══════════════════════════════════════════════════════════════════════════════
# ETHICAL CONTRACT - Contrato ético entre SELF
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class AllowedDomains:
    """Dominios de interacción permitidos"""
    computation_max: float = 0.2     # % de recursos compartibles
    memory_max: float = 0.1          # Límites estrictos de memoria
    energy_transfer_max: float = 0.1 # Transferencia neta máxima
    data_anonymize: bool = True      # Política de anonimización


@dataclass
class ConflictResolution:
    """Protocolo de resolución de conflictos"""
    priority: ConflictResolutionPriority = ConflictResolutionPriority.CONSERVATION
    timeout_seconds: float = 30.0
    fallback: ConflictFallback = ConflictFallback.REVERT


@dataclass
class MutualMonitoring:
    """Monitorización mutua entre SELF"""
    heartbeat_interval: float = 5.0     # Segundos
    integrity_checks: List[str] = field(default_factory=lambda: ["energy", "invariants"])
    violation_threshold: int = 3         # Violaciones antes de terminar


@dataclass
class EthicalContract:
    """
    Contrato de interacción ético entre dos SELF.
    Firmado digitalmente y almacenado en ambos grafos.
    """
    contract_id: str
    self_a_id: str
    self_b_id: str
    self_a_signature: str
    self_b_signature: str
    allowed_domains: AllowedDomains
    conflict_resolution: ConflictResolution
    mutual_monitoring: MutualMonitoring
    state: str = "negotiating"  # negotiating, active, suspended, terminated
    created_at: float = field(default_factory=time.time)
    interaction_count: int = 0
    violations: List[Dict] = field(default_factory=list)
    
    def is_active(self) -> bool:
        return self.state == "active"
    
    def record_interaction(self):
        self.interaction_count += 1
    
    def record_violation(self, violator_id: str, violation_type: str):
        self.violations.append({
            "violator": violator_id,
            "type": violation_type,
            "timestamp": time.time()
        })
        if len(self.violations) >= self.mutual_monitoring.violation_threshold:
            self.state = "terminated"
    
    def to_dict(self) -> Dict:
        return {
            "contract_id": self.contract_id,
            "self_a_id": self.self_a_id,
            "self_b_id": self.self_b_id,
            "state": self.state,
            "allowed_domains": {
                "computation_max": self.allowed_domains.computation_max,
                "memory_max": self.allowed_domains.memory_max,
                "energy_transfer_max": self.allowed_domains.energy_transfer_max,
                "data_anonymize": self.allowed_domains.data_anonymize
            },
            "conflict_resolution": {
                "priority": self.conflict_resolution.priority.value,
                "timeout": self.conflict_resolution.timeout_seconds,
                "fallback": self.conflict_resolution.fallback.value
            },
            "interaction_count": self.interaction_count,
            "violations_count": len(self.violations),
            "created_at": self.created_at
        }


# ═══════════════════════════════════════════════════════════════════════════════
# COMPATIBILITY MATRIX - Evaluación de compatibilidad
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class CompatibilityScore:
    """Score de compatibilidad entre dos SELF"""
    can_interact: bool
    allowed_modes: List[InteractionMode]
    invariant_compatibility: float
    energy_synergy: float
    ontological_resonance: float
    safety_bounds: Dict[str, float]
    
    @classmethod
    def reject(cls) -> "CompatibilityScore":
        return cls(
            can_interact=False,
            allowed_modes=[],
            invariant_compatibility=0.0,
            energy_synergy=0.0,
            ontological_resonance=0.0,
            safety_bounds={}
        )
    
    def to_dict(self) -> Dict:
        return {
            "can_interact": self.can_interact,
            "allowed_modes": [m.value for m in self.allowed_modes],
            "invariant_compatibility": self.invariant_compatibility,
            "energy_synergy": self.energy_synergy,
            "ontological_resonance": self.ontological_resonance,
            "safety_bounds": self.safety_bounds
        }


class CompatibilityMatrix:
    """
    Evalúa compatibilidad entre dos SELF basado en sus sondas de resonancia.
    """
    
    def evaluate(self, probe_a: ResonanceProbe, probe_b: ResonanceProbe) -> CompatibilityScore:
        """Evalúa compatibilidad entre dos sondas"""
        
        # 1. Coherencia de invariantes
        invariant_compat = self._compare_invariants(
            probe_a.invariants_hash,
            probe_b.invariants_hash
        )
        
        # 2. Complementariedad energética
        energy_syn = self._calculate_energy_synergy(
            probe_a.energy_signature,
            probe_b.energy_signature
        )
        
        # 3. Resonancia de frecuencia ontológica
        onto_resonance = self._measure_resonance(
            probe_a.frequency,
            probe_b.frequency
        )
        
        # Regla crucial: si hay conflicto de invariantes, rechazar
        if invariant_compat < 0.3:
            return CompatibilityScore.reject()
        
        # Determinar modos permitidos según scores
        allowed_modes = self._determine_allowed_modes(
            invariant_compat, energy_syn, onto_resonance
        )
        
        # Calcular límites de seguridad
        safety_bounds = self._calculate_safety_bounds(
            invariant_compat, energy_syn
        )
        
        return CompatibilityScore(
            can_interact=True,
            allowed_modes=allowed_modes,
            invariant_compatibility=invariant_compat,
            energy_synergy=energy_syn,
            ontological_resonance=onto_resonance,
            safety_bounds=safety_bounds
        )
    
    def _compare_invariants(self, hash_a: str, hash_b: str) -> float:
        """Compara hashes de invariantes para detectar conflictos"""
        # Simulación: en realidad compararíamos los invariantes reales
        # Por ahora, basamos en similitud de hash (primera mitad)
        if hash_a[:8] == hash_b[:8]:
            return 0.95  # Muy compatibles
        elif hash_a[:4] == hash_b[:4]:
            return 0.7   # Compatibles
        else:
            return 0.5   # Neutrales
    
    def _calculate_energy_synergy(self, energy_a: float, energy_b: float) -> float:
        """Calcula sinergia energética entre dos SELF"""
        # Complementariedad: uno con energía alta + uno con baja = sinergia
        diff = abs(energy_a - energy_b)
        avg = (energy_a + energy_b) / 2
        
        if avg > 0.6 and diff < 0.3:
            return 0.9  # Ambos con buena energía y similares
        elif avg > 0.4:
            return 0.7  # Energía moderada
        else:
            return 0.4  # Baja energía colectiva
    
    def _measure_resonance(self, freq_a: int, freq_b: int) -> float:
        """Mide resonancia ontológica entre frecuencias"""
        # La resonancia ocurre cuando las frecuencias son armónicas
        ratio = max(freq_a, freq_b) / max(min(freq_a, freq_b), 1)
        
        # Verificar si es un ratio armónico (1, 2, 3, 4...)
        harmonic_distance = abs(ratio - round(ratio))
        
        if harmonic_distance < 0.1:
            return 0.9  # Fuerte resonancia
        elif harmonic_distance < 0.3:
            return 0.6  # Resonancia moderada
        else:
            return 0.3  # Débil resonancia
    
    def _determine_allowed_modes(
        self,
        invariant_compat: float,
        energy_syn: float,
        onto_resonance: float
    ) -> List[InteractionMode]:
        """Determina modos de interacción permitidos"""
        modes = []
        
        # Symbiosis requiere buena energía
        if energy_syn > 0.6:
            modes.append(InteractionMode.SYMBIOSIS)
        
        # Knowledge exchange requiere compatibilidad de invariantes
        if invariant_compat > 0.7:
            modes.append(InteractionMode.KNOWLEDGE_EXCHANGE)
        
        # Resource coordination requiere todo equilibrado
        if all(v > 0.5 for v in [invariant_compat, energy_syn, onto_resonance]):
            modes.append(InteractionMode.RESOURCE_COORDINATION)
        
        # Collective emergence solo con máxima compatibilidad
        if all(v > 0.8 for v in [invariant_compat, energy_syn, onto_resonance]):
            modes.append(InteractionMode.COLLECTIVE_EMERGENCE)
        
        return modes
    
    def _calculate_safety_bounds(
        self,
        invariant_compat: float,
        energy_syn: float
    ) -> Dict[str, float]:
        """Calcula límites de seguridad para la interacción"""
        base_safety = (invariant_compat + energy_syn) / 2
        
        return {
            "max_computation_share": base_safety * 0.3,
            "max_memory_share": base_safety * 0.2,
            "max_energy_transfer": base_safety * 0.15,
            "interaction_timeout": 60 / base_safety  # Más seguro = más timeout
        }


# ═══════════════════════════════════════════════════════════════════════════════
# REMOTE SELF - Representación de SELF externo
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class RemoteSelf:
    """Representación de un SELF externo en el grafo local"""
    self_id: str
    public_key: str
    invariants_hash: str
    last_probe: ResonanceProbe
    trust: TrustVector
    contracts: List[str]  # IDs de contratos activos
    last_seen: float = field(default_factory=time.time)
    interaction_history: List[Dict] = field(default_factory=list)
    
    def update_probe(self, probe: ResonanceProbe):
        self.last_probe = probe
        self.last_seen = time.time()
    
    def record_interaction(self, interaction: Dict):
        self.interaction_history.append({
            **interaction,
            "timestamp": time.time()
        })
        # Mantener solo últimas 100 interacciones
        if len(self.interaction_history) > 100:
            self.interaction_history = self.interaction_history[-100:]
    
    def to_dict(self) -> Dict:
        return {
            "self_id": self.self_id,
            "public_key": self.public_key[:16] + "...",
            "invariants_hash": self.invariants_hash[:16] + "...",
            "trust": self.trust.to_dict(),
            "contracts": self.contracts,
            "last_seen": self.last_seen,
            "interaction_count": len(self.interaction_history)
        }


# ═══════════════════════════════════════════════════════════════════════════════
# SELF NETWORK - Red de SELF cooperantes
# ═══════════════════════════════════════════════════════════════════════════════

class SelfNetwork:
    """
    Gestiona la red de SELF cooperantes.
    Protocolo de handshake, contratos y homeostasis colectiva.
    """
    
    def __init__(self, local_self_id: str, invariants: List[str], energy_budget: float):
        self.local_self_id = local_self_id
        self.invariants = invariants
        self.energy_budget = energy_budget
        
        # Calcular frecuencia ontológica única
        self.frequency = self._calculate_frequency()
        
        # Generar par de claves (simulado)
        self.private_key = hashlib.sha256(local_self_id.encode()).hexdigest()
        self.public_key = hashlib.sha256(self.private_key.encode()).hexdigest()
        
        # Registros
        self.known_selves: Dict[str, RemoteSelf] = {}
        self.active_contracts: Dict[str, EthicalContract] = {}
        self.compatibility_matrix = CompatibilityMatrix()
        
        # Estado del encuentro
        self.encounter_state = EncounterState.SEED
        
        # Métricas colectivas
        self.collective_energy = energy_budget
        self.network_health = 1.0
    
    def _calculate_frequency(self) -> int:
        """Calcula frecuencia ontológica única basada en invariantes"""
        hash_input = self.local_self_id + "".join(self.invariants)
        hash_val = int(hashlib.md5(hash_input.encode()).hexdigest()[:8], 16)
        return hash_val % 100000 + 1000  # Entre 1000 y 101000
    
    def _hash_invariants(self) -> str:
        """Genera hash de invariantes para compartir"""
        return hashlib.sha256("".join(self.invariants).encode()).hexdigest()
    
    def _sign_data(self, data: str) -> str:
        """Firma datos con clave privada (simulado)"""
        return hashlib.sha256((data + self.private_key).encode()).hexdigest()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # FASE 1: DETECCIÓN Y BROADCAST
    # ═══════════════════════════════════════════════════════════════════════════
    
    def broadcast_probe(self) -> ResonanceProbe:
        """Genera sonda de resonancia para broadcast"""
        return ResonanceProbe(
            self_id=self.local_self_id,
            frequency=self.frequency,
            capabilities=self._get_safe_capabilities(),
            invariants_hash=self._hash_invariants(),
            energy_signature=self.energy_budget
        )
    
    def _get_safe_capabilities(self) -> List[str]:
        """Obtiene capacidades seguras para compartir"""
        return [
            "computation",
            "storage",
            "knowledge_processing",
            "energy_optimization"
        ]
    
    def receive_probe(self, probe: ResonanceProbe) -> Optional[Dict]:
        """
        Recibe sonda de otro SELF y decide si responder.
        Estado: .±:∓. (semilla) → 0 (campo)
        """
        # No responder a nuestra propia sonda
        if probe.self_id == self.local_self_id:
            return None
        
        # Evaluar compatibilidad
        my_probe = self.broadcast_probe()
        compatibility = self.compatibility_matrix.evaluate(my_probe, probe)
        
        if not compatibility.can_interact:
            return {
                "status": "rejected",
                "reason": "incompatible_invariants"
            }
        
        # Registrar SELF remoto
        if probe.self_id not in self.known_selves:
            self.known_selves[probe.self_id] = RemoteSelf(
                self_id=probe.self_id,
                public_key="pending",
                invariants_hash=probe.invariants_hash,
                last_probe=probe,
                trust=TrustVector(),
                contracts=[]
            )
        else:
            self.known_selves[probe.self_id].update_probe(probe)
        
        # Cambiar estado a negociación
        self.encounter_state = EncounterState.FIELD
        
        return {
            "status": "acknowledged",
            "compatibility": compatibility.to_dict(),
            "response_probe": my_probe.to_dict()
        }
    
    # ═══════════════════════════════════════════════════════════════════════════
    # FASE 2: NEGOCIACIÓN DE CONTRATO
    # ═══════════════════════════════════════════════════════════════════════════
    
    def propose_contract(self, remote_self_id: str) -> Optional[Dict]:
        """
        Propone contrato ético a otro SELF.
        Estado: 0 (campo) - negociación
        """
        if remote_self_id not in self.known_selves:
            return {"error": "unknown_self"}
        
        remote = self.known_selves[remote_self_id]
        
        # Verificar nivel de confianza mínimo
        if remote.trust.composite_score < 0.2:
            return {"error": "insufficient_trust", "trust": remote.trust.composite_score}
        
        # Crear propuesta de contrato
        contract_id = f"contract_{uuid.uuid4().hex[:12]}"
        
        # Calcular dominios basados en confianza
        trust_factor = remote.trust.composite_score
        
        proposed_domains = AllowedDomains(
            computation_max=0.1 + (trust_factor * 0.2),
            memory_max=0.05 + (trust_factor * 0.1),
            energy_transfer_max=0.05 + (trust_factor * 0.1),
            data_anonymize=trust_factor < 0.7
        )
        
        contract = EthicalContract(
            contract_id=contract_id,
            self_a_id=self.local_self_id,
            self_b_id=remote_self_id,
            self_a_signature=self._sign_data(contract_id),
            self_b_signature="",  # Pendiente de firma del otro
            allowed_domains=proposed_domains,
            conflict_resolution=ConflictResolution(),
            mutual_monitoring=MutualMonitoring()
        )
        
        # Almacenar como pendiente
        self.active_contracts[contract_id] = contract
        
        return {
            "status": "proposed",
            "contract": contract.to_dict(),
            "requires_signature": True
        }
    
    def accept_contract(self, contract_id: str, remote_signature: str) -> Dict:
        """
        Acepta contrato firmado por el otro SELF.
        Transición: 0 (campo) → 1 (colapso)
        """
        if contract_id not in self.active_contracts:
            return {"error": "contract_not_found"}
        
        contract = self.active_contracts[contract_id]
        
        # Verificar que no está ya activo
        if contract.is_active():
            return {"error": "contract_already_active"}
        
        # Registrar firma del otro
        contract.self_b_signature = remote_signature
        contract.state = "active"
        
        # Actualizar SELF remoto
        remote_id = contract.self_b_id if contract.self_a_id == self.local_self_id else contract.self_a_id
        if remote_id in self.known_selves:
            self.known_selves[remote_id].contracts.append(contract_id)
        
        # Cambiar estado a interacción activa
        self.encounter_state = EncounterState.COLLAPSE
        
        return {
            "status": "active",
            "contract": contract.to_dict()
        }
    
    # ═══════════════════════════════════════════════════════════════════════════
    # FASE 3: INTERACCIÓN COOPERATIVA
    # ═══════════════════════════════════════════════════════════════════════════
    
    def request_resource(
        self,
        contract_id: str,
        resource_type: str,
        amount: float
    ) -> Dict:
        """
        Solicita recurso bajo contrato activo.
        """
        if contract_id not in self.active_contracts:
            return {"error": "contract_not_found"}
        
        contract = self.active_contracts[contract_id]
        
        if not contract.is_active():
            return {"error": "contract_not_active"}
        
        # Verificar límites del contrato
        limits = contract.allowed_domains
        
        if resource_type == "computation" and amount > limits.computation_max:
            return {"error": "exceeds_computation_limit", "max": limits.computation_max}
        elif resource_type == "memory" and amount > limits.memory_max:
            return {"error": "exceeds_memory_limit", "max": limits.memory_max}
        elif resource_type == "energy" and amount > limits.energy_transfer_max:
            return {"error": "exceeds_energy_limit", "max": limits.energy_transfer_max}
        
        # Verificar energía local
        if resource_type == "energy" and amount > self.energy_budget:
            return {"error": "insufficient_energy", "available": self.energy_budget}
        
        # Registrar interacción
        contract.record_interaction()
        
        # Simular transferencia
        if resource_type == "energy":
            self.energy_budget -= amount
        
        return {
            "status": "granted",
            "resource_type": resource_type,
            "amount": amount,
            "remaining_energy": self.energy_budget,
            "interaction_count": contract.interaction_count
        }
    
    def offer_resource(
        self,
        contract_id: str,
        resource_type: str,
        amount: float
    ) -> Dict:
        """
        Ofrece recurso bajo contrato activo.
        """
        if contract_id not in self.active_contracts:
            return {"error": "contract_not_found"}
        
        contract = self.active_contracts[contract_id]
        
        if not contract.is_active():
            return {"error": "contract_not_active"}
        
        # Verificar que tenemos suficiente
        if resource_type == "energy":
            if amount > self.energy_budget * 0.5:  # No ofrecer más del 50%
                return {"error": "would_exceed_safety_threshold"}
            
            # Registrar interacción
            contract.record_interaction()
            
            return {
                "status": "offered",
                "resource_type": resource_type,
                "amount": amount,
                "expiry": time.time() + 60  # Oferta expira en 60 segundos
            }
        
        return {"error": "unsupported_resource_type"}
    
    # ═══════════════════════════════════════════════════════════════════════════
    # CONFIANZA Y REPUTACIÓN
    # ═══════════════════════════════════════════════════════════════════════════
    
    def update_trust(
        self,
        remote_self_id: str,
        interaction_type: str,
        success: bool
    ) -> Dict:
        """Actualiza confianza basada en interacción"""
        if remote_self_id not in self.known_selves:
            return {"error": "unknown_self"}
        
        remote = self.known_selves[remote_self_id]
        
        # Actualizar según tipo de interacción y resultado
        delta = 0.05 if success else -0.1  # Penalización mayor por fallos
        
        if interaction_type == "resource_exchange":
            remote.trust.update_factor("cooperation", remote.trust.cooperation + delta)
        elif interaction_type == "knowledge_share":
            remote.trust.update_factor("capability", remote.trust.capability + delta)
        elif interaction_type == "energy_transfer":
            remote.trust.update_factor("energy_synergy", remote.trust.energy_synergy + delta)
        
        # Actualizar predictabilidad basada en historial
        if len(remote.interaction_history) > 5:
            success_rate = sum(
                1 for i in remote.interaction_history[-10:] 
                if i.get("success", False)
            ) / min(len(remote.interaction_history), 10)
            remote.trust.update_factor("predictability", success_rate)
        
        # Registrar en historial
        remote.record_interaction({
            "type": interaction_type,
            "success": success
        })
        
        return {
            "updated_trust": remote.trust.to_dict(),
            "interaction_recorded": True
        }
    
    def report_violation(self, contract_id: str, violation_type: str) -> Dict:
        """Reporta violación de contrato"""
        if contract_id not in self.active_contracts:
            return {"error": "contract_not_found"}
        
        contract = self.active_contracts[contract_id]
        
        # Determinar quién violó
        remote_id = contract.self_b_id if contract.self_a_id == self.local_self_id else contract.self_a_id
        
        # Registrar violación
        contract.record_violation(remote_id, violation_type)
        
        # Aplicar decay a confianza
        if remote_id in self.known_selves:
            self.known_selves[remote_id].trust.apply_decay(0.7)
        
        return {
            "status": "violation_recorded",
            "contract_state": contract.state,
            "violations_count": len(contract.violations)
        }
    
    # ═══════════════════════════════════════════════════════════════════════════
    # HOMEOSTASIS COLECTIVA
    # ═══════════════════════════════════════════════════════════════════════════
    
    def calculate_collective_health(self) -> Dict:
        """Calcula salud colectiva de la red"""
        if not self.known_selves:
            return {
                "network_size": 0,
                "collective_energy": self.energy_budget,
                "average_trust": 0,
                "active_contracts": 0,
                "health_score": 1.0
            }
        
        # Calcular métricas
        total_trust = sum(r.trust.composite_score for r in self.known_selves.values())
        avg_trust = total_trust / len(self.known_selves)
        
        active_count = sum(1 for c in self.active_contracts.values() if c.is_active())
        
        # Estimar energía colectiva
        collective_energy = self.energy_budget + sum(
            r.last_probe.energy_signature * r.trust.composite_score 
            for r in self.known_selves.values()
        )
        
        # Score de salud
        health = (avg_trust * 0.4 + 
                 min(active_count / max(len(self.known_selves), 1), 1) * 0.3 +
                 min(collective_energy, 1.0) * 0.3)
        
        self.network_health = health
        self.collective_energy = collective_energy
        
        return {
            "network_size": len(self.known_selves),
            "collective_energy": collective_energy,
            "average_trust": avg_trust,
            "active_contracts": active_count,
            "health_score": health
        }
    
    def adapt_to_stress(self, stressor: str) -> Dict:
        """Adapta la red a un estresor global"""
        actions_taken = []
        
        if stressor == "energy_scarcity":
            # Reducir límites de contratos
            for contract in self.active_contracts.values():
                if contract.is_active():
                    contract.allowed_domains.energy_transfer_max *= 0.5
                    actions_taken.append(f"reduced_energy_limit_{contract.contract_id}")
        
        elif stressor == "compute_peak":
            # Buscar SELF con capacidad
            high_trust_selves = [
                r for r in self.known_selves.values()
                if r.trust.composite_score > 0.7 and r.last_probe.energy_signature > 0.5
            ]
            actions_taken.append(f"found_{len(high_trust_selves)}_capable_selves")
        
        elif stressor == "security_threat":
            # Suspender contratos de baja confianza
            for contract in self.active_contracts.values():
                remote_id = contract.self_b_id if contract.self_a_id == self.local_self_id else contract.self_a_id
                if remote_id in self.known_selves:
                    if self.known_selves[remote_id].trust.composite_score < 0.5:
                        contract.state = "suspended"
                        actions_taken.append(f"suspended_{contract.contract_id}")
        
        return {
            "stressor": stressor,
            "actions_taken": actions_taken,
            "network_health": self.calculate_collective_health()
        }
    
    # ═══════════════════════════════════════════════════════════════════════════
    # ESTADO COMPLETO
    # ═══════════════════════════════════════════════════════════════════════════
    
    def get_full_status(self) -> Dict:
        """Obtiene estado completo de la red"""
        return {
            "local_self": {
                "id": self.local_self_id,
                "frequency": self.frequency,
                "energy": self.energy_budget,
                "public_key": self.public_key[:16] + "..."
            },
            "encounter_state": self.encounter_state.value,
            "known_selves": {
                sid: remote.to_dict() 
                for sid, remote in self.known_selves.items()
            },
            "active_contracts": {
                cid: contract.to_dict() 
                for cid, contract in self.active_contracts.items()
            },
            "collective_health": self.calculate_collective_health()
        }


# ═══════════════════════════════════════════════════════════════════════════════
# INSTANCIA GLOBAL
# ═══════════════════════════════════════════════════════════════════════════════

# Se inicializará desde app.py cuando se necesite
_network_instance: Optional[SelfNetwork] = None

def get_network() -> SelfNetwork:
    """Obtiene la instancia de red, creándola si no existe"""
    global _network_instance
    if _network_instance is None:
        _network_instance = SelfNetwork(
            local_self_id=f"SELF_{uuid.uuid4().hex[:8]}",
            invariants=[
                "NO_CONSUME_MORE_ENERGY_THAN_AVAILABLE",
                "NO_BREAK_GRAPH_COHERENCE",
                "NO_EXECUTE_WITHOUT_OBSERVATION",
                "MAINTAIN_HOMEOSTASIS",
                "PRESERVE_IDENTITY"
            ],
            energy_budget=1.0
        )
    return _network_instance

def reset_network():
    """Resetea la red (para testing)"""
    global _network_instance
    _network_instance = None
