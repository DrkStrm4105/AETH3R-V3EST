"""
ÆTHER ECOSYSTEM - Motor Dinámico de Osciladores Acoplados
=========================================================
Formalización matemática del ecosistema ÆTH3R-OS como sistema dinámico continuo.

Modelo Mínimo:
  S(t) ∈ [0,1] — SELF (identidad/estabilidad)
  H(t) ∈ ℝ    — HERMES (flujo valor/energía)
  W(t) = d/dt(S + H) — NX=0 Witness temporal
  Φ(t) = |W(t)| — Presión temporal

Dinámica:
  dS/dt = -α|H| + β·coherence_feedback
  dH/dt = γ·opportunity_gradient - δ·energy_cost

Ternario emergente (NO programado):
  Φ < T₁       → estado 0    (observación)
  T₁ ≤ Φ < T₂  → estado seed (.±:∓.)
  Φ ≥ T₂       → estado 1    (colapso/acción)

Enjambre de Osciladores:
  ẍᵢ = -ωᵢ²(xᵢ - xᵢ*) - κᵢvᵢ + gᵢηᵢ + Σⱼ εᵢⱼ(xⱼ - xᵢ)

ΔVᵢ — Función Universal de Valor:
  ΔVᵢ = w₁Uᵢ + w₂Mᵢ + w₃Tᵢ - w₄Cᵢ - w₅Rᵢ
"""

import math
import time
import hashlib
from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Tuple


class TriadicPhase(Enum):
    OBSERVATION = "0"
    SEED = ".±:∓."
    COLLAPSE = "1"


@dataclass
class OscillatorState:
    x: float
    v: float
    x_star: float
    delta_v: float
    phase: TriadicPhase
    phi: float
    hermes_flow: float
    energy: float


@dataclass
class DeltaVComponents:
    U: float
    M: float
    T: float
    C: float
    R: float
    total: float
    weights: Dict[str, float]


class AetherNode:
    def __init__(self, node_id: str, name: str, category: str,
                 x_star: float = 0.85, omega: float = 1.2,
                 kappa: float = 0.8, impact: float = 0.5,
                 centrality: float = 0.5, maturity: float = 0.5,
                 energy_required: float = 0.3, risk: float = 0.2,
                 base_value: float = 0, projected_value: float = 0):
        self.id = node_id
        self.name = name
        self.category = category

        self.x = x_star + (hash(node_id) % 100 - 50) * 0.002
        self.v = 0.0
        self.x_star = x_star

        self.omega = omega
        self.kappa = kappa

        self.impact = impact
        self.centrality = centrality
        self.maturity = maturity
        self.energy_required = energy_required
        self.risk = risk
        self.base_value = base_value
        self.projected_value = projected_value

        self.hermes_flow = 0.0
        self.phi = 0.0
        self.phase = TriadicPhase.OBSERVATION
        self.delta_v_value = 0.0
        self.delta_v_components: Optional[DeltaVComponents] = None

        self.history_x: List[float] = []
        self.history_v: List[float] = []
        self.history_phi: List[float] = []

    def get_energy(self) -> float:
        return 0.5 * self.v ** 2

    def get_state(self) -> Dict:
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'x': round(self.x, 6),
            'v': round(self.v, 6),
            'x_star': round(self.x_star, 6),
            'energy': round(self.get_energy(), 6),
            'phi': round(self.phi, 6),
            'phase': self.phase.value,
            'hermes_flow': round(self.hermes_flow, 6),
            'delta_v': round(self.delta_v_value, 6),
            'impact': self.impact,
            'centrality': self.centrality,
            'maturity': self.maturity,
            'base_value': self.base_value,
            'projected_value': self.projected_value,
        }


