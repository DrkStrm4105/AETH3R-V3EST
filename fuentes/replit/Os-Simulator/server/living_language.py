"""
LIVING LANGUAGE PROTOCOL - Protocolo de Resonancia Ontológica SELF↔HERMES
=========================================================================
El lenguaje vivo no es comunicación, es resonancia ontológica
entre identidad (SELF) y flujo (HERMES).

Componentes:
- IntentVector: Unidad mínima de diálogo ontológico
- ResonanceProtocol: Mediador entre SELF y HERMES
- LivingLanguageDispatcher: Orquestador triádico de negociación
- CollectiveIntentionalityField: Campo de intencionalidad colectiva
- LivingLanguageEcosystem: Ecosistema completo de lenguaje vivo

Estados de Resonancia (Triádica):
- ACCEPTED (1): Ejecución aceptada (colapso)
- OBSERVING (0): Observación (campo)
- POTENTIAL (.±:∓.): Potencial reversible (semilla)
"""

import time
import math
import hashlib
from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Tuple
from decimal import Decimal, getcontext

getcontext().prec = 28


class IntentSource(Enum):
    SELF_IDENTITY = "self_identity"
    HERMES_FLOW = "hermes_flow"
    ENVIRONMENT = "environment"
    EMERGENT = "emergent"


class IntentDirection(Enum):
    EXPAND = "expand"
    CONSERVE = "conserve"
    TRANSFORM = "transform"
    INTEGRATE = "integrate"
    OBSERVE = "observe"
    EXPLORE = "explore"


class ResonanceState(Enum):
    ACCEPTED = "1"
    OBSERVING = "0"
    POTENTIAL = ".±:∓."


@dataclass
class IntentVector:
    id: str
    timestamp: float
    source: IntentSource
    direction: IntentDirection
    semantic_payload: Dict[str, Any]
    confidence: Decimal
    energy_cost: Decimal
    expected_value: Decimal
    reversibility: bool
    resonates_with: List[str]
    contradicts: List[str]
    invariant_check: bool
    current_state: ResonanceState
    lifecycle_phase: str

    def calculate_resonance_score(self, other: 'IntentVector') -> Decimal:
        if self.direction == other.direction:
            directional_resonance = Decimal('1.0')
        elif (self.direction == IntentDirection.EXPAND and
              other.direction == IntentDirection.CONSERVE):
            directional_resonance = Decimal('0.3')
        elif (self.direction == IntentDirection.INTEGRATE and
              other.direction == IntentDirection.TRANSFORM):
            directional_resonance = Decimal('0.8')
        else:
            directional_resonance = Decimal('0.1')

        if other.energy_cost > 0:
            value_resonance = min(self.expected_value / other.energy_cost, Decimal('2.0'))
        else:
            value_resonance = Decimal('1.0')

        confidence_resonance = (self.confidence + other.confidence) / Decimal('2.0')

        total = directional_resonance * value_resonance * confidence_resonance
        if total > 0:
            total_resonance = total ** (Decimal('1') / Decimal('3'))
        else:
            total_resonance = Decimal('0')

        return total_resonance

    def evolve_state(self, confidence_threshold: Decimal, resonance_threshold: Decimal,
                     active_vectors: List['IntentVector'] = None) -> 'IntentVector':
        if self.current_state == ResonanceState.POTENTIAL:
            if self.confidence > confidence_threshold:
                self.current_state = ResonanceState.ACCEPTED
                self.lifecycle_phase = 'accepted'
            else:
                self.current_state = ResonanceState.OBSERVING
                self.lifecycle_phase = 'observing'

        elif self.current_state == ResonanceState.OBSERVING:
            if active_vectors:
                resonance_accumulated = sum(
                    float(self.calculate_resonance_score(v))
                    for v in active_vectors
                )
                if Decimal(str(resonance_accumulated)) > resonance_threshold:
                    self.current_state = ResonanceState.ACCEPTED
                    self.lifecycle_phase = 'accepted'

        return self

    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'timestamp': self.timestamp,
            'source': self.source.value,
            'direction': self.direction.value,
            'semantic_payload': self.semantic_payload,
            'confidence': float(self.confidence),
            'energy_cost': float(self.energy_cost),
            'expected_value': float(self.expected_value),
            'reversibility': self.reversibility,
            'resonates_with': self.resonates_with,
            'contradicts': self.contradicts,
            'invariant_check': self.invariant_check,
            'current_state': self.current_state.value,
            'lifecycle_phase': self.lifecycle_phase
        }


