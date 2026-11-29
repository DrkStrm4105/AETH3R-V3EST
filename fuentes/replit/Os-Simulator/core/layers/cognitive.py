"""
SistemaGPT - Layer 3: Cognitive (Neural/LLM Agent)

La capa cognitiva maneja interpretación semántica, toma de decisiones
complejas y la interface con agentes externos (LLM, etc).

Colaboración: IA ⊕ CA ⊕ HOUMAMUOH
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from core.layers.shadow import TernaryState, KhaozShadowLayer


@dataclass
class SemanticEvent:
    """Evento con significado semántico interpretado"""
    raw_input: str
    interpreted_intent: str
    confidence: float
    ternary_state: TernaryState
    context: Dict[str, Any]


class CognitiveLayer(ABC):
    """
    Clase abstracta para la capa cognitiva del kernel.
    Procesa lenguaje natural y toma decisiones de alto nivel.
    """
    
    @abstractmethod
    def interpret(self, input_text: str) -> SemanticEvent:
        """Interpreta entrada de texto y extrae intención"""
        pass
    
    @abstractmethod
    def decide(self, event: SemanticEvent, system_state: Dict[str, Any]) -> str:
        """Toma decisión basada en evento y estado del sistema"""
        pass
    
    @abstractmethod
    def respond(self, decision: str, context: Dict[str, Any]) -> str:
        """Genera respuesta basada en decisión tomada"""
        pass


class DeterministicCognitiveLayer(CognitiveLayer):
    """
    Implementación determinista de la capa cognitiva.
    No requiere LLM externo - usa reglas predefinidas.
    """
    
    INTENT_PATTERNS = {
        'tick': 'ADVANCE_CLOCK',
        'fork': 'CREATE_PROCESS',
        'kill': 'TERMINATE_PROCESS',
        'alloc': 'ALLOCATE_MEMORY',
        'free': 'FREE_MEMORY',
        'align': 'CHECK_ALIGNMENT',
        'help': 'REQUEST_HELP',
        'reset': 'SYSTEM_RESET',
        'status': 'REQUEST_STATUS',
        'health': 'CHECK_HEALTH',
    }
    
    def __init__(self):
        self.shadow = KhaozShadowLayer()
        self.decision_history: List[str] = []
    
    def interpret(self, input_text: str) -> SemanticEvent:
        """
        Interpreta comando usando patrones predefinidos.
        Asigna estado ternario basado en tipo de operación.
        """
        text = input_text.strip().lower()
        parts = text.split()
        command = parts[0] if parts else ""
        
        intent = self.INTENT_PATTERNS.get(command, 'UNKNOWN_INTENT')
        
        if intent in ['CREATE_PROCESS', 'ALLOCATE_MEMORY']:
            state = TernaryState.ORDEN  # Operaciones +1
        elif intent in ['TERMINATE_PROCESS', 'FREE_MEMORY']:
            state = TernaryState.SOMBRA  # Operaciones -1
        else:
            state = TernaryState.KHAOZ  # Neutral
        
        confidence = 1.0 if intent != 'UNKNOWN_INTENT' else 0.3
        
        return SemanticEvent(
            raw_input=input_text,
            interpreted_intent=intent,
            confidence=confidence,
            ternary_state=state,
            context={'parts': parts}
        )
    
    def decide(self, event: SemanticEvent, system_state: Dict[str, Any]) -> str:
        """
        Decide acción considerando el balance del sistema.
        Prioriza equilibrio sobre rendimiento.
        """
        health = system_state.get('health', 0)
        intent = event.interpreted_intent
        
        if intent == 'CREATE_PROCESS':
            if health > 5:
                return "DENY_SPAWN_OVERLOAD"
            return "ALLOW_SPAWN"
        
        elif intent == 'TERMINATE_PROCESS':
            if health < -5:
                return "DENY_KILL_UNDERLOAD"
            return "ALLOW_KILL"
        
        elif intent == 'CHECK_HEALTH':
            recommendation = self.shadow.recommend_action(health)
            return f"HEALTH_REPORT:{recommendation}"
        
        return f"EXECUTE_{intent}"
    
    def respond(self, decision: str, context: Dict[str, Any]) -> str:
        """Genera respuesta legible para el usuario"""
        self.decision_history.append(decision)
        
        if decision == "DENY_SPAWN_OVERLOAD":
            return "[COGNITIVE] Sistema sobrecargado. Balanceando antes de crear proceso."
        
        if decision == "DENY_KILL_UNDERLOAD":
            return "[COGNITIVE] Sistema inhibido. No se recomienda terminar más procesos."
        
        if decision.startswith("HEALTH_REPORT"):
            status = decision.split(":")[1]
            return f"[COGNITIVE] Estado de salud: {status}"
        
        return f"[COGNITIVE] Ejecutando: {decision}"
    
    def get_system_interpretation(self, system_state: Dict[str, Any]) -> str:
        """
        Genera interpretación semántica del estado del sistema.
        Traduce números a significado humano.
        """
        health = system_state.get('health', 0)
        entropy = system_state.get('entropy', 0)
        
        if abs(health) <= 2:
            health_desc = "en equilibrio Kha0z"
        elif health > 5:
            health_desc = "sobrecargado (exceso de Orden)"
        elif health < -5:
            health_desc = "inhibido (exceso de Sombra)"
        else:
            health_desc = "ligeramente desbalanceado"
        
        if entropy < 30:
            entropy_desc = "flujo estable"
        elif entropy < 70:
            entropy_desc = "actividad moderada"
        else:
            entropy_desc = "alta entropía (caos creativo)"
        
        return f"Sistema {health_desc}, {entropy_desc}."
