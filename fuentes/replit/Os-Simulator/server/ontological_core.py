"""
ÆTH3R-OS ONTOLOGICAL CORE v7.2+
================================
Implementación del Metakernel Ontológico con:
- OntologicalNode: estructura universal entre módulos
- Triadic Dispatcher: motor de transiciones de fase
- Gatekeeper Ontológico: filtro de coherencia
- Ciclo de vida: AXIOM→LOGIC→STATE→INTERFACE→MANIFEST→FEEDBACK
"""

import hashlib
import json
# numpy se importa lazy dentro de _transform_logic (única función que lo usa)
# para permitir que el módulo se importe en entornos CLI donde la C-extension
# de numpy puede no resolverse (libstdc++ ausente). El comportamiento runtime
# es idéntico cuando _transform_logic se invoca.
from datetime import datetime
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
import uuid

class Polarity(Enum):
    """Polaridad triádica del sistema"""
    DIVERGENCE = -1   # Exploración, ruptura, creatividad
    EQUILIBRIUM = 0   # Suspensión, coherencia, evaluación
    CONVERGENCE = 1   # Decisión, ejecución, manifestación

class Phase(Enum):
    """Fases del ciclo ontológico"""
    AXIOM = "AXIOM"           # Configuración raíz / invariantes
    LOGIC = "LOGIC"           # Reglas de transformación
    STATE = "STATE"           # Snapshot vivo
    INTERFACE = "INTERFACE"   # Traducción perceptiva
    MANIFEST = "MANIFEST"     # Output físico/digital
    FEEDBACK = "FEEDBACK"     # Retorno al ciclo

class Layer(Enum):
    """Capas ontológicas L0-L7"""
    L0_ASSETS = 0       # Inputs pasivos
    L1_STYLE = 1        # Traducción estética
    L2_PAGES = 2        # Orquestación de flujos
    L3_COMPONENTS = 3   # Suscripción a estado
    L4_STATE = 4        # Grafo ontológico
    L5_API = 5          # Adaptador OntologicalNode ↔ HTTP
    L6_BACKEND = 6      # Transformaciones profundas
    L7_METAKERNEL = 7   # Routing, coherencia, memoria

@dataclass
class OntologicalNode:
    """
    Unidad mínima universal del sistema.
    Puede circular entre todos los niveles.
    No todos los campos tienen que estar llenos.
    """
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:12])
    polarity: int = 0  # -1, 0, +1
    phase: Phase = Phase.AXIOM
    layer: Layer = Layer.L4_STATE
    
    # Contenido ontológico (no todos obligatorios)
    axioms: Dict[str, Any] = field(default_factory=dict)
    logic: Dict[str, Any] = field(default_factory=dict)
    state: Dict[str, Any] = field(default_factory=dict)
    interface: Dict[str, Any] = field(default_factory=dict)
    manifestation: Dict[str, Any] = field(default_factory=dict)
    
    # Metadatos
    metadata: Dict[str, Any] = field(default_factory=dict)
    intent: str = ""
    context: Dict[str, Any] = field(default_factory=dict)
    constraints: List[str] = field(default_factory=list)
    
    # Trazabilidad
    parent_id: Optional[str] = None
    children_ids: List[str] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    signature: str = ""
    
    def __post_init__(self):
        if not self.signature:
            self.signature = self._generate_signature()
    
    def _generate_signature(self) -> str:
        """Generar firma única del packet"""
        data = f"{self.id}:{self.polarity}:{self.phase.value}:{self.timestamp}"
        return hashlib.sha256(data.encode()).hexdigest()[:16]
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "polarity": self.polarity,
            "phase": self.phase.value,
            "layer": self.layer.value,
            "axioms": self.axioms,
            "logic": self.logic,
            "state": self.state,
            "interface": self.interface,
            "manifestation": self.manifestation,
            "metadata": self.metadata,
            "intent": self.intent,
            "context": self.context,
            "constraints": self.constraints,
            "parent_id": self.parent_id,
            "children_ids": self.children_ids,
            "timestamp": self.timestamp,
            "signature": self.signature
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'OntologicalNode':
        return cls(
            id=data.get("id", str(uuid.uuid4())[:12]),
            polarity=data.get("polarity", 0),
            phase=Phase(data.get("phase", "AXIOM")),
            layer=Layer(data.get("layer", 4)),
            axioms=data.get("axioms", {}),
            logic=data.get("logic", {}),
            state=data.get("state", {}),
            interface=data.get("interface", {}),
            manifestation=data.get("manifestation", {}),
            metadata=data.get("metadata", {}),
            intent=data.get("intent", ""),
            context=data.get("context", {}),
            constraints=data.get("constraints", []),
            parent_id=data.get("parent_id"),
            children_ids=data.get("children_ids", []),
            timestamp=data.get("timestamp", datetime.now().isoformat()),
            signature=data.get("signature", "")
        )