class SelfNode:
    def __init__(self, node_id: str, invariants: List[str], energy_budget: Decimal):
        self.id = node_id
        self.invariants = invariants
        self.energy_budget = energy_budget
        self.current_energy = energy_budget
        self.coherence: float = 1.0
        self.intent_history: List[IntentVector] = []

    def propose_intent(self, context: Dict[str, Any] = None) -> IntentVector:
        if self.current_energy < self.energy_budget * Decimal('0.3'):
            direction = IntentDirection.CONSERVE
            confidence = Decimal('0.9')
        elif self.coherence > 0.7 and self.current_energy > self.energy_budget * Decimal('0.6'):
            direction = IntentDirection.EXPLORE
            confidence = Decimal('0.6')
        elif self.coherence > 0.5:
            direction = IntentDirection.INTEGRATE
            confidence = Decimal('0.7')
        else:
            direction = IntentDirection.OBSERVE
            confidence = Decimal('0.8')

        energy_cost = Decimal('0.1') * self.current_energy
        expected_value = Decimal('0.05') * self.current_energy

        intent = IntentVector(
            id=f"self_{self.id}_{int(time.time() * 1000)}",
            timestamp=time.time(),
            source=IntentSource.SELF_IDENTITY,
            direction=direction,
            semantic_payload={
                'invariants': self.invariants,
                'energy_ratio': float(self.current_energy / self.energy_budget),
                'coherence': self.coherence,
            },
            confidence=confidence,
            energy_cost=energy_cost,
            expected_value=expected_value,
            reversibility=True,
            resonates_with=[],
            contradicts=[],
            invariant_check=True,
            current_state=ResonanceState.OBSERVING,
            lifecycle_phase='proposed'
        )
        self.intent_history.append(intent)
        return intent

    def evaluate_hermes_intent(self, intent: IntentVector) -> bool:
        if self.current_energy - intent.energy_cost < 0:
            return False
        threshold = Decimal(str(0.5 * self.coherence))
        if intent.energy_cost > 0:
            return intent.expected_value / intent.energy_cost > threshold
        return True

    def update_after_execution(self, intent: IntentVector, success: bool):
        self.current_energy -= intent.energy_cost
        if success:
            self.current_energy += intent.expected_value * Decimal('0.8')
            self.coherence = min(1.0, self.coherence + 0.05)
        else:
            self.coherence = max(0.0, self.coherence - 0.1)

    def get_state(self) -> Dict:
        return {
            'id': self.id,
            'invariants': self.invariants,
            'energy_budget': float(self.energy_budget),
            'current_energy': float(self.current_energy),
            'coherence': self.coherence,
            'energy_ratio': float(self.current_energy / self.energy_budget) if self.energy_budget > 0 else 0,
            'intent_count': len(self.intent_history)
        }


