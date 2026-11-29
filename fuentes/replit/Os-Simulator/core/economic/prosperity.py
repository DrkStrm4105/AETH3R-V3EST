"""
SistemaGPT - Economic Layer: Prosperity Protocol (Post-0Z)

Abundance-based architecture replacing fear/scarcity:
1. Universal Zero-Sum Law: fork creates automatic return_node for energy balance (Σ=0)
2. Prosperity Engine: When entropy+stress→0, inject creativity/art processes
3. Multivector Resonance: {Bio, Social, Tech, Cosmic} dimensions replace health_counter
4. Stress replaces Debt: Thermal resistance instead of financial debt model
5. Kill as Release: Processes liberated, circuits closed, energy returned to Dirac pool
"""
import random
from typing import Dict, Any, List, Optional


class MultivectorResonance:
    """
    4-dimensional resonance system replacing single health_counter.
    """
    
    def __init__(self):
        self.resonance = {
            'Bio': 50.0,
            'Social': 50.0,
            'Tech': 50.0,
            'Cosmic': 50.0
        }
        self.stress = 0.0
        self.return_nodes: List[Dict] = []
        self.creativity_processes: List[Dict] = []
    
    @property
    def health_counter(self) -> int:
        """Compatibility layer: health derived from resonance equilibrium"""
        avg = sum(self.resonance.values()) / 4.0
        return int(avg - 50)
    
    @health_counter.setter
    def health_counter(self, value: int):
        """Compatibility: adjust resonance based on health delta"""
        delta = value / 4.0
        for key in self.resonance:
            self.resonance[key] = max(0, min(100, 50 + delta))
    
    def apply_fork(self, pid: int, tick: int) -> Dict:
        """
        POST-0Z: UNIVERSAL ZERO-SUM LAW
        Create automatic return node for energy balance.
        Returns the created return node.
        """
        return_node_id = pid + 1
        node = {
            'process_id': pid,
            'return_id': return_node_id,
            'energy': 1.0,
            'tick': tick
        }
        self.return_nodes.append(node)
        
        self.resonance['Bio'] = min(100, self.resonance['Bio'] + 2)
        self.resonance['Social'] = min(100, self.resonance['Social'] + 1)
        
        total_resonance = sum(self.resonance.values()) / 4.0
        if total_resonance != 50.0:
            imbalance = abs(total_resonance - 50.0)
            self.stress = min(100, self.stress + imbalance * 0.05)
        
        return node
    
    def apply_release(self, pid: str) -> Optional[Dict]:
        """
        POST-0Z: KILL como Liberación
        Returns the freed node if found, None otherwise.
        """
        freed_node = None
        for node in self.return_nodes:
            if str(node['process_id']) == str(pid):
                freed_node = node
                break
        
        if freed_node:
            self.return_nodes.remove(freed_node)
            self.resonance['Bio'] = max(0, self.resonance['Bio'] - 1)
            self.resonance['Cosmic'] = min(100, self.resonance['Cosmic'] + 1)
            self.stress = max(0, self.stress - 2)
        
        return freed_node
    
    def heal_overconsumers(self, particles: List[Dict]) -> bool:
        """
        Prosperity Engine: Heal over-consuming processes
        Returns True if healing occurred
        """
        healing_occurred = False
        
        for particle in particles:
            if particle.get('type') == 'process':
                if abs(particle.get('spin', 0)) == 1:
                    if random.random() < 0.3:
                        particle['spin'] = 0
                        healing_occurred = True
                        self.resonance['Social'] = min(100, self.resonance['Social'] + 0.5)
        
        if healing_occurred and self.stress > 0:
            self.stress = max(0, self.stress - 1)
        
        return healing_occurred
    
    def reset(self):
        """Reset to equilibrium state."""
        self.resonance = {'Bio': 50.0, 'Social': 50.0, 'Tech': 50.0, 'Cosmic': 50.0}
        self.stress = 0.0
        self.return_nodes = []
        self.creativity_processes = []
    
    def get_state(self) -> Dict[str, Any]:
        """Return current state for API response."""
        return {
            'resonance': self.resonance.copy(),
            'stress': self.stress,
            'return_nodes': len(self.return_nodes)
        }


def generate_particles_from_nodes(return_nodes: List[Dict]) -> List[Dict]:
    """
    Generate particles list for visualization of Return Nodes.
    """
    particles = []
    for node in return_nodes:
        particles.append({
            'id': node['process_id'],
            'spin': 1,
            'entangledWithId': node['return_id'],
            'type': 'process'
        })
        particles.append({
            'id': node['return_id'],
            'spin': -1,
            'entangledWithId': node['process_id'],
            'type': 'return_node'
        })
    return particles
