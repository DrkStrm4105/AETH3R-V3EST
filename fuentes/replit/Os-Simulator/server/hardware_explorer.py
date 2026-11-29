"""
ÆTH3R-OS HARDWARE EXPLORER v7.2+
================================
Implementación del explorador de hardware con:
- Fitness Scoring: stability × accessibility × efficiency
- Núcleos Metabólicos: primario y secundarios
- Nodo SELF: identidad funcional con invariantes
- Homeostasis computacional con degradación elegante

El sistema NO pregunta "qué hardware hay", sino:
"qué capacidades tienen mejor relación estabilidad/energía/control"
"""

import os
import psutil
import hashlib
import json
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
import uuid

class NodeRole(Enum):
    """Roles de nodos hardware"""
    COMPUTE = "compute"
    ENERGY = "energy"
    MEMORY = "memory"
    STORAGE = "storage"
    NETWORK = "network"
    INTERFACE = "interface"
    SENSOR = "sensor"
    SCHEDULER = "scheduler"
    CACHE = "cache"

class NodeMode(Enum):
    """Modos ternarios del nodo"""
    ACTIVE = 1           # Blanco/Negro - Estado activo dominante
    PASSIVE = 0          # Gris/Transparente - Coexistencia/espera
    POTENTIAL = -1       # '.±:∓.' - Semilla autocontenida, reserva latente

@dataclass
class HardwareNode:
    """
    Nodo hardware universal.
    Cada nodo sigue el mismo esquema sin importar qué representa.
    """
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:12])
    role: NodeRole = NodeRole.COMPUTE
    mode: NodeMode = NodeMode.PASSIVE
    
    # Estructura interna
    seed: float = 0.0           # Potencial generativo
    matrix: Dict = field(default_factory=dict)  # Estructura interna
    environment: Dict = field(default_factory=dict)  # Contexto local
    relations: List[str] = field(default_factory=list)  # Enlaces al grafo
    
    # Fitness scoring
    stability: float = 0.0      # ¿Siempre disponible? ¿No depende de drivers frágiles?
    accessibility: float = 0.0  # ¿Permisos directos? ¿API estándar?
    efficiency: float = 0.0     # Consumo energético, latencia
    
    # Metabolic scores
    metabolic_score: float = 0.0     # Centralidad estratégica
    resilience_score: float = 0.0    # Capacidad de compensación
    
    # Metadata
    colonized: bool = False
    colonization_time: Optional[str] = None
    last_update: str = field(default_factory=lambda: datetime.now().isoformat())
    
    @property
    def fitness_score(self) -> float:
        """Calcular fitness = stability × accessibility × efficiency"""
        return self.stability * self.accessibility * self.efficiency
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "role": self.role.value,
            "mode": self.mode.value,
            "seed": self.seed,
            "matrix": self.matrix,
            "environment": self.environment,
            "relations": self.relations,
            "stability": self.stability,
            "accessibility": self.accessibility,
            "efficiency": self.efficiency,
            "fitness_score": self.fitness_score,
            "metabolic_score": self.metabolic_score,
            "resilience_score": self.resilience_score,
            "colonized": self.colonized,
            "colonization_time": self.colonization_time,
            "last_update": self.last_update
        }