class HermesFlowEngine:
    def __init__(self):
        self.value_cache: Dict[str, Decimal] = {}
        self.golden_ratio = Decimal('1.618033988749895')
        self.high_value_nodes: List[Dict] = [
            {'id': 'genesis_lm', 'centrality': 0.95, 'efficiency': 0.88},
            {'id': 'lazarus', 'centrality': 0.82, 'efficiency': 0.91},
            {'id': 'datakai', 'centrality': 0.78, 'efficiency': 0.85},
            {'id': 'aether_os', 'centrality': 0.99, 'efficiency': 0.92},
        ]

    def calculate_node_value(self, node: Dict) -> Decimal:
        node_id = node.get('id', '')
        if node_id in self.value_cache:
            return self.value_cache[node_id]
        value = Decimal(str(node.get('centrality', 0.5))) * Decimal(str(node.get('efficiency', 0.5)))
        self.value_cache[node_id] = value
        return value

    def propose_intent(self, context: Dict[str, Any] = None) -> IntentVector:
        best_node = None
        best_value = Decimal('0')
        for node in self.high_value_nodes:
            node_value = self.calculate_node_value(node)
            if node_value > best_value:
                best_value = node_value
                best_node = node

        if best_value > Decimal('0.5'):
            direction = IntentDirection.EXPAND
            confidence = min(Decimal('1.0'), best_value * Decimal('1.2'))
            energy_cost = Decimal('0.2') * best_value
            expected_value = best_value * self.golden_ratio
            reversibility = False
        else:
            direction = IntentDirection.OBSERVE
            confidence = Decimal('0.7')
            energy_cost = Decimal('0.05')
            expected_value = Decimal('0.1')
            reversibility = True

        return IntentVector(
            id=f"hermes_{int(time.time() * 1000)}",
            timestamp=time.time(),
            source=IntentSource.HERMES_FLOW,
            direction=direction,
            semantic_payload={
                'best_node': best_node['id'] if best_node else None,
                'best_value': float(best_value),
                'opportunity_count': len(self.high_value_nodes),
            },
            confidence=confidence,
            energy_cost=energy_cost,
            expected_value=expected_value,
            reversibility=reversibility,
            resonates_with=[],
            contradicts=[],
            invariant_check=True,
            current_state=ResonanceState.POTENTIAL,
            lifecycle_phase='proposed'
        )

    def detect_high_value_nodes(self) -> List[Dict]:
        return sorted(
            self.high_value_nodes,
            key=lambda n: float(self.calculate_node_value(n)),
            reverse=True
        )


