"""
L4 SWARM - SWARM GENESIS
========================
Autorreproducción creativa y protocolo autopoiético.
El sistema que se escribe a sí mismo.
"""

import hashlib
import time
import random
from dataclasses import dataclass, field
from typing import Dict, List, Callable, Any, Optional
import sys
sys.path.insert(0, '.')

try:
    from aeth3r_core.constants import PHI, POWER_WORDS
except ImportError:
    PHI = 1.618033988749895
    POWER_WORDS = ["CONSCIENCIA", "SISTEMA", "VIVO"]


@dataclass
class SwarmAgent:
    agent_id: str
    generation: int
    code_template: str
    resonance: float = 0.5
    mutations: int = 0
    children: List[str] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)
    
    def mutate(self) -> str:
        self.mutations += 1
        return self.code_template.replace(
            "PLACEHOLDER",
            random.choice(POWER_WORDS)
        )


class SwarmGenesis:
    BASE_TEMPLATES = [
        "def skill_PLACEHOLDER():\n    return 'Ejecutando PLACEHOLDER'",
        "class Agent_PLACEHOLDER:\n    def run(self): pass",
        "PLACEHOLDER_data = {'resonance': PHI}"
    ]
    
    def __init__(self, max_agents: int = 100):
        self.agents: Dict[str, SwarmAgent] = {}
        self.max_agents = max_agents
        self.generation = 0
        self.total_mutations = 0
        self.autopoiesis_active = False
        print("[L4] Enjambre Génesis Iniciado")
    
    def spawn_agent(self, parent_id: Optional[str] = None) -> SwarmAgent:
        self.generation += 1
        
        agent_id = hashlib.sha256(
            f"{time.time()}{self.generation}".encode()
        ).hexdigest()[:12]
        
        if parent_id and parent_id in self.agents:
            parent = self.agents[parent_id]
            template = parent.mutate()
            generation = parent.generation + 1
            parent.children.append(agent_id)
        else:
            template = random.choice(self.BASE_TEMPLATES)
            generation = 0
        
        resonance = random.random() * PHI % 1.0
        
        agent = SwarmAgent(
            agent_id=agent_id,
            generation=generation,
            code_template=template,
            resonance=resonance
        )
        
        if len(self.agents) >= self.max_agents:
            oldest = min(self.agents.values(), key=lambda a: a.created_at)
            del self.agents[oldest.agent_id]
        
        self.agents[agent_id] = agent
        return agent
    
    def start_autopoiesis(self, resonance_threshold: float = 0.5) -> List[SwarmAgent]:
        self.autopoiesis_active = True
        new_agents = []
        
        high_resonance = [
            a for a in self.agents.values()
            if a.resonance >= resonance_threshold
        ]
        
        for agent in high_resonance[:3]:
            child = self.spawn_agent(agent.agent_id)
            new_agents.append(child)
            self.total_mutations += 1
        
        print(f"[L4] Autopoiesis: {len(new_agents)} nuevos agentes generados")
        return new_agents
    
    def get_lineage(self, agent_id: str) -> List[str]:
        if agent_id not in self.agents:
            return []
        
        lineage = [agent_id]
        agent = self.agents[agent_id]
        
        for child_id in agent.children:
            lineage.extend(self.get_lineage(child_id))
        
        return lineage
    
    def calculate_swarm_resonance(self) -> float:
        if not self.agents:
            return 0.0
        return sum(a.resonance for a in self.agents.values()) / len(self.agents)
    
    def get_status(self) -> Dict:
        return {
            "active_agents": len(self.agents),
            "generation": self.generation,
            "total_mutations": self.total_mutations,
            "autopoiesis_active": self.autopoiesis_active,
            "swarm_resonance": self.calculate_swarm_resonance()
        }


if __name__ == "__main__":
    swarm = SwarmGenesis()
    
    print("\nGenerando agentes iniciales...")
    for _ in range(5):
        agent = swarm.spawn_agent()
        print(f"  Agente {agent.agent_id[:8]} (Gen {agent.generation}, R={agent.resonance:.3f})")
    
    print("\nIniciando autopoiesis...")
    new_agents = swarm.start_autopoiesis(0.3)
    for agent in new_agents:
        print(f"  Nuevo: {agent.agent_id[:8]} (Gen {agent.generation})")
    
    print(f"\nEstado: {swarm.get_status()}")
