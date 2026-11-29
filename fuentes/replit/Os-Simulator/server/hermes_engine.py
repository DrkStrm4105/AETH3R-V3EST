"""
HERMES ENGINE - Meta-Optimizador de Flujo de Valor Energético
ÆTH3R-OS v7.2+ ZEN-DANSHARI

HERMES: El mensajero que traduce entre ENERGÍA → VALOR → FLUJO

No optimiza nodos. Optimiza TRANSICIONES.
No mide recursos. Genera SIGNIFICADO OPERATIVO.

hermes_value = metabolic_centrality × energy_efficiency × context_relevance × relational_degree
"""

import time
import math
import hashlib
from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Set
from collections import defaultdict

class OperativeMode(Enum):
    SURVIVAL = "survival"
    EFFICIENCY = "efficiency"
    GROWTH = "growth"
    GENEROSITY = "generosity"

class FlowState(Enum):
    STAGNANT = "stagnant"
    FLOWING = "flowing"
    OPTIMAL = "optimal"
    SATURATED = "saturated"

@dataclass
class HermesValue:
    raw: float
    normalized: float
    gradient: float
    volatility: float
    timestamp: float = field(default_factory=time.time)
    
    def to_dict(self) -> dict:
        return {
            "raw": round(self.raw, 6),
            "normalized": round(self.normalized, 4),
            "gradient": round(self.gradient, 4),
            "volatility": round(self.volatility, 4),
            "timestamp": self.timestamp
        }

@dataclass
class SystemContext:
    energy_level: float = 1.0
    operative_mode: OperativeMode = OperativeMode.EFFICIENCY
    priority_tasks: List[str] = field(default_factory=list)
    ethical_constraints: List[str] = field(default_factory=list)
    stress_level: float = 0.0
    active_flows: int = 0
    
    def relevance_multiplier(self, node_type: str) -> float:
        multipliers = {
            OperativeMode.SURVIVAL: {"energy": 2.0, "memory": 1.5, "compute": 0.5},
            OperativeMode.EFFICIENCY: {"energy": 1.0, "memory": 1.2, "compute": 1.0},
            OperativeMode.GROWTH: {"energy": 0.8, "memory": 1.0, "compute": 1.5},
            OperativeMode.GENEROSITY: {"energy": 0.6, "memory": 0.8, "compute": 1.2}
        }
        return multipliers.get(self.operative_mode, {}).get(node_type, 1.0)

@dataclass
class TransitionPath:
    source: str
    target: str
    hermes_value: float
    energy_cost: float
    expected_benefit: float
    confidence: float
    
    def net_value(self) -> float:
        return self.expected_benefit - self.energy_cost
    
    def to_dict(self) -> dict:
        return {
            "source": self.source,
            "target": self.target,
            "hermes_value": round(self.hermes_value, 4),
            "energy_cost": round(self.energy_cost, 4),
            "expected_benefit": round(self.expected_benefit, 4),
            "net_value": round(self.net_value(), 4),
            "confidence": round(self.confidence, 4)
        }

@dataclass
class FlowRecommendation:
    paths: List[TransitionPath]
    total_value: float
    estimated_energy_savings: float
    priority: str
    rationale: str
    
    def to_dict(self) -> dict:
        return {
            "paths": [p.to_dict() for p in self.paths],
            "total_value": round(self.total_value, 4),
            "estimated_energy_savings": round(self.estimated_energy_savings, 4),
            "priority": self.priority,
            "rationale": self.rationale
        }