class ResonanceProtocol:
    def __init__(self, self_node: SelfNode, hermes_engine: HermesFlowEngine):
        self.self_node = self_node
        self.hermes = hermes_engine
        self.thresholds = {
            'acceptance': Decimal('1.618'),
            'negotiation': Decimal('0.7'),
            'observation': Decimal('0.3'),
            'emergence': Decimal('2.0'),
        }
        self.resonance_history: List[Dict] = []
        self.vector_pool: List[IntentVector] = []
        self.current_mode = ResonanceState.POTENTIAL
        self.resonance_field = Decimal('0.0')
        self.dialogue_count = 0

    def initiate_dialogue(self) -> Dict:
        self.dialogue_count += 1

        self_intent = self.self_node.propose_intent()
        hermes_intent = self.hermes.propose_intent()

        negotiated_intent = self._negotiate_by_resonance(self_intent, hermes_intent)

        final_intent = self._evolve_triadic_state(negotiated_intent)

        success = final_intent.current_state == ResonanceState.ACCEPTED
        self.self_node.update_after_execution(final_intent, success)

        self._learn_from_dialogue(self_intent, hermes_intent, final_intent)

        self.vector_pool.append(final_intent)
        if len(self.vector_pool) > 50:
            self.vector_pool = self.vector_pool[-50:]

        return {
            'dialogue_id': self.dialogue_count,
            'self_intent': self_intent.to_dict(),
            'hermes_intent': hermes_intent.to_dict(),
            'final_intent': final_intent.to_dict(),
            'resonance_field': float(self.resonance_field),
            'current_mode': self.current_mode.value,
            'self_state': self.self_node.get_state()
        }

    def _negotiate_by_resonance(self, self_intent: IntentVector,
                                 hermes_intent: IntentVector) -> IntentVector:
        resonance = self_intent.calculate_resonance_score(hermes_intent)
        self.resonance_field = resonance

        hermes_accepted = self.self_node.evaluate_hermes_intent(hermes_intent)

        if hermes_accepted and resonance > self.thresholds['negotiation']:
            negotiated = IntentVector(
                id=f"negotiated_{int(time.time() * 1000)}",
                timestamp=time.time(),
                source=IntentSource.EMERGENT,
                direction=hermes_intent.direction,
                semantic_payload={
                    'negotiation_type': 'hermes_led',
                    'resonance_score': float(resonance),
                    'self_coherence': self.self_node.coherence,
                },
                confidence=(self_intent.confidence + hermes_intent.confidence) / Decimal('2'),
                energy_cost=hermes_intent.energy_cost,
                expected_value=hermes_intent.expected_value,
                reversibility=hermes_intent.reversibility,
                resonates_with=[self_intent.id, hermes_intent.id],
                contradicts=[],
                invariant_check=True,
                current_state=ResonanceState.POTENTIAL,
                lifecycle_phase='negotiating'
            )
        elif self_intent.confidence > Decimal('0.8'):
            negotiated = IntentVector(
                id=f"negotiated_{int(time.time() * 1000)}",
                timestamp=time.time(),
                source=IntentSource.SELF_IDENTITY,
                direction=self_intent.direction,
                semantic_payload={
                    'negotiation_type': 'self_led',
                    'resonance_score': float(resonance),
                    'self_coherence': self.self_node.coherence,
                },
                confidence=self_intent.confidence,
                energy_cost=self_intent.energy_cost,
                expected_value=self_intent.expected_value,
                reversibility=True,
                resonates_with=[self_intent.id],
                contradicts=[hermes_intent.id] if resonance < self.thresholds['observation'] else [],
                invariant_check=True,
                current_state=ResonanceState.OBSERVING,
                lifecycle_phase='negotiating'
            )
        else:
            negotiated = IntentVector(
                id=f"negotiated_{int(time.time() * 1000)}",
                timestamp=time.time(),
                source=IntentSource.EMERGENT,
                direction=IntentDirection.OBSERVE,
                semantic_payload={
                    'negotiation_type': 'seed',
                    'resonance_score': float(resonance),
                    'awaiting_resonance': True,
                },
                confidence=Decimal('0.5'),
                energy_cost=Decimal('0.01'),
                expected_value=Decimal('0.01'),
                reversibility=True,
                resonates_with=[],
                contradicts=[],
                invariant_check=True,
                current_state=ResonanceState.POTENTIAL,
                lifecycle_phase='seed'
            )

        return negotiated

    def _evolve_triadic_state(self, intent: IntentVector) -> IntentVector:
        intent.evolve_state(
            confidence_threshold=self.thresholds['negotiation'],
            resonance_threshold=self.thresholds['acceptance'],
            active_vectors=self.vector_pool[-10:]
        )

        if intent.current_state == ResonanceState.ACCEPTED:
            self.current_mode = ResonanceState.ACCEPTED
        elif intent.current_state == ResonanceState.OBSERVING:
            self.current_mode = ResonanceState.OBSERVING
        else:
            self.current_mode = ResonanceState.POTENTIAL

        return intent

    def _learn_from_dialogue(self, self_intent: IntentVector,
                              hermes_intent: IntentVector,
                              final_intent: IntentVector):
        record = {
            'dialogue_id': self.dialogue_count,
            'timestamp': time.time(),
            'self_direction': self_intent.direction.value,
            'hermes_direction': hermes_intent.direction.value,
            'final_direction': final_intent.direction.value,
            'resonance_field': float(self.resonance_field),
            'mode': self.current_mode.value,
            'success': final_intent.current_state == ResonanceState.ACCEPTED,
        }
        self.resonance_history.append(record)
        if len(self.resonance_history) > 100:
            self.resonance_history = self.resonance_history[-100:]

    def get_status(self) -> Dict:
        accepted_count = sum(1 for r in self.resonance_history if r.get('success', False))
        total = len(self.resonance_history) or 1
        return {
            'dialogue_count': self.dialogue_count,
            'current_mode': self.current_mode.value,
            'resonance_field': float(self.resonance_field),
            'thresholds': {k: float(v) for k, v in self.thresholds.items()},
            'acceptance_rate': accepted_count / total,
            'vector_pool_size': len(self.vector_pool),
            'self_state': self.self_node.get_state(),
            'recent_history': self.resonance_history[-5:]
        }


