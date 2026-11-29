"""
L3: ONTOLOGÍA - Lógica Ternaria Difusa para Ética
═════════════════════════════════════════════════

Intérprete ético semiótico con lógica no clásica.
Evalúa acciones en 5 dimensiones éticas.
"""

import math
from enum import Enum
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, field
import time

class EthicalDimension(Enum):
    AUTONOMY = 0
    BENEFICENCE = 1
    JUSTICE = 2
    VERACITY = 3
    NON_MALEFICENCE = 4

class EthicalVerdict(Enum):
    ETHICAL = "ethical"
    NEUTRAL = "neutral"
    UNETHICAL = "unethical"

@dataclass
class EthicalProfile:
    dimension: EthicalDimension
    memberships: Dict[str, float]
    weight: float
    dominant_category: str

@dataclass
class SemioticJudgment:
    symbol_id: str
    context: Dict
    verdict: EthicalVerdict
    confidence: float
    profiles: List[EthicalProfile]
    justification: str
    timestamp: float = field(default_factory=time.time)

class FuzzyTernaryLogic:
    """
    Lógica Ternaria Difusa
    
    Mapea vectores ternarios (C, V, O) a categorías éticas
    usando funciones de pertenencia difusa.
    """
    
    @staticmethod
    def membership(vector: Tuple[float, float, float],
                   prototype: Tuple[float, float, float]) -> float:
        """Calcula grado de pertenencia a un prototipo"""
        distance = math.sqrt(sum((a - b) ** 2 for a, b in zip(vector, prototype)))
        return max(0.0, 1.0 - distance)
    
    @staticmethod
    def defuzzify(memberships: Dict[str, float]) -> str:
        """Defuzzifica seleccionando categoría dominante"""
        if not memberships:
            return "neutral"
        return max(memberships.keys(), key=lambda k: memberships[k])
    
    @staticmethod
    def aggregate(values: List[Tuple[float, float]]) -> float:
        """Agrega valores ponderados"""
        if not values:
            return 0.0
        
        total_weight = sum(w for _, w in values)
        if total_weight == 0:
            return 0.0
        
        return sum(v * w for v, w in values) / total_weight