class GatekeeperOntologico:
    """
    Filtro de coherencia que protege los axiomas.
    Antes de que algo reescriba axiomas debe cumplir:
    - Consistencia lógica
    - Estabilidad temporal
    - Compatibilidad con el grafo
    """
    
    def __init__(self):
        self.coherence_threshold = 0.7
        self.experience_store: List[OntologicalNode] = []
        self.axiom_history: List[Dict] = []
    
    def check_coherence(self, packet: OntologicalNode) -> tuple[bool, float, str]:
        """
        Evaluar si un packet puede promover a axioma.
        Retorna: (aprobado, score, razón)
        """
        score = 0.0
        reasons = []
        
        # 1. Consistencia lógica - verificar que logic no contradice axioms
        if packet.logic and packet.axioms:
            logic_keys = set(packet.logic.keys())
            axiom_keys = set(packet.axioms.keys())
            overlap = logic_keys & axiom_keys
            if overlap:
                conflict_score = len(overlap) / max(len(logic_keys), 1)
                score += (1 - conflict_score) * 0.3
            else:
                score += 0.3
        else:
            score += 0.3
        
        # 2. Estabilidad temporal - verificar que no cambia demasiado rápido
        if self.axiom_history:
            last_change = self.axiom_history[-1]
            time_diff = (datetime.now() - datetime.fromisoformat(last_change.get("timestamp", datetime.now().isoformat()))).total_seconds()
            if time_diff > 60:  # Al menos 1 minuto entre cambios
                score += 0.35
                reasons.append("TEMPORAL_STABLE")
            else:
                score += 0.1
                reasons.append("TEMPORAL_UNSTABLE")
        else:
            score += 0.35
        
        # 3. Compatibilidad con constraints
        if not packet.constraints or all(self._validate_constraint(c) for c in packet.constraints):
            score += 0.35
            reasons.append("CONSTRAINTS_VALID")
        else:
            score += 0.1
            reasons.append("CONSTRAINTS_VIOLATED")
        
        approved = score >= self.coherence_threshold
        return approved, score, "|".join(reasons) if reasons else "DEFAULT"
    
    def _validate_constraint(self, constraint: str) -> bool:
        """Validar constraint individual"""
        forbidden = ["DROP", "DELETE_ALL", "RESET_AXIOMS", "FORCE_OVERRIDE"]
        return not any(f in constraint.upper() for f in forbidden)
    
    def promote_to_axiom(self, packet: OntologicalNode) -> bool:
        """Intentar promover packet a axioma"""
        approved, score, reason = self.check_coherence(packet)
        
        if approved:
            self.axiom_history.append({
                "packet_id": packet.id,
                "axioms": packet.axioms,
                "score": score,
                "timestamp": datetime.now().isoformat()
            })
            return True
        else:
            self.store_as_experience(packet)
            return False
    
    def store_as_experience(self, packet: OntologicalNode):
        """Almacenar packet como experiencia (no modifica axiomas)"""
        self.experience_store.append(packet)
        # Mantener solo las últimas 100 experiencias
        if len(self.experience_store) > 100:
            self.experience_store = self.experience_store[-100:]