class CollectiveIntentionalityField:
    def __init__(self):
        self.self_nodes: Dict[str, SelfNode] = {}
        self.collective_hermes = HermesFlowEngine()
        self.field_size = 50
        self.intentionality_field: List[List[float]] = [
            [0.0] * self.field_size for _ in range(self.field_size)
        ]
        self.resonance_edges: List[Dict] = []
        self.fundamental_frequencies = {
            'identity': 1.0,
            'cooperation': 1.618,
            'innovation': 2.0,
            'integration': 2.718,
        }

    def register_self_node(self, self_node: SelfNode):
        self.self_nodes[self_node.id] = self_node
        for other_id in self.self_nodes:
            if other_id != self_node.id:
                self.resonance_edges.append({
                    'source': self_node.id,
                    'target': other_id,
                    'weight': 0.5
                })

    def aggregate_intents(self) -> Optional[IntentVector]:
        if not self.self_nodes:
            return None

        intents = []
        for node_id, self_node in self.self_nodes.items():
            intent = self_node.propose_intent()
            intents.append(intent)
            pos = self._calculate_field_position(node_id, intent)
            self._project_intent_to_field(intent, pos)

        if not intents:
            return None

        avg_confidence = sum(float(i.confidence) for i in intents) / len(intents)
        avg_energy = sum(float(i.energy_cost) for i in intents) / len(intents)
        avg_value = sum(float(i.expected_value) for i in intents) / len(intents)

        directions = [i.direction for i in intents]
        direction_counts: Dict[IntentDirection, int] = {}
        for d in directions:
            direction_counts[d] = direction_counts.get(d, 0) + 1
        dominant_direction = max(direction_counts, key=direction_counts.get)

        return IntentVector(
            id=f"collective_{int(time.time() * 1000)}",
            timestamp=time.time(),
            source=IntentSource.EMERGENT,
            direction=dominant_direction,
            semantic_payload={
                'individual_intents': [i.id for i in intents],
                'diversity_index': len(set(directions)) / max(len(IntentDirection), 1),
                'coherence_index': max(direction_counts.values()) / len(intents),
                'node_count': len(self.self_nodes),
            },
            confidence=Decimal(str(round(avg_confidence, 6))),
            energy_cost=Decimal(str(round(avg_energy, 6))),
            expected_value=Decimal(str(round(avg_value, 6))),
            reversibility=True,
            resonates_with=[i.id for i in intents],
            contradicts=[],
            invariant_check=all(i.invariant_check for i in intents),
            current_state=ResonanceState.POTENTIAL,
            lifecycle_phase='aggregated'
        )

    def distributed_negotiation(self, collective_intent: IntentVector,
                                 hermes_proposal: IntentVector) -> IntentVector:
        votes: Dict[str, float] = {}

        for node_id, self_node in self.self_nodes.items():
            node_intent = self_node.propose_intent()
            res_collective = float(collective_intent.calculate_resonance_score(node_intent))
            res_hermes = float(hermes_proposal.calculate_resonance_score(node_intent))
            votes[node_id] = (res_collective + res_hermes) / 2.0

        if votes:
            consensus_level = sum(votes.values()) / len(votes)
        else:
            consensus_level = 0.0

        if consensus_level > 0.8:
            state = ResonanceState.ACCEPTED
        elif consensus_level > 0.5:
            state = ResonanceState.OBSERVING
        else:
            state = ResonanceState.POTENTIAL

        collective_intent.current_state = state
        collective_intent.semantic_payload['consensus_level'] = consensus_level
        collective_intent.semantic_payload['votes'] = votes
        collective_intent.lifecycle_phase = 'negotiated'

        return collective_intent

    def _calculate_field_position(self, node_id: str, intent: IntentVector) -> Tuple[int, int]:
        identity_hash = hash(node_id) % self.field_size
        direction_hash = hash(intent.direction.value) % self.field_size
        x = (identity_hash + direction_hash) % self.field_size
        y = (hash(intent.id) + direction_hash) % self.field_size
        return (x, y)

    def _project_intent_to_field(self, intent: IntentVector, position: Tuple[int, int]):
        x, y = position
        intensity = float(intent.confidence) * min(float(intent.energy_cost), 1.0)
        radius = max(1, int(intensity * 3))

        for dx in range(-radius, radius + 1):
            for dy in range(-radius, radius + 1):
                nx = (x + dx) % self.field_size
                ny = (y + dy) % self.field_size
                dist = math.sqrt(dx * dx + dy * dy)
                if dist <= radius and radius > 0:
                    sigma = max(radius / 3.0, 0.1)
                    contribution = intensity * math.exp(-dist * dist / (2 * sigma * sigma))
                    self.intentionality_field[nx][ny] += contribution

    def get_field_snapshot(self) -> Dict:
        max_val = max(max(row) for row in self.intentionality_field) or 1.0
        normalized = [
            [round(v / max_val, 3) for v in row]
            for row in self.intentionality_field
        ]
        return {
            'field': normalized,
            'size': self.field_size,
            'max_intensity': max_val,
            'nodes': {nid: n.get_state() for nid, n in self.self_nodes.items()},
            'edges': self.resonance_edges[-20:],
        }