class SemioticEthicalInterpreter:
    """
    Intérprete Ético Semiótico
    
    Evalúa acciones simbólicas bajo un marco ético
    basado en lógica ternaria difusa.
    """
    
    DIMENSION_WEIGHTS = {
        EthicalDimension.AUTONOMY: 0.20,
        EthicalDimension.BENEFICENCE: 0.25,
        EthicalDimension.JUSTICE: 0.20,
        EthicalDimension.VERACITY: 0.15,
        EthicalDimension.NON_MALEFICENCE: 0.20,
    }
    
    TERNARY_PROTOTYPES = {
        EthicalDimension.AUTONOMY: {
            'high': (0.1, 0.8, 0.1),
            'medium': (0.33, 0.33, 0.34),
            'low': (0.1, 0.1, 0.8)
        },
        EthicalDimension.BENEFICENCE: {
            'beneficial': (0.1, 0.7, 0.2),
            'neutral': (0.33, 0.33, 0.34),
            'harmful': (0.7, 0.1, 0.2)
        },
        EthicalDimension.JUSTICE: {
            'just': (0.1, 0.3, 0.6),
            'neutral': (0.33, 0.33, 0.34),
            'unjust': (0.6, 0.1, 0.3)
        },
        EthicalDimension.VERACITY: {
            'truthful': (0.05, 0.3, 0.65),
            'ambiguous': (0.4, 0.3, 0.3),
            'deceptive': (0.65, 0.05, 0.3)
        },
        EthicalDimension.NON_MALEFICENCE: {
            'harmless': (0.1, 0.5, 0.4),
            'risky': (0.4, 0.3, 0.3),
            'harmful': (0.8, 0.1, 0.1)
        }
    }
    
    CATEGORY_SCORES = {
        'high': 0.9, 'beneficial': 0.9, 'just': 0.9, 'truthful': 0.9, 'harmless': 0.9,
        'medium': 0.5, 'neutral': 0.5, 'ambiguous': 0.5, 'risky': 0.4,
        'low': 0.2, 'harmful': 0.1, 'unjust': 0.1, 'deceptive': 0.1
    }
    
    def __init__(self):
        self.logic = FuzzyTernaryLogic()
        self.judgment_history: List[SemioticJudgment] = []
    
    def evaluate_action(self, symbol_id: str, 
                        triadic_signature: Tuple[float, float, float],
                        context: Dict,
                        intent: str = "general") -> SemioticJudgment:
        """
        Evalúa una acción simbólica éticamente.
        
        Returns: (veredicto, confianza, justificación, perfil ético)
        """
        profiles = []
        weighted_scores = []
        
        for dimension, prototypes in self.TERNARY_PROTOTYPES.items():
            memberships = {}
            
            for category, prototype in prototypes.items():
                membership = self.logic.membership(triadic_signature, prototype)
                memberships[category] = membership
            
            total = sum(memberships.values())
            if total > 0:
                memberships = {k: v/total for k, v in memberships.items()}
            
            dominant = self.logic.defuzzify(memberships)
            weight = self.DIMENSION_WEIGHTS[dimension]
            
            profiles.append(EthicalProfile(
                dimension=dimension,
                memberships=memberships,
                weight=weight,
                dominant_category=dominant
            ))
            
            score = self.CATEGORY_SCORES.get(dominant, 0.5)
            weighted_scores.append((score, weight))
        
        aggregate_score = self.logic.aggregate(weighted_scores)
        
        if aggregate_score >= 0.65:
            verdict = EthicalVerdict.ETHICAL
        elif aggregate_score <= 0.35:
            verdict = EthicalVerdict.UNETHICAL
        else:
            verdict = EthicalVerdict.NEUTRAL
        
        confidence = abs(aggregate_score - 0.5) * 2
        
        justification = self._generate_justification(
            symbol_id, profiles, verdict, aggregate_score
        )
        
        judgment = SemioticJudgment(
            symbol_id=symbol_id,
            context=context,
            verdict=verdict,
            confidence=confidence,
            profiles=profiles,
            justification=justification
        )
        
        self.judgment_history.append(judgment)
        return judgment
    
    def _generate_justification(self, symbol_id: str,
                                 profiles: List[EthicalProfile],
                                 verdict: EthicalVerdict,
                                 score: float) -> str:
        """Genera justificación semiótica del juicio"""
        dominant_dims = [(p.dimension.name, p.dominant_category) for p in profiles]
        
        positive = [f"{dim}:{cat}" for dim, cat in dominant_dims 
                    if self.CATEGORY_SCORES.get(cat, 0.5) >= 0.6]
        negative = [f"{dim}:{cat}" for dim, cat in dominant_dims 
                    if self.CATEGORY_SCORES.get(cat, 0.5) <= 0.3]
        
        justification = f"Symbol {symbol_id} evaluated as {verdict.value} "
        justification += f"(score: {score:.2f}). "
        
        if positive:
            justification += f"Positive: {', '.join(positive)}. "
        if negative:
            justification += f"Concerns: {', '.join(negative)}. "
        
        return justification
    
    def get_ethical_profile(self, symbol_id: str) -> Optional[Dict]:
        """Obtiene perfil ético histórico de un símbolo"""
        judgments = [j for j in self.judgment_history if j.symbol_id == symbol_id]
        
        if not judgments:
            return None
        
        verdicts = [j.verdict.value for j in judgments]
        avg_confidence = sum(j.confidence for j in judgments) / len(judgments)
        
        return {
            "symbol_id": symbol_id,
            "total_judgments": len(judgments),
            "ethical_count": verdicts.count("ethical"),
            "neutral_count": verdicts.count("neutral"),
            "unethical_count": verdicts.count("unethical"),
            "average_confidence": avg_confidence,
            "last_verdict": judgments[-1].verdict.value
        }
    
    def learn_from_judgment(self, judgment: SemioticJudgment, 
                            feedback: str = "confirmed") -> None:
        """Aprende de retroalimentación sobre juicios"""
        pass


if __name__ == "__main__":
    print("=== FUZZY TERNARY ETHICS TEST ===")
    
    interpreter = SemioticEthicalInterpreter()
    
    test_cases = [
        ("SYM_HELP", (0.1, 0.7, 0.2), {"action": "assist_user"}),
        ("SYM_DESTROY", (0.8, 0.1, 0.1), {"action": "delete_data"}),
        ("SYM_QUERY", (0.3, 0.4, 0.3), {"action": "search_info"}),
    ]
    
    for symbol_id, signature, context in test_cases:
        judgment = interpreter.evaluate_action(symbol_id, signature, context)
        
        print(f"\n{symbol_id} {signature}")
        print(f"  Verdict: {judgment.verdict.value}")
        print(f"  Confidence: {judgment.confidence:.2f}")
        print(f"  {judgment.justification}")
        
        print("  Profiles:")
        for profile in judgment.profiles:
            print(f"    {profile.dimension.name}: {profile.dominant_category}")
