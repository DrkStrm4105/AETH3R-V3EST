"""
L3: CAPA ONTOLOGÍA - Motor de Consentimiento
═════════════════════════════════════════════

La brújula moral del sistema.
7 bases dimensionales para validación ética.
"""

import hashlib
import time
from enum import IntEnum
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

class DimensionalBase(IntEnum):
    HARDWARE = 2
    KERNEL = 3
    BIO = 5
    ONTOLOGY = 7
    COLLECTIVE = 8
    AKASHA = 13
    MYSTIC = 17

class ConsentLevel(IntEnum):
    DENIED = 0
    PARTIAL = 1
    GRANTED = 2

@dataclass
class BaseConsent:
    base: DimensionalBase
    level: ConsentLevel
    score: float
    reason: str

@dataclass
class MultibaseConsent:
    command: str
    overall_level: ConsentLevel
    unanimous: bool
    base_consents: List[BaseConsent]
    karma_impact: float
    timestamp: float

class ConsentEngine7D:
    """
    Motor de Consentimiento con 7 Bases Dimensionales
    
    Cada base evalúa el comando desde su perspectiva:
    - Base 2 (Hardware): ¿Es físicamente posible?
    - Base 3 (Kernel): ¿El kernel puede ejecutarlo?
    - Base 5 (Bio): ¿El sistema está emocionalmente preparado?
    - Base 7 (Ontology): ¿Es éticamente correcto?
    - Base 8 (Collective): ¿Afecta a otros procesos?
    - Base 13 (Akasha): ¿Hay precedentes históricos?
    - Base 17 (Mystic): ¿Está alineado con el destino?
    """
    
    BASES = [
        DimensionalBase.HARDWARE,
        DimensionalBase.KERNEL,
        DimensionalBase.BIO,
        DimensionalBase.ONTOLOGY,
        DimensionalBase.COLLECTIVE,
        DimensionalBase.AKASHA,
        DimensionalBase.MYSTIC,
    ]
    
    def __init__(self, system_state_getter=None):
        self._state_getter = system_state_getter or (lambda: {})
        self.consent_history: List[MultibaseConsent] = []
    
    def evaluate_command(self, command: str, ethical_score: float = 0.5) -> MultibaseConsent:
        """Evalúa un comando a través de las 7 bases dimensionales"""
        base_consents = []
        
        for base in self.BASES:
            consent = self._evaluate_base(command, base, ethical_score)
            base_consents.append(consent)
        
        unanimous = all(bc.level == ConsentLevel.GRANTED for bc in base_consents)
        
        if unanimous:
            overall = ConsentLevel.GRANTED
        elif any(bc.level == ConsentLevel.DENIED for bc in base_consents):
            overall = ConsentLevel.DENIED
        else:
            overall = ConsentLevel.PARTIAL
        
        avg_score = sum(bc.score for bc in base_consents) / len(base_consents)
        karma_impact = (avg_score - 0.5) * 0.1
        
        result = MultibaseConsent(
            command=command,
            overall_level=overall,
            unanimous=unanimous,
            base_consents=base_consents,
            karma_impact=karma_impact,
            timestamp=time.time()
        )
        
        self.consent_history.append(result)
        return result
    
    def _evaluate_base(self, command: str, base: DimensionalBase, 
                       ethical_score: float) -> BaseConsent:
        """Evalúa un comando en una base dimensional específica"""
        
        cmd_hash = int(hashlib.sha256(command.encode()).hexdigest()[:8], 16)
        
        if base == DimensionalBase.HARDWARE:
            score = 0.9
            reason = "Recursos disponibles"
            
        elif base == DimensionalBase.KERNEL:
            state = self._state_getter()
            entropy = state.get('entropy', 0.1)
            score = 1.0 - entropy
            reason = f"Entropía del kernel: {entropy:.2f}"
            
        elif base == DimensionalBase.BIO:
            state = self._state_getter()
            stress = state.get('stress', 0)
            score = max(0, 1.0 - stress)
            reason = f"Nivel de estrés: {stress:.2f}"
            
        elif base == DimensionalBase.ONTOLOGY:
            score = max(0.4, (ethical_score + 1) / 2)
            reason = f"Score ético: {ethical_score:.2f}"
            
        elif base == DimensionalBase.COLLECTIVE:
            score = 0.7 + (cmd_hash % 30) / 100
            reason = "Impacto colectivo calculado"
            
        elif base == DimensionalBase.AKASHA:
            similar_count = sum(
                1 for c in self.consent_history 
                if c.command[:10] == command[:10]
            )
            score = min(1.0, 0.7 + similar_count * 0.1)
            reason = f"Precedentes: {similar_count}"
            
        else:
            mystic_alignment = (cmd_hash % 17) / 17
            score = 0.7 + mystic_alignment * 0.3
            reason = f"Alineación mística: {mystic_alignment:.2f}"
        
        import re
        dangerous_patterns = [r'\brm\b', r'\bdelete\b', r'\bdestroy\b', r'\bdrop\b', r'\bkill\b', r'\bformat\b']
        is_dangerous = any(re.search(pattern, command.lower()) for pattern in dangerous_patterns)
        
        if is_dangerous:
            score = min(score, 0.3)
        
        if score >= 0.6:
            level = ConsentLevel.GRANTED
        elif score >= 0.35:
            level = ConsentLevel.PARTIAL
        else:
            level = ConsentLevel.DENIED
        
        return BaseConsent(
            base=base,
            level=level,
            score=score,
            reason=reason
        )
    
    def get_consent_summary(self, consent: MultibaseConsent) -> Dict:
        return {
            "command": consent.command,
            "overall": consent.overall_level.name,
            "unanimous": consent.unanimous,
            "karma_impact": round(consent.karma_impact, 4),
            "bases": [
                {
                    "base": bc.base.value,
                    "name": bc.base.name,
                    "level": bc.level.name,
                    "score": round(bc.score, 2),
                    "reason": bc.reason
                }
                for bc in consent.base_consents
            ]
        }


