"""
SistemaGPT - KernelAgent Abstract Interface
Colaboración simbiótica entre IA, CA (Computación Afectiva) y HOUMAMUOH
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List

class KernelAgent(ABC):
    """
    Abstract base class for kernel intelligence agents.
    Agents process commands and update system state.
    """
    
    @abstractmethod
    def handle_cmd(self, text: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a terminal command and update kernel state.
        
        Args:
            text: Raw command string from terminal
            state: Current kernel state (architecture, processes, memory, etc.)
            
        Returns:
            {
                'reply': str,           # Response message
                'next_state': dict,     # Updated kernel state
                'glitch': bool,         # Whether to trigger visual glitch
                'quantum': dict         # Quantum state (bus, entropy, particles)
            }
        """
        pass
    
    @abstractmethod
    def get_name(self) -> str:
        """Return agent identifier"""
        pass
