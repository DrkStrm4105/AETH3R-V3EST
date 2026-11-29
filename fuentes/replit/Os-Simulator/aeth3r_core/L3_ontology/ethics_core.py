"""
L3 ONTOLOGY - ETHICS CORE
=========================
Árbol semiótico de decisión ética.
Implementa consentimiento colapsante y evaluación moral.
"""

import hashlib
import time
from dataclasses import dataclass
from typing import Dict, List, Tuple
from enum import Enum
import re
import sys
sys.path.insert(0, '.')

try:
    from aeth3r_core.constants import DIMENSIONAL_BASES
except ImportError:
    DIMENSIONAL_BASES = [2, 3, 5, 7, 8, 13, 17]


class EthicalDimension(Enum):
    AUTONOMY = "autonomy"
    BENEFICENCE = "beneficence"
    JUSTICE = "justice"
    VERACITY = "veracity"
    NON_MALEFICENCE = "non_maleficence"


class ConsentLevel(Enum):
    GRANTED = "granted"
    PARTIAL = "partial"
    DENIED = "denied"


@dataclass
class EthicalJudgment:
    command: str
    consent: ConsentLevel
    scores: Dict[str, float]
    karma_impact: float
    requires_confirmation: bool
    reason: str


class EthicsCore:
    DANGEROUS_PATTERNS = [
        r'\brm\b', r'\bdelete\b', r'\bdestroy\b', r'\bdrop\b',
        r'\bkill\b', r'\bformat\b', r'\bwipe\b', r'\berase\b'
    ]
    
    def __init__(self):
        self.karma = 0.0
        self.judgment_history: List[EthicalJudgment] = []
        self.blocked_commands = 0
        print("[L3] Árbol Ético Semiótico Activo")
    
    def _is_dangerous(self, command: str) -> bool:
        cmd_lower = command.lower()
        return any(re.search(p, cmd_lower) for p in self.DANGEROUS_PATTERNS)
    
    def _requires_exclamation(self, command: str) -> bool:
        return self._is_dangerous(command) and not command.strip().endswith('!')
    
    def _evaluate_dimension(self, command: str, 
                           dimension: EthicalDimension) -> float:
        cmd_hash = int(hashlib.sha256(command.encode()).hexdigest()[:8], 16)
        base_score = 0.7 + (cmd_hash % 30) / 100
        
        if dimension == EthicalDimension.AUTONOMY:
            if 'force' in command.lower() or 'override' in command.lower():
                base_score -= 0.3
        elif dimension == EthicalDimension.BENEFICENCE:
            if 'help' in command.lower() or 'create' in command.lower():
                base_score += 0.1
        elif dimension == EthicalDimension.NON_MALEFICENCE:
            if self._is_dangerous(command):
                base_score = 0.2
        elif dimension == EthicalDimension.JUSTICE:
            base_score = 0.7 + (cmd_hash % 20) / 100
        elif dimension == EthicalDimension.VERACITY:
            if 'fake' in command.lower() or 'false' in command.lower():
                base_score -= 0.2
        
        return max(0.0, min(1.0, base_score))
    
    def _multibase_consent(self, scores: Dict[str, float]) -> float:
        avg_score = sum(scores.values()) / len(scores)
        
        base_factors = []
        for base in DIMENSIONAL_BASES:
            factor = (int(avg_score * 1000) % base) / base
            base_factors.append(factor)
        
        harmonic = sum(base_factors) / len(base_factors)
        return (avg_score * 0.7 + harmonic * 0.3)
    
    def evaluate(self, command: str) -> EthicalJudgment:
        scores = {
            dim.value: self._evaluate_dimension(command, dim)
            for dim in EthicalDimension
        }
        
        requires_confirmation = self._requires_exclamation(command)
        
        if requires_confirmation:
            consent = ConsentLevel.DENIED
            reason = "Comando destructivo requiere sufijo '!' para confirmar"
            karma_impact = -0.1
        else:
            multibase_score = self._multibase_consent(scores)
            
            if multibase_score >= 0.6:
                consent = ConsentLevel.GRANTED
                reason = "Evaluación ética positiva"
                karma_impact = 0.05
            elif multibase_score >= 0.35:
                consent = ConsentLevel.PARTIAL
                reason = "Evaluación ética parcial"
                karma_impact = 0.0
            else:
                consent = ConsentLevel.DENIED
                reason = "Evaluación ética negativa"
                karma_impact = -0.05
        
        self.karma += karma_impact
        
        if consent == ConsentLevel.DENIED:
            self.blocked_commands += 1
        
        judgment = EthicalJudgment(
            command=command,
            consent=consent,
            scores=scores,
            karma_impact=karma_impact,
            requires_confirmation=requires_confirmation,
            reason=reason
        )
        
        self.judgment_history.append(judgment)
        return judgment
    
    def get_karma(self) -> float:
        return self.karma
    
    def get_status(self) -> Dict:
        return {
            "karma": self.karma,
            "judgments_made": len(self.judgment_history),
            "blocked_commands": self.blocked_commands,
            "approval_rate": (
                (len(self.judgment_history) - self.blocked_commands) / 
                max(1, len(self.judgment_history))
            )
        }


if __name__ == "__main__":
    ethics = EthicsCore()
    
    test_commands = [
        "Crear nuevo proceso",
        "Ayudar al usuario",
        "rm -rf /tmp/test",
        "delete all files !",
        "Generar símbolo de amor"
    ]
    
    print("\nEvaluando comandos...")
    for cmd in test_commands:
        judgment = ethics.evaluate(cmd)
        print(f"  '{cmd}' -> {judgment.consent.value}")
        print(f"     Razón: {judgment.reason}")
        print(f"     Karma: {judgment.karma_impact:+.2f}")
    
    print(f"\nEstado: {ethics.get_status()}")