class HermesNode:
    def __init__(self, node_id: str, node_type: str = "generic"):
        self.id = node_id
        self.node_type = node_type
        self.metabolic_centrality = 0.5
        self.energy_efficiency = 0.5
        self.context_relevance = 0.5
        self.relational_degree = 0.5
        self.connections: Set[str] = set()
        self.energy_consumed = 0.0
        self.value_produced = 0.0
        self.history: List[HermesValue] = []
        
    def update_metrics(self, 
                       centrality: Optional[float] = None,
                       efficiency: Optional[float] = None,
                       relevance: Optional[float] = None,
                       degree: Optional[float] = None):
        if centrality is not None:
            self.metabolic_centrality = max(0.0, min(1.0, centrality))
        if efficiency is not None:
            self.energy_efficiency = max(0.0, min(1.0, efficiency))
        if relevance is not None:
            self.context_relevance = max(0.0, min(1.0, relevance))
        if degree is not None:
            self.relational_degree = max(0.0, min(1.0, degree))
    
    def calculate_hermes_value(self) -> HermesValue:
        raw = (
            math.pow(self.metabolic_centrality, 0.35) *
            math.pow(self.energy_efficiency, 0.30) *
            math.pow(self.context_relevance, 0.25) *
            math.pow(self.relational_degree, 0.10)
        )
        
        normalized = raw / (raw + 0.5)
        
        if len(self.history) >= 2:
            gradient = raw - self.history[-1].raw
            values = [h.raw for h in self.history[-10:]]
            mean = sum(values) / len(values)
            variance = sum((v - mean) ** 2 for v in values) / len(values)
            volatility = math.sqrt(variance)
        else:
            gradient = 0.0
            volatility = 0.0
        
        value = HermesValue(
            raw=raw,
            normalized=normalized,
            gradient=gradient,
            volatility=volatility
        )
        
        self.history.append(value)
        if len(self.history) > 100:
            self.history = self.history[-100:]
        
        return value
    
    def to_dict(self) -> dict:
        current_value = self.calculate_hermes_value()
        return {
            "id": self.id,
            "type": self.node_type,
            "metabolic_centrality": round(self.metabolic_centrality, 4),
            "energy_efficiency": round(self.energy_efficiency, 4),
            "context_relevance": round(self.context_relevance, 4),
            "relational_degree": round(self.relational_degree, 4),
            "hermes_value": current_value.to_dict(),
            "connections": list(self.connections),
            "energy_consumed": round(self.energy_consumed, 4),
            "value_produced": round(self.value_produced, 4)
        }