@dataclass
class SelfNode:
    """
    Nodo SELF - Identidad funcional del sistema.
    No representa hardware, UI ni lógica específica.
    Representa CONTINUIDAD.
    """
    id: str = "SELF"
    
    # Invariantes: reglas que no se rompen, solo se reinterpretan
    invariants: List[str] = field(default_factory=lambda: [
        "NO_CONSUME_MORE_ENERGY_THAN_AVAILABLE",
        "NO_BREAK_GRAPH_COHERENCE",
        "NO_EXECUTE_WITHOUT_OBSERVATION",
        "NO_COLONIZE_WITHOUT_FITNESS_CHECK",
        "MAINTAIN_HOMEOSTASIS"
    ])
    
    # Presupuesto energético
    energy_budget: float = 1.0  # 0.0 - 1.0
    
    # Reglas de frontera
    boundary_rules: Dict = field(default_factory=lambda: {
        "min_fitness_for_colonization": 0.4,
        "max_colonized_nodes": 10,
        "degradation_threshold": 0.3,
        "recovery_threshold": 0.7
    })
    
    # Hash de historia (memoria narrativa)
    history_hash: str = ""
    history_entries: List[Dict] = field(default_factory=list)
    
    # Estado de identidad
    phase: str = "OBSERVER"  # OBSERVER → COORDINATOR → ORCHESTRATOR
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def __post_init__(self):
        if not self.history_hash:
            self._update_history_hash("GENESIS")
    
    def _update_history_hash(self, event: str):
        """Actualizar hash de historia"""
        data = f"{self.history_hash}:{event}:{datetime.now().isoformat()}"
        self.history_hash = hashlib.sha256(data.encode()).hexdigest()[:32]
        self.history_entries.append({
            "event": event,
            "hash": self.history_hash,
            "timestamp": datetime.now().isoformat()
        })
        # Mantener solo últimas 100 entradas
        if len(self.history_entries) > 100:
            self.history_entries = self.history_entries[-100:]
    
    def check_invariants(self, action: Dict) -> Tuple[bool, str]:
        """Verificar que una acción no viola invariantes"""
        # Verificar presupuesto energético
        if action.get("energy_cost", 0) > self.energy_budget:
            return False, "ENERGY_BUDGET_EXCEEDED"
        
        # Verificar coherencia del grafo
        if action.get("breaks_coherence", False):
            return False, "GRAPH_COHERENCE_VIOLATION"
        
        # Verificar observación previa
        if action.get("requires_observation", True) and not action.get("observed", False):
            return False, "NO_PRIOR_OBSERVATION"
        
        return True, "INVARIANTS_OK"
    
    def record_transition(self, packet_id: str, from_state: str, to_state: str):
        """Registrar transición en historia"""
        event = f"TRANSITION:{packet_id}:{from_state}->{to_state}"
        self._update_history_hash(event)
    
    def can_colonize(self, node: HardwareNode) -> bool:
        """Verificar si se puede colonizar un nodo"""
        min_fitness = self.boundary_rules.get("min_fitness_for_colonization", 0.4)
        return node.fitness_score >= min_fitness
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "invariants": self.invariants,
            "energy_budget": self.energy_budget,
            "boundary_rules": self.boundary_rules,
            "history_hash": self.history_hash,
            "history_entries_count": len(self.history_entries),
            "recent_history": self.history_entries[-5:] if self.history_entries else [],
            "phase": self.phase,
            "created_at": self.created_at
        }