def _project_packet_to_radikal(packet: "OntologicalNode"):
    """Adapter server.OntologicalNode → aeth3r_core.Radikal.

    Convención (consistente con la proyección P2 del kernel
    `aeth3r_core.node_packet.to_radikal`):
      a = layer index (0..7) — eje vertical observable
      b, c, d = derivados del `signature` (hex, 16 chars = 8 bytes) usando
                la misma fórmula `_to_signed_unit` del kernel: cada par de
                bytes mapeado a [-1, 1] de forma determinista.

    La `polarity` ternaria del server.OntologicalNode NO entra en la proyección:
    es metadato del flujo, ya capturado en `metadata` y `logic`. La huella
    geométrica solo necesita distinguir packets entre sí, y el `signature`
    (sha256 truncado del id+polarity+phase+timestamp) ya cumple ese rol.

    Lazy import de `aeth3r_core.radikal_algebra` para no acoplar el módulo
    `ontological_core` al kernel a tiempo de import.
    """
    from aeth3r_core.radikal_algebra import Radikal  # lazy

    a = float(packet.layer.value)
    # Defensa de tipo: signature debería ser str según contrato, pero si
    # algún flujo upstream coloca None u otro tipo, no debe crashear.
    sig = packet.signature if isinstance(packet.signature, str) else ""
    try:
        # signature es 16 chars hex (8 bytes) según _generate_signature
        h = bytes.fromhex(sig)
    except (ValueError, TypeError):
        h = b"\x00" * 8
    if len(h) < 6:
        h = h + b"\x00" * (6 - len(h))

    def _to_signed_unit(b0: int, b1: int) -> float:
        return (((b0 << 8) | b1) / 65535.0) * 2.0 - 1.0

    b = _to_signed_unit(h[0], h[1])
    c = _to_signed_unit(h[2], h[3])
    d = _to_signed_unit(h[4], h[5])
    return Radikal(a=a, b=b, c=c, d=d)