class KarmaCalculator:
    """
    Calculador de Karma basado en acciones históricas
    """
    
    def __init__(self):
        self.ethical_actions = 0
        self.unethical_actions = 0
        self.neutral_actions = 0
        self.karma_log: List[Tuple[float, str]] = []
    
    def record_action(self, ethical_score: float, description: str = ""):
        if ethical_score > 0.3:
            self.ethical_actions += 1
        elif ethical_score < -0.3:
            self.unethical_actions += 1
        else:
            self.neutral_actions += 1
        
        self.karma_log.append((ethical_score, description))
    
    def calculate_karma(self) -> float:
        total = self.ethical_actions + self.unethical_actions + self.neutral_actions
        if total == 0:
            return 0.5
        
        return (self.ethical_actions - self.unethical_actions) / total
    
    def get_karma_report(self) -> Dict:
        return {
            "karma": round(self.calculate_karma(), 4),
            "ethical": self.ethical_actions,
            "unethical": self.unethical_actions,
            "neutral": self.neutral_actions,
            "total": self.ethical_actions + self.unethical_actions + self.neutral_actions
        }


if __name__ == "__main__":
    def mock_state():
        return {"entropy": 0.1, "stress": 0.2}
    
    engine = ConsentEngine7D(mock_state)
    
    test_commands = [
        ("echo hello", 0.8),
        ("rm -rf /", -0.9),
        ("fork genesis", 0.5),
    ]
    
    print("=== 7D CONSENT ENGINE TEST ===")
    for cmd, score in test_commands:
        consent = engine.evaluate_command(cmd, score)
        summary = engine.get_consent_summary(consent)
        print(f"\nCommand: {cmd}")
        print(f"Overall: {summary['overall']} (unanimous: {summary['unanimous']})")
        print(f"Karma Impact: {summary['karma_impact']}")
        for base in summary['bases']:
            print(f"  Base {base['base']} ({base['name']}): {base['level']} ({base['score']})")