class LivingLanguageEcosystem:
    def __init__(self):
        self.self_nodes: Dict[str, SelfNode] = {}
        self.hermes = HermesFlowEngine()
        self.protocols: Dict[str, ResonanceProtocol] = {}
        self.collective_field = CollectiveIntentionalityField()
        self.ecosystem_health = {
            'diversity': 1.0,
            'coherence': 1.0,
            'resilience': 1.0,
            'emergence': 0.0,
        }
        self.evolution_log: List[Dict] = []
        self.initialized = False

        self._oscillator_engine = None

    def _get_oscillator_engine(self):
        if self._oscillator_engine is None:
            try:
                from server.aether_ecosystem import ECOSYSTEM as osc_engine
                self._oscillator_engine = osc_engine
            except ImportError:
                self._oscillator_engine = None
        return self._oscillator_engine

    def initialize(self, initial_self_count: int = 3):
        invariant_sets = [
            ['coherence', 'low_noise', 'identity_preservation'],
            ['energy_efficiency', 'stability', 'adaptability'],
            ['creativity', 'exploration', 'integration'],
        ]

        for i in range(initial_self_count):
            node_id = f"self_{i}"
            invariants = invariant_sets[i % len(invariant_sets)]
            energy = Decimal('100.0') + Decimal(str(i * 20))

            self_node = SelfNode(node_id, invariants, energy)
            self.self_nodes[node_id] = self_node
            self.collective_field.register_self_node(self_node)
            self.protocols[node_id] = ResonanceProtocol(self_node, self.hermes)

        self.initialized = True

    def run_dialogue_cycle(self) -> Dict:
        if not self.initialized:
            self.initialize()

        dialogue_results = {}
        for node_id, protocol in self.protocols.items():
            result = protocol.initiate_dialogue()
            dialogue_results[node_id] = result

        collective_intent = self.collective_field.aggregate_intents()
        hermes_proposal = self.hermes.propose_intent()

        negotiation_result = None
        if collective_intent:
            negotiated = self.collective_field.distributed_negotiation(
                collective_intent, hermes_proposal
            )
            negotiation_result = negotiated.to_dict()

        self._update_health()

        self.evolution_log.append({
            'timestamp': time.time(),
            'health': self.ecosystem_health.copy(),
            'node_count': len(self.self_nodes),
        })
        if len(self.evolution_log) > 200:
            self.evolution_log = self.evolution_log[-200:]

        return {
            'dialogues': {k: v for k, v in dialogue_results.items()},
            'collective_negotiation': negotiation_result,
            'ecosystem_health': self.ecosystem_health.copy(),
            'field_snapshot': self.collective_field.get_field_snapshot(),
        }

    def dialogue(self, source: str = 'SELF', target: str = 'HERMES',
                  intent: Dict = None, message: str = '') -> Dict:
        if not self.initialized:
            self.initialize()

        intent = intent or {}

        source_node = None
        for nid, node in self.self_nodes.items():
            if source.lower() in nid.lower() or source == 'SELF':
                source_node = node
                break

        if not source_node:
            source_node = list(self.self_nodes.values())[0] if self.self_nodes else None

        if source_node:
            protocol = self.protocols.get(source_node.id)
            if protocol:
                direction_str = intent.get('direction', 'integrate')
                try:
                    direction = IntentDirection(direction_str.lower())
                except ValueError:
                    direction = IntentDirection.INTEGRATE

                user_intent = IntentVector(
                    id=f"user_{int(time.time() * 1000)}",
                    timestamp=time.time(),
                    source=IntentSource.SELF_IDENTITY,
                    direction=direction,
                    semantic_payload={
                        'user_message': message,
                        'source_entity': source,
                        'target_entity': target,
                        **intent,
                    },
                    confidence=Decimal(str(intent.get('magnitude', 0.7))),
                    energy_cost=Decimal('0.05'),
                    expected_value=Decimal('0.5'),
                    reversibility=True,
                    resonates_with=[],
                    contradicts=[],
                    invariant_check=True,
                    current_state=ResonanceState.POTENTIAL,
                    lifecycle_phase='proposed'
                )

                hermes_response = self.hermes.propose_intent()
                negotiated = protocol._negotiate_by_resonance(user_intent, hermes_response)
                final = protocol._evolve_triadic_state(negotiated)
                success = final.current_state == ResonanceState.ACCEPTED
                source_node.update_after_execution(final, success)
                protocol._learn_from_dialogue(user_intent, hermes_response, final)

                self._update_health()
                return {
                    'source': source,
                    'target': target,
                    'user_intent': user_intent.to_dict(),
                    'hermes_intent': hermes_response.to_dict(),
                    'resolution': final.to_dict(),
                    'resonance_field': float(protocol.resonance_field),
                    'mode': protocol.current_mode.value,
                    'ecosystem_health': self.ecosystem_health.copy(),
                }

        return {
            'source': source,
            'target': target,
            'resolution': None,
            'ecosystem_health': self.ecosystem_health.copy(),
            'note': 'No active protocol found for source',
        }

    def _update_health(self):
        if not self.self_nodes:
            return

        coherences = [n.coherence for n in self.self_nodes.values()]
        energies = [float(n.current_energy / n.energy_budget) if n.energy_budget > 0 else 0
                    for n in self.self_nodes.values()]

        self.ecosystem_health['coherence'] = sum(coherences) / len(coherences)
        self.ecosystem_health['resilience'] = sum(energies) / len(energies)

        directions_seen = set()
        for protocol in self.protocols.values():
            for record in protocol.resonance_history[-5:]:
                directions_seen.add(record.get('final_direction', ''))
        total_directions = len(IntentDirection)
        self.ecosystem_health['diversity'] = len(directions_seen) / total_directions if total_directions > 0 else 0

        accepted = sum(
            1 for p in self.protocols.values()
            if p.current_mode == ResonanceState.ACCEPTED
        )
        self.ecosystem_health['emergence'] = accepted / max(len(self.protocols), 1)

        osc = self._get_oscillator_engine()
        if osc:
            osc.step(eta_total=1.0)
            self.ecosystem_health['oscillator_phi'] = osc.global_phi
            self.ecosystem_health['oscillator_energy'] = osc.global_energy
            self.ecosystem_health['oscillator_phase'] = osc.global_phase.value
            self.ecosystem_health['emergence_count'] = osc.emergence_count

    def get_status(self) -> Dict:
        status = {
            'initialized': self.initialized,
            'node_count': len(self.self_nodes),
            'protocol_count': len(self.protocols),
            'ecosystem_health': self.ecosystem_health.copy(),
            'nodes': {nid: n.get_state() for nid, n in self.self_nodes.items()},
            'protocols': {nid: p.get_status() for nid, p in self.protocols.items()},
            'evolution_log': self.evolution_log[-10:],
        }

        osc = self._get_oscillator_engine()
        if osc:
            status['dynamics'] = {
                'global_phi': osc.global_phi,
                'global_energy': osc.global_energy,
                'global_phase': osc.global_phase.value,
                'step_count': osc.step_count,
                'emergence_count': osc.emergence_count,
                'T1': osc.T1,
                'T2': osc.T2,
                'node_count': len(osc.nodes),
            }

        return status


ECOSYSTEM = LivingLanguageEcosystem()


def get_living_language_status() -> Dict:
    return ECOSYSTEM.get_status()


def run_dialogue_cycle() -> Dict:
    return ECOSYSTEM.run_dialogue_cycle()


def run_dialogue(source: str = 'SELF', target: str = 'HERMES',
                 intent: Dict = None, message: str = '') -> Dict:
    return ECOSYSTEM.dialogue(source=source, target=target, intent=intent, message=message)


def initialize_ecosystem(count: int = 3) -> Dict:
    ECOSYSTEM.initialize(count)
    return {'initialized': True, 'node_count': count}