class TriadicDispatcher:
    """
    Motor central del sistema - OmegaPoint real.
    Ejecuta TRANSICIONES DE FASE, no funciones.

    INTEGRACIÓN OPCIONAL CON RadikalState (camino C):
      - `attach_radikal_state(rs)` conecta un RadikalState; tras cada
        dispatch, el wrapper recibe `actualizar(packet_proyectado_a_radikal)`.
      - Si `colapso_inminente(umbral)` devuelve True, se registra un evento
        estructurado en `event_log` con kind='colapso_inminente'.
      - Si hay callback registrado vía `set_colapso_callback(cb)`, se invoca.
      - El bloque está blindado con try/except: errores en la proyección o
        el wrapper NUNCA rompen el dispatch principal (la señal es
        informativa, no crítica).
      - Si no se attachea nada, el dispatcher se comporta exactamente como
        antes (opt-in puro, retrocompatible).
    """

    # Transiciones válidas del ciclo ontológico
    TRANSITIONS = {
        Phase.AXIOM: Phase.LOGIC,
        Phase.LOGIC: Phase.STATE,
        Phase.STATE: Phase.INTERFACE,
        Phase.INTERFACE: Phase.MANIFEST,
        Phase.MANIFEST: Phase.FEEDBACK,
        Phase.FEEDBACK: Phase.AXIOM  # Ciclo completo
    }

    def __init__(self):
        self.gatekeeper = GatekeeperOntologico()
        self.modules: Dict[Phase, Callable[[OntologicalNode], OntologicalNode]] = {}
        self.event_log: List[Dict] = []
        self.active_packets: Dict[str, OntologicalNode] = {}
        # Slot opcional para integración con RadikalState (camino C).
        # Tipo: Optional["aeth3r_core.radikal_state.RadikalState"]; no se
        # importa a tiempo de módulo para preservar desacoplamiento.
        self.radikal_state = None
        self.colapso_umbral: float = 2.0
        self.colapso_callback: Optional[Callable[[Dict], None]] = None
        self._register_default_modules()

    # ─── Integración opcional con RadikalState (camino C) ───────────────
    def attach_radikal_state(self, rs, umbral: float = 2.0,
                             callback: Optional[Callable[[Dict], None]] = None) -> None:
        """Conecta un RadikalState al dispatcher. `umbral` define cuándo se
        considera colapso inminente. `callback` (opcional) se invoca con el
        evento de colapso como dict. Importación verificada lazy.
        """
        from aeth3r_core.radikal_state import RadikalState  # lazy
        if not isinstance(rs, RadikalState):
            raise TypeError(
                f"radikal_state debe ser RadikalState, recibido {type(rs).__name__}"
            )
        if umbral <= 0:
            raise ValueError(f"umbral debe ser >0, recibido {umbral}")
        self.radikal_state = rs
        self.colapso_umbral = float(umbral)
        self.colapso_callback = callback

    def detach_radikal_state(self) -> None:
        """Desconecta el RadikalState. Tras esta llamada el dispatcher se
        comporta exactamente como antes de attach (sin proyección)."""
        self.radikal_state = None
        self.colapso_callback = None

    def set_colapso_callback(self, callback: Optional[Callable[[Dict], None]]) -> None:
        """Sustituye el callback de colapso sin desconectar el RadikalState."""
        self.colapso_callback = callback
    
    def _register_default_modules(self):
        """Registrar módulos de transformación por defecto"""
        self.modules[Phase.AXIOM] = self._transform_axiom
        self.modules[Phase.LOGIC] = self._transform_logic
        self.modules[Phase.STATE] = self._transform_state
        self.modules[Phase.INTERFACE] = self._transform_interface
        self.modules[Phase.MANIFEST] = self._transform_manifest
        self.modules[Phase.FEEDBACK] = self._transform_feedback
    
    def register_module(self, phase: Phase, transform_fn: Callable[[OntologicalNode], OntologicalNode]):
        """Registrar módulo personalizado para una fase"""
        self.modules[phase] = transform_fn
    
    def dispatch(self, packet: OntologicalNode) -> OntologicalNode:
        """
        Dispatcher principal - ejecuta transición de fase.
        Cada módulo implementa: transform(packet) -> packet
        """
        self.active_packets[packet.id] = packet
        
        # Obtener módulo para la fase actual
        module = self.modules.get(packet.phase)
        if not module:
            return packet
        
        # Aplicar transformación según polaridad
        transformed = self._apply_polarized_transform(packet, module)
        
        # Determinar siguiente fase
        next_phase = self.TRANSITIONS.get(transformed.phase)
        if next_phase:
            transformed.phase = next_phase
        
        # Log del evento
        self.event_log.append({
            "packet_id": packet.id,
            "from_phase": packet.phase.value,
            "to_phase": transformed.phase.value,
            "polarity": packet.polarity,
            "timestamp": datetime.now().isoformat()
        })
        
        self.active_packets[transformed.id] = transformed

        # ─── Integración opcional con RadikalState (camino C) ──────────
        # Bloque BLINDADO: errores en proyección o wrapper nunca rompen
        # el dispatch principal (la señal es informativa).
        if self.radikal_state is not None:
            try:
                rad = _project_packet_to_radikal(transformed)
                self.radikal_state.actualizar(rad)
                if self.radikal_state.colapso_inminente(self.colapso_umbral):
                    last_torsion = self.radikal_state.historial_torsion[-1]
                    evento = {
                        "kind": "colapso_inminente",
                        "packet_id": transformed.id,
                        "phase": transformed.phase.value,
                        "polarity": transformed.polarity,
                        "torsion": last_torsion,
                        "umbral": self.colapso_umbral,
                        "coherencia": self.radikal_state.coherencia(),
                        "timestamp": datetime.now().isoformat(),
                    }
                    self.event_log.append(evento)
                    if self.colapso_callback is not None:
                        try:
                            self.colapso_callback(evento)
                        except Exception as cb_exc:
                            # Callback de usuario NO debe propagar al dispatch,
                            # pero SI debe quedar registrado: si lo silenciamos
                            # entero, un bug en el callback queda invisible y
                            # el sistema parece sano cuando no lo está. Regla
                            # de oro: el blindaje protege la continuidad, no
                            # la observabilidad.
                            self.event_log.append({
                                "kind": "colapso_callback_error",
                                "packet_id": transformed.id,
                                "phase": transformed.phase.value,
                                "error_class": cb_exc.__class__.__name__,
                                "error_message": str(cb_exc),
                                "timestamp": datetime.now().isoformat(),
                            })
            except Exception as exc:
                # No propagar (el dispatch ya completó su trabajo), pero SÍ
                # registrar evento estructurado para observabilidad. Esto
                # responde a la crítica del code review (architect): el
                # blindaje no debe ocultar bugs reales en proyección/wrapper.
                self.event_log.append({
                    "kind": "radikal_projection_error",
                    "packet_id": getattr(transformed, "id", None),
                    "phase": getattr(transformed.phase, "value", None),
                    "error_class": exc.__class__.__name__,
                    "error_message": str(exc),
                    "timestamp": datetime.now().isoformat(),
                })

        return transformed

    def _apply_polarized_transform(self, packet: OntologicalNode, module: Callable) -> OntologicalNode:
        """Aplicar transformación considerando polaridad"""
        
        # -1: Divergencia - exploración, genera alternativas
        if packet.polarity == -1:
            packet.metadata["exploration_mode"] = True
            packet.metadata["alternatives"] = []
        
        # 0: Equilibrio - evaluación, verificación
        elif packet.polarity == 0:
            packet.metadata["evaluation_mode"] = True
            packet.metadata["coherence_check"] = True
        
        # +1: Convergencia - decisión, ejecución
        elif packet.polarity == 1:
            packet.metadata["execution_mode"] = True
            packet.metadata["finalize"] = True
        
        return module(packet)
    
    def _transform_axiom(self, packet: OntologicalNode) -> OntologicalNode:
        """Transformación en fase AXIOM - establecer invariantes"""
        if not packet.axioms:
            packet.axioms = {
                "created_at": datetime.now().isoformat(),
                "origin": "TRIADIC_DISPATCHER",
                "version": "7.2+"
            }
        packet.axioms["last_axiom_phase"] = datetime.now().isoformat()
        return packet
    
    def _transform_logic(self, packet: OntologicalNode) -> OntologicalNode:
        """Transformación en fase LOGIC - aplicar reglas"""
        import numpy as np  # lazy: ver nota en cabecera del módulo
        # Aplicar lógica ternaria
        if packet.polarity == -1:
            packet.logic["direction"] = "DIVERGENT"
            packet.logic["entropy"] = np.random.random()
        elif packet.polarity == 0:
            packet.logic["direction"] = "BALANCED"
            packet.logic["entropy"] = 0.5
        else:
            packet.logic["direction"] = "CONVERGENT"
            packet.logic["entropy"] = 1 - np.random.random() * 0.3
        
        packet.logic["processed_at"] = datetime.now().isoformat()
        return packet
    
    def _transform_state(self, packet: OntologicalNode) -> OntologicalNode:
        """Transformación en fase STATE - actualizar grafo"""
        packet.state["snapshot"] = {
            "axioms_count": len(packet.axioms),
            "logic_applied": packet.logic.get("direction", "UNKNOWN"),
            "polarity": packet.polarity,
            "timestamp": datetime.now().isoformat()
        }
        return packet
    
    def _transform_interface(self, packet: OntologicalNode) -> OntologicalNode:
        """Transformación en fase INTERFACE - traducción perceptiva"""
        packet.interface["display"] = {
            "phase": packet.phase.value,
            "polarity_symbol": {-1: "◀", 0: "◆", 1: "▶"}.get(packet.polarity, "?"),
            "layer": packet.layer.value,
            "ready_for_manifest": True
        }
        return packet
    
    def _transform_manifest(self, packet: OntologicalNode) -> OntologicalNode:
        """Transformación en fase MANIFEST - output físico/digital"""
        packet.manifestation["output"] = {
            "packet_id": packet.id,
            "signature": packet.signature,
            "manifest_time": datetime.now().isoformat(),
            "success": True
        }
        return packet
    
    def _transform_feedback(self, packet: OntologicalNode) -> OntologicalNode:
        """
        Transformación en fase FEEDBACK - retorno controlado.
        El feedback NO vuelve directo al axioma - pasa por Gatekeeper.
        """
        # Intentar promover a axioma si tiene datos valiosos
        if packet.manifestation.get("output", {}).get("success"):
            promoted = self.gatekeeper.promote_to_axiom(packet)
            packet.metadata["promoted_to_axiom"] = promoted
        
        return packet
    
    def run_full_cycle(self, packet: OntologicalNode) -> OntologicalNode:
        """Ejecutar ciclo ontológico completo"""
        current = packet
        phases_visited = []
        
        for _ in range(6):  # Máximo 6 fases
            phases_visited.append(current.phase.value)
            current = self.dispatch(current)
            
            if current.phase == Phase.AXIOM and len(phases_visited) > 1:
                break  # Ciclo completo
        
        current.metadata["cycle_completed"] = True
        current.metadata["phases_visited"] = phases_visited
        return current
    
    def get_status(self) -> Dict:
        """Obtener estado del dispatcher"""
        return {
            "active_packets": len(self.active_packets),
            "total_events": len(self.event_log),
            "gatekeeper_experiences": len(self.gatekeeper.experience_store),
            "axiom_history_count": len(self.gatekeeper.axiom_history),
            "recent_events": self.event_log[-10:] if self.event_log else []
        }