class HardwareExplorer:
    """
    Explorador de hardware que:
    1. Escanea capacidades (no hardware directamente)
    2. Calcula fitness score
    3. Detecta núcleos metabólicos
    4. Coloniza progresivamente
    5. Mantiene homeostasis
    """
    
    def __init__(self):
        self.nodes: Dict[str, HardwareNode] = {}
        self.self_node = SelfNode()
        self.metabolic_primary: Optional[str] = None
        self.metabolic_secondary: List[str] = []
        self._scan_hardware()
    
    def _scan_hardware(self):
        """Escanear hardware y crear nodos ontológicos"""
        # CPU Node
        cpu_node = self._create_cpu_node()
        self.nodes[cpu_node.id] = cpu_node
        
        # RAM Node
        ram_node = self._create_ram_node()
        self.nodes[ram_node.id] = ram_node
        
        # Disk/Storage Node
        disk_node = self._create_disk_node()
        self.nodes[disk_node.id] = disk_node
        
        # Network Node
        net_node = self._create_network_node()
        self.nodes[net_node.id] = net_node
        
        # Scheduler Node (núcleo metabólico potencial)
        sched_node = self._create_scheduler_node()
        self.nodes[sched_node.id] = sched_node
        
        # Cache Node (secundario)
        cache_node = self._create_cache_node()
        self.nodes[cache_node.id] = cache_node
        
        # Establecer relaciones
        self._establish_relations()
        
        # Calcular scores metabólicos
        self._calculate_metabolic_scores()
        
        # Detectar núcleos metabólicos
        self._detect_metabolic_cores()
    
    def _create_cpu_node(self) -> HardwareNode:
        """Crear nodo CPU"""
        try:
            cpu_percent = psutil.cpu_percent(interval=0.1)
            cpu_count = psutil.cpu_count()
            cpu_freq = psutil.cpu_freq()
            freq_current = cpu_freq.current if cpu_freq else 0
        except:
            cpu_percent = 50
            cpu_count = 4
            freq_current = 2000
        
        return HardwareNode(
            id="cpu_node",
            role=NodeRole.COMPUTE,
            mode=NodeMode.PASSIVE,
            seed=0.8,
            stability=0.95,  # CPU siempre disponible
            accessibility=0.7,  # API estándar
            efficiency=1.0 - (cpu_percent / 100) * 0.5,
            matrix={
                "cores": cpu_count,
                "frequency_mhz": freq_current,
                "usage_percent": cpu_percent
            },
            environment={"type": "compute", "priority": "high"}
        )
    
    def _create_ram_node(self) -> HardwareNode:
        """Crear nodo RAM"""
        try:
            mem = psutil.virtual_memory()
            total_gb = mem.total / (1024**3)
            available_gb = mem.available / (1024**3)
            percent_used = mem.percent
        except:
            total_gb = 8
            available_gb = 4
            percent_used = 50
        
        return HardwareNode(
            id="ram_node",
            role=NodeRole.MEMORY,
            mode=NodeMode.PASSIVE,
            seed=0.9,
            stability=0.98,  # RAM muy estable
            accessibility=0.85,  # Muy accesible
            efficiency=1.0 - (percent_used / 100) * 0.3,
            matrix={
                "total_gb": round(total_gb, 2),
                "available_gb": round(available_gb, 2),
                "percent_used": percent_used
            },
            environment={"type": "memory", "priority": "critical"}
        )
    
    def _create_disk_node(self) -> HardwareNode:
        """Crear nodo Disk/Storage"""
        try:
            disk = psutil.disk_usage('/')
            total_gb = disk.total / (1024**3)
            free_gb = disk.free / (1024**3)
            percent_used = disk.percent
        except:
            total_gb = 100
            free_gb = 50
            percent_used = 50
        
        return HardwareNode(
            id="disk_node",
            role=NodeRole.STORAGE,
            mode=NodeMode.PASSIVE,
            seed=0.7,
            stability=0.90,  # Disco estable pero más lento
            accessibility=0.95,  # Filesystem muy accesible
            efficiency=0.8,  # IO tiene latencia
            matrix={
                "total_gb": round(total_gb, 2),
                "free_gb": round(free_gb, 2),
                "percent_used": percent_used
            },
            environment={"type": "storage", "priority": "medium"}
        )
    
    def _create_network_node(self) -> HardwareNode:
        """Crear nodo Network"""
        try:
            net_io = psutil.net_io_counters()
            bytes_sent = net_io.bytes_sent
            bytes_recv = net_io.bytes_recv
        except:
            bytes_sent = 0
            bytes_recv = 0
        
        return HardwareNode(
            id="network_node",
            role=NodeRole.NETWORK,
            mode=NodeMode.POTENTIAL,  # Potencial, depende de conectividad
            seed=0.5,
            stability=0.6,  # Red menos estable
            accessibility=0.7,
            efficiency=0.7,
            matrix={
                "bytes_sent": bytes_sent,
                "bytes_recv": bytes_recv
            },
            environment={"type": "network", "priority": "low"}
        )
    
    def _create_scheduler_node(self) -> HardwareNode:
        """Crear nodo Scheduler - NÚCLEO METABÓLICO POTENCIAL"""
        try:
            load_avg = os.getloadavg() if hasattr(os, 'getloadavg') else (0.5, 0.5, 0.5)
            process_count = len(psutil.pids())
        except:
            load_avg = (0.5, 0.5, 0.5)
            process_count = 100
        
        return HardwareNode(
            id="scheduler_node",
            role=NodeRole.SCHEDULER,
            mode=NodeMode.PASSIVE,
            seed=1.0,  # Máximo potencial generativo
            stability=0.95,
            accessibility=0.6,  # Menos accesible directamente
            efficiency=0.9,
            matrix={
                "load_1m": round(load_avg[0], 2),
                "load_5m": round(load_avg[1], 2),
                "load_15m": round(load_avg[2], 2),
                "process_count": process_count
            },
            environment={"type": "scheduler", "priority": "metabolic"}
        )
    
    def _create_cache_node(self) -> HardwareNode:
        """Crear nodo Cache - NÚCLEO SECUNDARIO"""
        try:
            mem = psutil.virtual_memory()
            cached = getattr(mem, 'cached', 0) / (1024**3)
            buffers = getattr(mem, 'buffers', 0) / (1024**3)
        except:
            cached = 1
            buffers = 0.5
        
        return HardwareNode(
            id="cache_node",
            role=NodeRole.CACHE,
            mode=NodeMode.POTENTIAL,
            seed=0.6,
            stability=0.85,
            accessibility=0.8,
            efficiency=0.95,  # Cache muy eficiente
            matrix={
                "cached_gb": round(cached, 2),
                "buffers_gb": round(buffers, 2)
            },
            environment={"type": "cache", "priority": "secondary"}
        )
    
    def _establish_relations(self):
        """Establecer relaciones entre nodos"""
        # CPU conecta con RAM, Scheduler
        self.nodes["cpu_node"].relations = ["ram_node", "scheduler_node", "cache_node"]
        
        # RAM conecta con CPU, Cache, Disk
        self.nodes["ram_node"].relations = ["cpu_node", "cache_node", "disk_node"]
        
        # Disk conecta con RAM, Cache
        self.nodes["disk_node"].relations = ["ram_node", "cache_node", "network_node"]
        
        # Network conecta con Disk
        self.nodes["network_node"].relations = ["disk_node"]
        
        # Scheduler conecta con TODOS (punto de paso obligatorio)
        self.nodes["scheduler_node"].relations = ["cpu_node", "ram_node", "disk_node", "network_node", "cache_node"]
        
        # Cache conecta con RAM, Disk
        self.nodes["cache_node"].relations = ["ram_node", "disk_node", "cpu_node"]
    
    def _calculate_metabolic_scores(self):
        """Calcular scores metabólicos basados en centralidad"""
        for node_id, node in self.nodes.items():
            # metabolic_score = dependents × stability × accessibility
            dependents = len(node.relations)
            node.metabolic_score = dependents * node.stability * node.accessibility
            
            # resilience_score = alternatives × (1/transition_cost) × (1/recovery_time)
            alternatives = sum(1 for r in node.relations if self.nodes.get(r))
            node.resilience_score = alternatives * node.efficiency * 0.5
    
    def _detect_metabolic_cores(self):
        """Detectar núcleos metabólicos primario y secundarios"""
        # Ordenar por metabolic_score
        sorted_nodes = sorted(
            self.nodes.items(),
            key=lambda x: x[1].metabolic_score,
            reverse=True
        )
        
        if sorted_nodes:
            # Núcleo primario: mayor metabolic_score
            self.metabolic_primary = sorted_nodes[0][0]
            
            # Núcleos secundarios: siguientes 2 con mejor resilience_score
            secondary_candidates = sorted(
                sorted_nodes[1:],
                key=lambda x: x[1].resilience_score,
                reverse=True
            )
            self.metabolic_secondary = [n[0] for n in secondary_candidates[:2]]
    
    def colonize_node(self, node_id: str) -> Tuple[bool, str]:
        """Colonizar un nodo (integrar en el grafo activo)"""
        node = self.nodes.get(node_id)
        if not node:
            return False, "NODE_NOT_FOUND"
        
        # Verificar con SELF si puede colonizar
        if not self.self_node.can_colonize(node):
            return False, f"FITNESS_TOO_LOW: {node.fitness_score:.2f}"
        
        # Verificar invariantes
        action = {
            "energy_cost": 0.1,
            "requires_observation": True,
            "observed": True
        }
        ok, msg = self.self_node.check_invariants(action)
        if not ok:
            return False, msg
        
        # Colonizar
        node.colonized = True
        node.colonization_time = datetime.now().isoformat()
        node.mode = NodeMode.ACTIVE
        
        # Registrar en historia de SELF
        self.self_node.record_transition(node_id, "PASSIVE", "COLONIZED")
        
        # Reducir presupuesto energético
        self.self_node.energy_budget -= 0.1
        
        return True, "COLONIZED"
    
    def decolonize_node(self, node_id: str) -> Tuple[bool, str]:
        """Descolonizar un nodo (homeostasis - desacoplar si consume demasiado)"""
        node = self.nodes.get(node_id)
        if not node:
            return False, "NODE_NOT_FOUND"
        
        if not node.colonized:
            return False, "NOT_COLONIZED"
        
        # Descolonizar
        node.colonized = False
        node.mode = NodeMode.POTENTIAL
        
        # Registrar
        self.self_node.record_transition(node_id, "COLONIZED", "DECOLONIZED")
        
        # Recuperar energía
        self.self_node.energy_budget = min(1.0, self.self_node.energy_budget + 0.05)
        
        return True, "DECOLONIZED"
    
    def get_colonization_order(self) -> List[Dict]:
        """Obtener orden óptimo de colonización"""
        # Ordenar por fitness_score
        sorted_nodes = sorted(
            self.nodes.items(),
            key=lambda x: x[1].fitness_score,
            reverse=True
        )
        
        order = []
        for node_id, node in sorted_nodes:
            order.append({
                "id": node_id,
                "role": node.role.value,
                "fitness_score": round(node.fitness_score, 3),
                "metabolic_score": round(node.metabolic_score, 3),
                "is_metabolic_primary": node_id == self.metabolic_primary,
                "is_metabolic_secondary": node_id in self.metabolic_secondary,
                "can_colonize": self.self_node.can_colonize(node),
                "colonized": node.colonized
            })
        
        return order
    
    def check_homeostasis(self) -> Dict:
        """Verificar estado de homeostasis del sistema"""
        # Contar nodos colonizados
        colonized_count = sum(1 for n in self.nodes.values() if n.colonized)
        
        # Verificar presupuesto energético
        energy_ok = self.self_node.energy_budget > self.self_node.boundary_rules["degradation_threshold"]
        
        # Verificar núcleos metabólicos
        primary_ok = self.metabolic_primary is not None
        secondary_ok = len(self.metabolic_secondary) >= 2
        
        # Estado general
        homeostasis_score = (
            (1.0 if energy_ok else 0.5) *
            (1.0 if primary_ok else 0.3) *
            (1.0 if secondary_ok else 0.6)
        )
        
        status = "HEALTHY" if homeostasis_score > 0.7 else "DEGRADED" if homeostasis_score > 0.4 else "CRITICAL"
        
        return {
            "status": status,
            "homeostasis_score": round(homeostasis_score, 3),
            "colonized_nodes": colonized_count,
            "energy_budget": round(self.self_node.energy_budget, 3),
            "metabolic_primary": self.metabolic_primary,
            "metabolic_secondary": self.metabolic_secondary,
            "can_expand": colonized_count < self.self_node.boundary_rules["max_colonized_nodes"],
            "needs_degradation": homeostasis_score < 0.5
        }
    
    def execute_degradation(self) -> List[str]:
        """Ejecutar degradación elegante - el sistema pierde funcionalidad sin perder identidad"""
        decolonized = []
        
        # Ordenar colonizados por resilience_score (menor primero - sacrificar menos resilientes)
        colonized_nodes = [
            (nid, node) for nid, node in self.nodes.items() 
            if node.colonized and nid not in [self.metabolic_primary] + self.metabolic_secondary
        ]
        colonized_nodes.sort(key=lambda x: x[1].resilience_score)
        
        # Descolonizar hasta recuperar energía
        for node_id, node in colonized_nodes:
            if self.self_node.energy_budget >= self.self_node.boundary_rules["recovery_threshold"]:
                break
            
            success, _ = self.decolonize_node(node_id)
            if success:
                decolonized.append(node_id)
        
        return decolonized
    
    def refresh_scan(self):
        """Refrescar escaneo de hardware"""
        for node_id in list(self.nodes.keys()):
            old_colonized = self.nodes[node_id].colonized
            old_time = self.nodes[node_id].colonization_time
            
        self._scan_hardware()
        
        # Restaurar estado de colonización
        for node_id in self.nodes:
            if node_id in [n for n in self.nodes if self.nodes.get(node_id)]:
                pass  # Mantener estado
    
    def get_status(self) -> Dict:
        """Obtener estado completo del explorador"""
        return {
            "self": self.self_node.to_dict(),
            "nodes": {nid: node.to_dict() for nid, node in self.nodes.items()},
            "colonization_order": self.get_colonization_order(),
            "homeostasis": self.check_homeostasis(),
            "metabolic_cores": {
                "primary": self.metabolic_primary,
                "secondary": self.metabolic_secondary
            }
        }

# ═══════════════════════════════════════════════════════════════
# SINGLETON INSTANCE
# ═══════════════════════════════════════════════════════════════

_explorer_instance: Optional[HardwareExplorer] = None

def get_hardware_explorer() -> HardwareExplorer:
    global _explorer_instance
    if _explorer_instance is None:
        _explorer_instance = HardwareExplorer()
    return _explorer_instance