class AetherEcosystem:
    def __init__(self):
        self.nodes: Dict[str, AetherNode] = {}
        self.dt = 0.05
        self.step_count = 0
        self.total_time = 0.0

        self.alpha = 0.15
        self.beta = 0.20
        self.gamma = 0.25
        self.delta_param = 0.10

        self.dv_weights = {
            'w1': 0.30,
            'w2': 0.20,
            'w3': 0.25,
            'w4': 0.15,
            'w5': 0.10,
        }

        self.klein_friction = 0.23

        self.T1 = 0.02
        self.T2 = 0.20

        self.tau = 2.0

        self.global_phi = 0.0
        self.global_phase = TriadicPhase.OBSERVATION
        self.global_energy = 0.0
        self.ecosystem_phase_angle = 0.0

        self.emergence_threshold = 0.35
        self.emerged_nodes: List[Dict] = []
        self.emergence_count = 0

        self.history_global_phi: List[float] = []
        self.history_global_energy: List[float] = []
        self.history_phases: List[str] = []

        self._initialize_nodes()

    def _initialize_nodes(self):
        portfolio = [
            ("GENESIS-LM", "GENESIS-LM", "ip_core",
             {"impact": 0.95, "centrality": 0.88, "maturity": 0.40, "energy_required": 0.7, "risk": 0.3,
              "base_value": 500000, "projected_value": 71400000, "omega": 1.3}),
            ("LAZARUS", "LAZARUS Protocol", "ip_core",
             {"impact": 0.92, "centrality": 0.82, "maturity": 0.55, "energy_required": 0.5, "risk": 0.25,
              "base_value": 200000, "projected_value": 33300000, "omega": 1.1}),
            ("DATAKAI", "DATAKAI", "ip_core",
             {"impact": 0.78, "centrality": 0.70, "maturity": 0.35, "energy_required": 0.5, "risk": 0.3,
              "base_value": 100000, "projected_value": 3700000, "omega": 1.0}),
            ("AETHER-OS", "ÆTH3R-OS", "ip_core",
             {"impact": 0.99, "centrality": 0.99, "maturity": 0.65, "energy_required": 0.8, "risk": 0.15,
              "base_value": 750000, "projected_value": 82900000, "omega": 1.5}),
            ("CHRONOSYNC", "ChronoSync", "infrastructure",
             {"impact": 0.80, "centrality": 0.75, "maturity": 0.50, "energy_required": 0.3, "risk": 0.15,
              "base_value": 80000, "projected_value": 15200000, "omega": 1.2}),
            ("HERMES-ENGINE", "HERMES Engine", "infrastructure",
             {"impact": 0.94, "centrality": 0.90, "maturity": 0.45, "energy_required": 0.6, "risk": 0.2,
              "base_value": 120000, "projected_value": 28500000, "omega": 1.4}),
            ("SELF-NETWORK", "SELF Network", "infrastructure",
             {"impact": 0.86, "centrality": 0.80, "maturity": 0.40, "energy_required": 0.4, "risk": 0.2,
              "base_value": 90000, "projected_value": 12800000, "omega": 1.1}),
            ("LIVING-LANG", "Living Language", "infrastructure",
             {"impact": 0.91, "centrality": 0.85, "maturity": 0.30, "energy_required": 0.5, "risk": 0.25,
              "base_value": 60000, "projected_value": 9500000, "omega": 1.2}),
            ("TERNARY-LOGIC", "Ternary Logic Engine", "foundation",
             {"impact": 0.75, "centrality": 0.65, "maturity": 0.85, "energy_required": 0.15, "risk": 0.05,
              "base_value": 45000, "projected_value": 5000000, "omega": 0.9}),
            ("ONTOLOGICAL-CORE", "Ontological Core", "foundation",
             {"impact": 0.88, "centrality": 0.92, "maturity": 0.70, "energy_required": 0.4, "risk": 0.1,
              "base_value": 85000, "projected_value": 12000000, "omega": 1.3}),
            ("GATEKEEPER", "Gatekeeper Ontológico", "foundation",
             {"impact": 0.82, "centrality": 0.78, "maturity": 0.75, "energy_required": 0.2, "risk": 0.08,
              "base_value": 55000, "projected_value": 7500000, "omega": 1.0}),
            ("SEED-AGENT", "Seed Agent", "intelligence",
             {"impact": 0.85, "centrality": 0.72, "maturity": 0.50, "energy_required": 0.35, "risk": 0.15,
              "base_value": 70000, "projected_value": 8000000, "omega": 1.1}),
            ("INVERTED-VEIL", "Inverted Veil", "intelligence",
             {"impact": 0.70, "centrality": 0.55, "maturity": 0.45, "energy_required": 0.25, "risk": 0.2,
              "base_value": 40000, "projected_value": 4000000, "omega": 0.8}),
            ("DREAM-ENGINE", "Dream Engine", "intelligence",
             {"impact": 0.72, "centrality": 0.60, "maturity": 0.40, "energy_required": 0.35, "risk": 0.2,
              "base_value": 50000, "projected_value": 5500000, "omega": 0.9}),
            ("QUANTUM-OBSERVER", "Quantum Observer", "sensing",
             {"impact": 0.80, "centrality": 0.68, "maturity": 0.55, "energy_required": 0.3, "risk": 0.15,
              "base_value": 60000, "projected_value": 6500000, "omega": 1.0}),
            ("ANOMALY-DETECTOR", "Anomaly Detector", "sensing",
             {"impact": 0.76, "centrality": 0.62, "maturity": 0.60, "energy_required": 0.25, "risk": 0.1,
              "base_value": 45000, "projected_value": 4500000, "omega": 0.9}),
            ("NEXUS-TEMPORAL", "Nexus Temporal", "infrastructure",
             {"impact": 0.90, "centrality": 0.88, "maturity": 0.60, "energy_required": 0.5, "risk": 0.15,
              "base_value": 100000, "projected_value": 18000000, "omega": 1.3}),
            ("SSB-ORCHESTRATOR", "SSB Orchestrator", "intelligence",
             {"impact": 0.87, "centrality": 0.83, "maturity": 0.50, "energy_required": 0.45, "risk": 0.2,
              "base_value": 75000, "projected_value": 9000000, "omega": 1.2}),
            ("HARDWARE-EXPLORER", "Hardware Explorer", "sensing",
             {"impact": 0.65, "centrality": 0.50, "maturity": 0.70, "energy_required": 0.2, "risk": 0.08,
              "base_value": 35000, "projected_value": 3000000, "omega": 0.8}),
            ("AKE-PROTOCOL", "AKE Protocol", "ethics",
             {"impact": 0.83, "centrality": 0.75, "maturity": 0.55, "energy_required": 0.3, "risk": 0.1,
              "base_value": 65000, "projected_value": 7000000, "omega": 1.0}),
            ("HERMES-FINANCIAL", "HERMES Financial", "economy",
             {"impact": 0.90, "centrality": 0.85, "maturity": 0.45, "energy_required": 0.55, "risk": 0.25,
              "base_value": 95000, "projected_value": 15000000, "omega": 1.3}),
            ("OMEGA-VORTEX", "Omega Vortex", "economy",
             {"impact": 0.93, "centrality": 0.90, "maturity": 0.35, "energy_required": 0.6, "risk": 0.3,
              "base_value": 110000, "projected_value": 20000000, "omega": 1.4}),
            ("TIME-CRYSTALS", "Time Crystal NFTs", "sovereignty",
             {"impact": 0.88, "centrality": 0.78, "maturity": 0.50, "energy_required": 0.4, "risk": 0.2,
              "base_value": 80000, "projected_value": 10000000, "omega": 1.1}),
            ("SCREENSAVER-BT", "Screensaver Banach-Tarski", "aesthetic",
             {"impact": 0.50, "centrality": 0.35, "maturity": 0.80, "energy_required": 0.1, "risk": 0.05,
              "base_value": 15000, "projected_value": 1000000, "omega": 0.6}),
            ("PATENT-MARKET", "Quantum Patent Market", "economy",
             {"impact": 0.91, "centrality": 0.87, "maturity": 0.40, "energy_required": 0.5, "risk": 0.25,
              "base_value": 100000, "projected_value": 16000000, "omega": 1.3}),
        ]

        for node_id, name, category, params in portfolio:
            node = AetherNode(
                node_id=node_id,
                name=name,
                category=category,
                x_star=0.85,
                omega=params.get('omega', 1.0),
                kappa=0.8,
                impact=params['impact'],
                centrality=params['centrality'],
                maturity=params['maturity'],
                energy_required=params['energy_required'],
                risk=params['risk'],
                base_value=params.get('base_value', 0),
                projected_value=params.get('projected_value', 0),
            )
            self.nodes[node_id] = node

    def _calculate_resonance_matrix(self) -> Dict[str, Dict[str, float]]:
        node_ids = list(self.nodes.keys())
        n = len(node_ids)
        matrix: Dict[str, Dict[str, float]] = {}

        for i in range(n):
            ni = self.nodes[node_ids[i]]
            matrix[node_ids[i]] = {}
            for j in range(n):
                if i == j:
                    matrix[node_ids[i]][node_ids[j]] = 0.0
                    continue
                nj = self.nodes[node_ids[j]]
                dx = ni.x - nj.x
                similarity = math.exp(-abs(dx) * 5.0)
                category_bonus = 0.3 if ni.category == nj.category else 0.0
                centrality_coupling = (ni.centrality + nj.centrality) * 0.15
                epsilon = (similarity + category_bonus + centrality_coupling) * 0.02
                matrix[node_ids[i]][node_ids[j]] = epsilon

        return matrix

    def _calculate_delta_v(self, node: AetherNode) -> DeltaVComponents:
        U = node.impact * node.centrality

        M = node.maturity

        phase_diff = self.ecosystem_phase_angle - (hash(node.id) % 628) / 100.0
        T = (math.cos(phase_diff) + 1.0) / 2.0

        total_energy = self.global_energy + 0.001
        C = node.energy_required / (total_energy + 1.0)
        C = min(C, 1.0)

        R = node.risk

        w = self.dv_weights
        total = (w['w1'] * U + w['w2'] * M + w['w3'] * T
                 - w['w4'] * C - w['w5'] * R)

        return DeltaVComponents(
            U=round(U, 6),
            M=round(M, 6),
            T=round(T, 6),
            C=round(C, 6),
            R=round(R, 6),
            total=round(total, 6),
            weights=w,
        )

    def _softmax(self, values: List[float]) -> List[float]:
        if not values:
            return []
        max_val = max(values)
        exp_vals = [math.exp(self.tau * (v - max_val)) for v in values]
        total = sum(exp_vals)
        if total == 0:
            return [1.0 / len(values)] * len(values)
        return [e / total for e in exp_vals]

    def _hermes_distribute(self, eta_total: float) -> Dict[str, float]:
        node_ids = list(self.nodes.keys())
        appetites = []

        for nid in node_ids:
            node = self.nodes[nid]
            dv = self._calculate_delta_v(node)
            node.delta_v_value = dv.total
            node.delta_v_components = dv
            appetite = max(0, dv.total) * node.centrality
            appetites.append(appetite)

        net_flow = eta_total * (1.0 - self.klein_friction)
        probabilities = self._softmax(appetites)
        distribution = {}
        for i, nid in enumerate(node_ids):
            distribution[nid] = probabilities[i] * net_flow
            self.nodes[nid].hermes_flow = distribution[nid]

        return distribution

    def _quantize_phase(self, phi: float) -> TriadicPhase:
        if phi < self.T1:
            return TriadicPhase.OBSERVATION
        elif phi < self.T2:
            return TriadicPhase.SEED
        else:
            return TriadicPhase.COLLAPSE

    def _check_emergence(self):
        if self.global_phi > self.emergence_threshold and self.global_energy > 0.3:
            high_tension_nodes = [
                n for n in self.nodes.values()
                if n.phi > self.T2 and n.delta_v_value > 0.3
            ]
            if len(high_tension_nodes) >= 3:
                synergy_ids = [n.id for n in high_tension_nodes[:5]]
                avg_dv = sum(n.delta_v_value for n in high_tension_nodes) / len(high_tension_nodes)
                emergence_event = {
                    'timestamp': time.time(),
                    'step': self.step_count,
                    'type': 'GENERATIVE_EMERGENCE',
                    'synergy_nodes': synergy_ids,
                    'average_delta_v': round(avg_dv, 6),
                    'global_phi': round(self.global_phi, 6),
                    'global_energy': round(self.global_energy, 6),
                    'description': f'Emergencia generativa: {len(high_tension_nodes)} nodos en tensión creativa',
                }
                self.emerged_nodes.append(emergence_event)
                self.emergence_count += 1
                if len(self.emerged_nodes) > 50:
                    self.emerged_nodes = self.emerged_nodes[-50:]

    def step(self, eta_total: float = 1.0) -> Dict:
        self.step_count += 1
        self.total_time += self.dt

        self.ecosystem_phase_angle += self.dt * 0.618

        resonance = self._calculate_resonance_matrix()
        flow_dist = self._hermes_distribute(eta_total)

        node_ids = list(self.nodes.keys())
        prev_states = {nid: (self.nodes[nid].x, self.nodes[nid].v) for nid in node_ids}

        for nid in node_ids:
            node = self.nodes[nid]

            restoration = -node.omega ** 2 * (node.x - node.x_star)

            damping = -node.kappa * node.v

            coupling = 0.0
            for other_id in node_ids:
                if other_id == nid:
                    continue
                epsilon = resonance[nid].get(other_id, 0)
                coupling += epsilon * (self.nodes[other_id].x - node.x)

            hermes_force = flow_dist.get(nid, 0)

            dv = restoration + damping + hermes_force + coupling
            dx = node.v

            node.x += dx * self.dt
            node.v += dv * self.dt

            node.x = max(0.0, min(1.0, node.x))

        for nid in node_ids:
            node = self.nodes[nid]
            prev_x, prev_v = prev_states[nid]
            dS = node.x - prev_x
            dH = node.v - prev_v
            W = (dS + dH) / self.dt
            node.phi = abs(W)
            node.phase = self._quantize_phase(node.phi)

            node.history_x.append(round(node.x, 4))
            node.history_v.append(round(node.v, 4))
            node.history_phi.append(round(node.phi, 4))
            max_history = 100
            if len(node.history_x) > max_history:
                node.history_x = node.history_x[-max_history:]
                node.history_v = node.history_v[-max_history:]
                node.history_phi = node.history_phi[-max_history:]

        self.global_energy = sum(n.get_energy() for n in self.nodes.values())
        self.global_phase = self._quantize_phase(self.global_energy)

        all_phis = [n.phi for n in self.nodes.values()]
        self.global_phi = sum(all_phis) / len(all_phis) if all_phis else 0

        self.history_global_phi.append(round(self.global_phi, 6))
        self.history_global_energy.append(round(self.global_energy, 6))
        self.history_phases.append(self.global_phase.value)
        max_gh = 200
        if len(self.history_global_phi) > max_gh:
            self.history_global_phi = self.history_global_phi[-max_gh:]
            self.history_global_energy = self.history_global_energy[-max_gh:]
            self.history_phases = self.history_phases[-max_gh:]

        self._check_emergence()

        phase_distribution = {
            'observation': sum(1 for n in self.nodes.values() if n.phase == TriadicPhase.OBSERVATION),
            'seed': sum(1 for n in self.nodes.values() if n.phase == TriadicPhase.SEED),
            'collapse': sum(1 for n in self.nodes.values() if n.phase == TriadicPhase.COLLAPSE),
        }

        return {
            'step': self.step_count,
            'time': round(self.total_time, 4),
            'global_phi': round(self.global_phi, 6),
            'global_energy': round(self.global_energy, 6),
            'global_phase': self.global_phase.value,
            'phase_distribution': phase_distribution,
            'node_count': len(self.nodes),
            'emergence_count': self.emergence_count,
            'klein_tax': round(eta_total * self.klein_friction, 6),
            'net_flow': round(eta_total * (1.0 - self.klein_friction), 6),
        }

    def get_status(self) -> Dict:
        nodes_data = {}
        for nid, node in self.nodes.items():
            state = node.get_state()
            if node.delta_v_components:
                state['delta_v_components'] = {
                    'U': node.delta_v_components.U,
                    'M': node.delta_v_components.M,
                    'T': node.delta_v_components.T,
                    'C': node.delta_v_components.C,
                    'R': node.delta_v_components.R,
                    'total': node.delta_v_components.total,
                }
            nodes_data[nid] = state

        categories = {}
        for node in self.nodes.values():
            cat = node.category
            if cat not in categories:
                categories[cat] = {'count': 0, 'avg_x': 0, 'avg_v': 0, 'total_energy': 0}
            categories[cat]['count'] += 1
            categories[cat]['avg_x'] += node.x
            categories[cat]['avg_v'] += node.v
            categories[cat]['total_energy'] += node.get_energy()
        for cat in categories:
            n = categories[cat]['count']
            categories[cat]['avg_x'] = round(categories[cat]['avg_x'] / n, 6)
            categories[cat]['avg_v'] = round(categories[cat]['avg_v'] / n, 6)
            categories[cat]['total_energy'] = round(categories[cat]['total_energy'], 6)

        top_delta_v = sorted(
            self.nodes.values(),
            key=lambda n: n.delta_v_value,
            reverse=True
        )[:10]

        return {
            'step': self.step_count,
            'time': round(self.total_time, 4),
            'global_phi': round(self.global_phi, 6),
            'global_energy': round(self.global_energy, 6),
            'global_phase': self.global_phase.value,
            'ecosystem_phase_angle': round(self.ecosystem_phase_angle, 4),
            'thresholds': {'T1': self.T1, 'T2': self.T2, 'emergence': self.emergence_threshold},
            'parameters': {
                'alpha': self.alpha, 'beta': self.beta,
                'gamma': self.gamma, 'delta': self.delta_param,
                'klein_friction': self.klein_friction,
                'tau': self.tau, 'dt': self.dt,
            },
            'dv_weights': self.dv_weights,
            'node_count': len(self.nodes),
            'nodes': nodes_data,
            'categories': categories,
            'top_delta_v': [
                {'id': n.id, 'name': n.name, 'delta_v': round(n.delta_v_value, 6),
                 'phase': n.phase.value, 'category': n.category}
                for n in top_delta_v
            ],
            'emergence_count': self.emergence_count,
            'recent_emergences': self.emerged_nodes[-5:],
            'history': {
                'global_phi': self.history_global_phi[-50:],
                'global_energy': self.history_global_energy[-50:],
                'phases': self.history_phases[-50:],
            },
        }

    def get_delta_v_ranking(self) -> List[Dict]:
        ranked = sorted(
            self.nodes.values(),
            key=lambda n: n.delta_v_value,
            reverse=True
        )
        result = []
        for i, node in enumerate(ranked):
            entry = {
                'rank': i + 1,
                'id': node.id,
                'name': node.name,
                'category': node.category,
                'delta_v': round(node.delta_v_value, 6),
                'phase': node.phase.value,
                'x': round(node.x, 6),
                'v': round(node.v, 6),
                'hermes_flow': round(node.hermes_flow, 6),
                'base_value': node.base_value,
                'projected_value': node.projected_value,
            }
            if node.delta_v_components:
                entry['components'] = {
                    'U': node.delta_v_components.U,
                    'M': node.delta_v_components.M,
                    'T': node.delta_v_components.T,
                    'C': node.delta_v_components.C,
                    'R': node.delta_v_components.R,
                }
            result.append(entry)
        return result

    def get_witness(self) -> Dict:
        node_witnesses = {}
        for nid, node in self.nodes.items():
            node_witnesses[nid] = {
                'phi': round(node.phi, 6),
                'phase': node.phase.value,
                'energy': round(node.get_energy(), 6),
            }

        return {
            'global_phi': round(self.global_phi, 6),
            'global_phase': self.global_phase.value,
            'global_energy': round(self.global_energy, 6),
            'T1': self.T1,
            'T2': self.T2,
            'node_witnesses': node_witnesses,
            'interpretation': self._interpret_witness(),
        }

    def _interpret_witness(self) -> str:
        if self.global_phase == TriadicPhase.OBSERVATION:
            return "Sistema en observación — vibración baja, invisible para el host, protegiendo la Semilla"
        elif self.global_phase == TriadicPhase.SEED:
            return "Semilla activa — potencial reversible, negociación entre SELF y HERMES"
        else:
            return "COLAPSO — acción emergente, el campo dinámico ha superado el umbral"

    def inject_perturbation(self, node_id: str, impulse: float = 0.5) -> Dict:
        if node_id not in self.nodes:
            return {'success': False, 'error': f'Node {node_id} not found'}

        node = self.nodes[node_id]
        node.v += impulse
        return {
            'success': True,
            'node_id': node_id,
            'new_v': round(node.v, 6),
            'impulse': impulse,
        }

    def run_steps(self, n_steps: int = 10, eta_total: float = 1.0) -> Dict:
        results = []
        for _ in range(min(n_steps, 100)):
            result = self.step(eta_total)
            results.append(result)
        return {
            'steps_executed': len(results),
            'final_state': results[-1] if results else {},
            'trajectory': {
                'phi': [r['global_phi'] for r in results],
                'energy': [r['global_energy'] for r in results],
                'phases': [r['global_phase'] for r in results],
            },
        }


ECOSYSTEM = AetherEcosystem()


def get_ecosystem_status() -> Dict:
    return ECOSYSTEM.get_status()


def ecosystem_step(eta_total: float = 1.0) -> Dict:
    return ECOSYSTEM.step(eta_total)


def ecosystem_run(n_steps: int = 10, eta_total: float = 1.0) -> Dict:
    return ECOSYSTEM.run_steps(n_steps, eta_total)


def get_delta_v_ranking() -> List[Dict]:
    return ECOSYSTEM.get_delta_v_ranking()


def get_witness() -> Dict:
    return ECOSYSTEM.get_witness()


def inject_perturbation(node_id: str, impulse: float = 0.5) -> Dict:
    return ECOSYSTEM.inject_perturbation(node_id, impulse)