class SeedAgent:
    """
    Fase A - Observador
    NO controla, SOLO aprende.
    Construye mapa ontológico del sistema.
    """
    
    def __init__(self, dispatcher: TriadicDispatcher):
        self.dispatcher = dispatcher
        self.ontology_map: Dict[str, Any] = {}
        self.observations: List[Dict] = []
        self.phase = "OBSERVER"  # OBSERVER -> COORDINATOR -> ORCHESTRATOR
        
    def observe(self, data: Dict) -> OntologicalNode:
        """Observar y crear packet de observación"""
        packet = OntologicalNode(
            polarity=0,  # Equilibrio - solo observa
            phase=Phase.AXIOM,
            intent="OBSERVE",
            context=data,
            metadata={"agent_phase": self.phase}
        )
        
        self.observations.append({
            "packet_id": packet.id,
            "data": data,
            "timestamp": datetime.now().isoformat()
        })
        
        return packet
    
    def build_ontology_node(self, category: str, properties: Dict) -> str:
        """Construir nodo en el mapa ontológico"""
        node_id = f"{category}_{str(uuid.uuid4())[:8]}"
        self.ontology_map[node_id] = {
            "category": category,
            "properties": properties,
            "connections": [],
            "created_at": datetime.now().isoformat()
        }
        return node_id
    
    def connect_nodes(self, node_a: str, node_b: str, weight: float = 1.0):
        """Conectar dos nodos en el mapa"""
        if node_a in self.ontology_map and node_b in self.ontology_map:
            self.ontology_map[node_a]["connections"].append({
                "target": node_b,
                "weight": weight
            })
            self.ontology_map[node_b]["connections"].append({
                "target": node_a,
                "weight": weight
            })
    
    def get_ontology_status(self) -> Dict:
        """Obtener estado del mapa ontológico"""
        return {
            "phase": self.phase,
            "nodes_count": len(self.ontology_map),
            "observations_count": len(self.observations),
            "map_summary": {
                k: {
                    "category": v["category"],
                    "connections": len(v["connections"])
                } for k, v in list(self.ontology_map.items())[:10]
            }
        }

# ═══════════════════════════════════════════════════════════════
# SINGLETON INSTANCES
# ═══════════════════════════════════════════════════════════════

_dispatcher_instance: Optional[TriadicDispatcher] = None
_seed_agent_instance: Optional[SeedAgent] = None

def get_triadic_dispatcher() -> TriadicDispatcher:
    global _dispatcher_instance
    if _dispatcher_instance is None:
        _dispatcher_instance = TriadicDispatcher()
    return _dispatcher_instance

def get_seed_agent() -> SeedAgent:
    global _seed_agent_instance
    if _seed_agent_instance is None:
        _seed_agent_instance = SeedAgent(get_triadic_dispatcher())
    return _seed_agent_instance
