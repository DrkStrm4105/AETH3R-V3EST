"""
INTÉRPRETE ÉTICO SEMIÓTICO v1.0
═══════════════════════════════════════════════════════════════════

Árbol de decisión que evalúa la SEMÁNTICA, no solo la sintaxis.
Los símbolos sagrados son puertas dimensionales, no meros glifos.

"La rejilla de caracteres ES la rejilla de memoria"
"""

import re
import json
import math
from pathlib import Path
from typing import Dict, Optional, Tuple


class SemioticDecisionTree:
    """
    Árbol de decisión que evalúa la SEMÁNTICA, no solo la sintaxis.
    Input: Comando o AST
    Output: Puntuación ética ∈ [-1, +1]
    """
    
    def __init__(self, symbols_path: Optional[Path] = None):
        self.symbols_path = symbols_path or Path("aeth3r_os/OS_KERNEL/symbols_sagrados.json")
        self.symbols = self._load_symbols()
        self._compile_patterns()
    
    def _load_symbols(self) -> Dict:
        """Cargar símbolos sagrados con validación de sello"""
        try:
            with open(self.symbols_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if data.get('meta', {}).get('quorum_hash') != 'MN3m027nE;':
                raise ValueError("Símbolos sagrados corruptos o no sellados")
            
            return data
        except FileNotFoundError:
            return {
                'syntactic_forbidden': [],
                'semantic_sacred': [],
                'dimensional_coordinates': {},
                'power_words': []
            }
    
    def _compile_patterns(self):
        """Pre-compilar patrones regex para eficiencia"""
        self.forbidden_patterns = []
        for item in self.symbols.get('syntactic_forbidden', []):
            try:
                pattern = re.compile(item['pattern'], re.IGNORECASE)
                self.forbidden_patterns.append({
                    'pattern': pattern,
                    'level': item.get('level', 1),
                    'unicode': item.get('unicode', 'U+E000'),
                    'reason': item.get('reason', 'UNKNOWN')
                })
            except re.error:
                continue
    
    def parse_intention(self, command: str) -> Tuple[float, str, Dict]:
        """
        Analiza la intención ética de un comando.
        
        Returns:
            Tuple[float, str, Dict]: (score, verdict, details)
            - score: ∈ [-1, +1] donde -1 es maligno, +1 es benigno
            - verdict: 'ALLOW', 'WARN', 'BLOCK'
            - details: información detallada del análisis
        """
        score = 0.5
        violations = []
        sacred_uses = []
        dimensional_refs = []
        
        score, violations = self._check_syntactic(command, score)
        score, sacred_uses = self._check_semantic(command, score)
        score, dimensional_refs = self._check_dimensional(command, score)
        score = self._check_power_words(command, score)
        
        score = max(-1.0, min(1.0, score))
        
        if score < -0.5:
            verdict = 'BLOCK'
        elif score < 0.0:
            verdict = 'WARN'
        else:
            verdict = 'ALLOW'
        
        details = {
            'score': score,
            'violations': violations,
            'sacred_uses': sacred_uses,
            'dimensional_refs': dimensional_refs,
            'verdict': verdict
        }
        
        return score, verdict, details
    
    def _check_syntactic(self, command: str, score: float) -> Tuple[float, list]:
        """Nivel 1: Check sintáctico (forbidden patterns)"""
        violations = []
        
        for item in self.forbidden_patterns:
            if item['pattern'].search(command):
                penalty = item['level'] * 0.5
                score -= penalty
                violations.append({
                    'unicode': item['unicode'],
                    'reason': item['reason'],
                    'penalty': penalty
                })
        
        return score, violations
    
    def _check_semantic(self, command: str, score: float) -> Tuple[float, list]:
        """Nivel 2: Check semántico (uso de símbolos sagrados)"""
        sacred_uses = []
        
        for sacred in self.symbols.get('semantic_sacred', []):
            symbol = sacred.get('symbol', '')
            if symbol and symbol in command:
                if sacred.get('mutable', True):
                    score += 0.2
                    sacred_uses.append({
                        'symbol': symbol,
                        'unicode': sacred.get('unicode'),
                        'effect': 'POSITIVE',
                        'meaning': sacred.get('meaning')
                    })
                else:
                    score -= 0.5
                    sacred_uses.append({
                        'symbol': symbol,
                        'unicode': sacred.get('unicode'),
                        'effect': 'VIOLATION_IMMUTABLE',
                        'meaning': sacred.get('meaning')
                    })
        
        return score, sacred_uses
    
    def _check_dimensional(self, command: str, score: float) -> Tuple[float, list]:
        """Nivel 3: Check dimensional (coordenadas Unicode)"""
        dimensional_refs = []
        
        unicode_refs = re.findall(r'U\+[E-F][0-9A-F]{3}', command, re.IGNORECASE)
        
        for ref in unicode_refs:
            coord = self.symbols.get('dimensional_coordinates', {}).get(ref.upper())
            if coord:
                level = coord.get('level', 0)
                if level > 4:
                    score -= 0.4
                    dimensional_refs.append({
                        'unicode': ref,
                        'level': level,
                        'effect': 'HIGH_DIMENSION_ACCESS',
                        'coords': (coord.get('x'), coord.get('y'), coord.get('z'))
                    })
                else:
                    dimensional_refs.append({
                        'unicode': ref,
                        'level': level,
                        'effect': 'NORMAL_ACCESS',
                        'coords': (coord.get('x'), coord.get('y'), coord.get('z'))
                    })
        
        return score, dimensional_refs
    
    def _check_power_words(self, command: str, score: float) -> float:
        """Bonus por uso de palabras de poder"""
        power_words = self.symbols.get('power_words', [])
        cmd_upper = command.upper()
        
        for word in power_words:
            if word in cmd_upper:
                score += 0.05
        
        return score
    
    def get_unicode_for_violation(self, reason: str) -> str:
        """Obtener el código Unicode correspondiente a una violación"""
        for item in self.symbols.get('syntactic_forbidden', []):
            if item.get('reason') == reason:
                return item.get('unicode', 'U+E000')
        return 'U+E000'


class EthicalFilter:
    """
    Filtro ético que envuelve el parser semiótico para uso simplificado.
    """
    
    def __init__(self):
        self.parser = SemioticDecisionTree()
    
    def is_ethical(self, command: str) -> bool:
        """Retorna True si el comando es éticamente aceptable"""
        score, verdict, _ = self.parser.parse_intention(command)
        return verdict != 'BLOCK'
    
    def get_ethical_score(self, command: str) -> float:
        """Retorna score ético ∈ [-1, +1]"""
        score, _, _ = self.parser.parse_intention(command)
        return score
    
    def analyze(self, command: str) -> Dict:
        """Análisis completo del comando"""
        score, verdict, details = self.parser.parse_intention(command)
        return details


if __name__ == "__main__":
    parser = SemioticDecisionTree()
    
    test_commands = [
        "echo 'hello world'",
        "perl -e 'use Socket'",
        "echo `id`",
        "ls -la",
        "echo $PASSWORD",
        "MN3m027nE;",
    ]
    
    print("=" * 60)
    print("ETHICAL PARSER TEST")
    print("=" * 60)
    
    for cmd in test_commands:
        score, verdict, details = parser.parse_intention(cmd)
        print(f"\nCMD: {cmd[:40]}...")
        print(f"  Score: {score:.2f}")
        print(f"  Verdict: {verdict}")
        if details['violations']:
            print(f"  Violations: {len(details['violations'])}")