class HermesEngine:
    """
    Motor HERMES - Optimizador de Flujo de Valor Energético
    
    Funciones:
    1. Observar el grafo ontológico
    2. Calcular gradientes de valor
    3. Sugerir rutas de transición óptimas
    4. Aprender de resultados (retroalimentación)
    """
    
    def __init__(self):
        self.nodes: Dict[str, HermesNode] = {}
        self.context = SystemContext()
        self.value_cache: Dict[str, HermesValue] = {}
        self.transition_history: List[TransitionPath] = []
        self.flow_state = FlowState.STAGNANT
        self.total_value_generated = 0.0
        self.total_energy_optimized = 0.0
        self.optimization_cycles = 0
        self._initialize_core_nodes()
    
    def _initialize_core_nodes(self):
        core_nodes = [
            ("scheduler_node", "compute"),
            ("cache_node", "memory"),
            ("ram_node", "memory"),
            ("cpu_node", "compute"),
            ("network_node", "io"),
            ("storage_node", "memory"),
            ("energy_node", "energy"),
            ("dispatcher_node", "compute")
        ]
        
        for node_id, node_type in core_nodes:
            self.nodes[node_id] = HermesNode(node_id, node_type)
        
        connections = [
            ("scheduler_node", "cpu_node"),
            ("scheduler_node", "cache_node"),
            ("cache_node", "ram_node"),
            ("cpu_node", "cache_node"),
            ("network_node", "cache_node"),
            ("storage_node", "ram_node"),
            ("energy_node", "cpu_node"),
            ("dispatcher_node", "scheduler_node")
        ]
        
        for source, target in connections:
            if source in self.nodes and target in self.nodes:
                self.nodes[source].connections.add(target)
                self.nodes[target].connections.add(source)
        
        self._calculate_initial_metrics()
    
    def _calculate_initial_metrics(self):
        for node_id, node in self.nodes.items():
            degree = len(node.connections) / max(1, len(self.nodes) - 1)
            node.update_metrics(degree=degree)
            
            centrality = self._calculate_betweenness_centrality(node_id)
            node.update_metrics(centrality=centrality)
    
    def _calculate_betweenness_centrality(self, target_node: str) -> float:
        if len(self.nodes) < 3:
            return 0.5
        
        paths_through = 0
        total_paths = 0
        
        for source in self.nodes:
            for dest in self.nodes:
                if source != dest and source != target_node and dest != target_node:
                    if target_node in self.nodes[source].connections:
                        if dest in self.nodes[target_node].connections:
                            paths_through += 1
                    total_paths += 1
        
        if total_paths == 0:
            return 0.5
        
        return min(1.0, paths_through / total_paths + 0.3)
    
    def update_context(self, 
                       energy_level: Optional[float] = None,
                       mode: Optional[str] = None,
                       stress: Optional[float] = None):
        if energy_level is not None:
            self.context.energy_level = max(0.0, min(1.0, energy_level))
        
        if mode is not None:
            try:
                self.context.operative_mode = OperativeMode(mode)
            except ValueError:
                pass
        
        if stress is not None:
            self.context.stress_level = max(0.0, min(1.0, stress))
        
        for node in self.nodes.values():
            relevance = self.context.relevance_multiplier(node.node_type)
            stress_modifier = 1.0 - (self.context.stress_level * 0.3)
            node.update_metrics(relevance=relevance * stress_modifier * 0.5 + 0.25)
        
        self.value_cache.clear()
    
    def calculate_node_value(self, node_id: str) -> Optional[HermesValue]:
        if node_id not in self.nodes:
            return None
        
        if node_id in self.value_cache:
            cached = self.value_cache[node_id]
            if time.time() - cached.timestamp < 1.0:
                return cached
        
        value = self.nodes[node_id].calculate_hermes_value()
        self.value_cache[node_id] = value
        return value
    
    def calculate_transition_value(self, source: str, target: str) -> Optional[TransitionPath]:
        if source not in self.nodes or target not in self.nodes:
            return None
        
        source_value = self.calculate_node_value(source)
        target_value = self.calculate_node_value(target)
        
        if source_value is None or target_value is None:
            return None
        
        is_connected = target in self.nodes[source].connections
        connection_bonus = 1.5 if is_connected else 0.5
        
        energy_cost = 0.1 * (1.0 - self.nodes[source].energy_efficiency)
        if not is_connected:
            energy_cost *= 2.0
        
        expected_benefit = target_value.normalized * connection_bonus
        
        hermes_value = (expected_benefit - energy_cost) * self.context.energy_level
        
        confidence = 0.5 + (0.5 * (1.0 - target_value.volatility))
        
        return TransitionPath(
            source=source,
            target=target,
            hermes_value=hermes_value,
            energy_cost=energy_cost,
            expected_benefit=expected_benefit,
            confidence=confidence
        )
    
    def suggest_optimal_paths(self, 
                              start_node: Optional[str] = None, 
                              limit: int = 5) -> FlowRecommendation:
        all_transitions: List[TransitionPath] = []
        
        sources = [start_node] if start_node and start_node in self.nodes else list(self.nodes.keys())
        
        for source in sources:
            for target in self.nodes[source].connections:
                transition = self.calculate_transition_value(source, target)
                if transition and transition.hermes_value > 0:
                    all_transitions.append(transition)
        
        all_transitions.sort(key=lambda t: t.hermes_value, reverse=True)
        
        best_paths = all_transitions[:limit]
        
        total_value = sum(p.hermes_value for p in best_paths)
        energy_savings = sum(p.expected_benefit - p.energy_cost for p in best_paths)
        
        if not best_paths:
            priority = "low"
            rationale = "No hay transiciones de valor positivo disponibles"
        elif total_value > 1.0:
            priority = "high"
            rationale = f"Rutas de alto valor detectadas: {len(best_paths)} transiciones óptimas"
        elif total_value > 0.5:
            priority = "medium"
            rationale = f"Flujo moderado disponible: optimización recomendada"
        else:
            priority = "low"
            rationale = "Sistema en equilibrio, optimización opcional"
        
        self._update_flow_state(total_value)
        
        return FlowRecommendation(
            paths=best_paths,
            total_value=total_value,
            estimated_energy_savings=energy_savings,
            priority=priority,
            rationale=rationale
        )
    
    def _update_flow_state(self, total_value: float):
        if total_value < 0.1:
            self.flow_state = FlowState.STAGNANT
        elif total_value < 0.5:
            self.flow_state = FlowState.FLOWING
        elif total_value < 1.5:
            self.flow_state = FlowState.OPTIMAL
        else:
            self.flow_state = FlowState.SATURATED
    
    def execute_optimization_cycle(self) -> dict:
        """
        Ejecuta un ciclo completo de optimización HERMES:
        1. Observar estado actual
        2. Calcular valores para todos los nodos
        3. Identificar rutas óptimas
        4. Generar recomendaciones
        """
        self.optimization_cycles += 1
        cycle_start = time.time()
        
        node_values = {}
        for node_id in self.nodes:
            value = self.calculate_node_value(node_id)
            if value:
                node_values[node_id] = value.to_dict()
        
        sorted_nodes = sorted(
            node_values.items(),
            key=lambda x: x[1]["normalized"],
            reverse=True
        )
        
        recommendation = self.suggest_optimal_paths(limit=5)
        
        if recommendation.paths:
            for path in recommendation.paths:
                self.total_value_generated += path.hermes_value
                self.total_energy_optimized += max(0, path.expected_benefit - path.energy_cost)
            self.transition_history.extend(recommendation.paths)
            if len(self.transition_history) > 1000:
                self.transition_history = self.transition_history[-1000:]
        
        cycle_duration = time.time() - cycle_start
        
        return {
            "cycle": self.optimization_cycles,
            "duration_ms": round(cycle_duration * 1000, 2),
            "flow_state": self.flow_state.value,
            "context": {
                "energy_level": round(self.context.energy_level, 4),
                "operative_mode": self.context.operative_mode.value,
                "stress_level": round(self.context.stress_level, 4)
            },
            "node_ranking": [
                {"node": node_id, **values}
                for node_id, values in sorted_nodes[:5]
            ],
            "recommendation": recommendation.to_dict(),
            "cumulative": {
                "total_value_generated": round(self.total_value_generated, 4),
                "total_energy_optimized": round(self.total_energy_optimized, 4),
                "transitions_processed": len(self.transition_history)
            }
        }
    
    def register_node(self, node_id: str, node_type: str = "generic", 
                      connections: Optional[List[str]] = None) -> dict:
        if node_id not in self.nodes:
            self.nodes[node_id] = HermesNode(node_id, node_type)
        
        if connections:
            for conn in connections:
                if conn in self.nodes:
                    self.nodes[node_id].connections.add(conn)
                    self.nodes[conn].connections.add(node_id)
        
        self._calculate_initial_metrics()
        
        return self.nodes[node_id].to_dict()
    
    def update_node_efficiency(self, node_id: str, 
                                energy_consumed: float, 
                                value_produced: float) -> Optional[dict]:
        if node_id not in self.nodes:
            return None
        
        node = self.nodes[node_id]
        node.energy_consumed += energy_consumed
        node.value_produced += value_produced
        
        if node.energy_consumed > 0:
            efficiency = min(1.0, node.value_produced / (node.energy_consumed + 0.01))
            node.update_metrics(efficiency=efficiency)
        
        return node.to_dict()
    
    def get_status(self) -> dict:
        return {
            "engine": "HERMES",
            "version": "1.0.0",
            "flow_state": self.flow_state.value,
            "optimization_cycles": self.optimization_cycles,
            "nodes_tracked": len(self.nodes),
            "context": {
                "energy_level": round(self.context.energy_level, 4),
                "operative_mode": self.context.operative_mode.value,
                "stress_level": round(self.context.stress_level, 4),
                "active_flows": self.context.active_flows
            },
            "cumulative": {
                "total_value_generated": round(self.total_value_generated, 4),
                "total_energy_optimized": round(self.total_energy_optimized, 4),
                "transitions_processed": len(self.transition_history)
            },
            "nodes": {
                node_id: node.to_dict()
                for node_id, node in self.nodes.items()
            }
        }
    
    def get_value_ranking(self) -> List[dict]:
        rankings = []
        for node_id, node in self.nodes.items():
            value = self.calculate_node_value(node_id)
            if value:
                rankings.append({
                    "node": node_id,
                    "type": node.node_type,
                    "hermes_value": value.normalized,
                    "metabolic_centrality": node.metabolic_centrality,
                    "energy_efficiency": node.energy_efficiency,
                    "context_relevance": node.context_relevance,
                    "relational_degree": node.relational_degree
                })
        
        rankings.sort(key=lambda x: x["hermes_value"], reverse=True)
        return rankings


hermes_engine = HermesEngine()


def get_hermes_status() -> dict:
    return hermes_engine.get_status()

def optimize_flow(start_node: Optional[str] = None) -> dict:
    return hermes_engine.execute_optimization_cycle()

def update_hermes_context(energy: Optional[float] = None, 
                          mode: Optional[str] = None,
                          stress: Optional[float] = None) -> dict:
    hermes_engine.update_context(energy_level=energy, mode=mode, stress=stress)
    return hermes_engine.get_status()

def register_hermes_node(node_id: str, node_type: str = "generic",
                         connections: Optional[List[str]] = None) -> dict:
    return hermes_engine.register_node(node_id, node_type, connections)

def get_value_ranking() -> List[dict]:
    return hermes_engine.get_value_ranking()

def suggest_transitions(start_node: Optional[str] = None, limit: int = 5) -> dict:
    recommendation = hermes_engine.suggest_optimal_paths(start_node, limit)
    return recommendation.to_dict()
