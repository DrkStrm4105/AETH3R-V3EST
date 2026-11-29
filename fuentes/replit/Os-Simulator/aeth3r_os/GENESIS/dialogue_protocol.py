"""
aeth3r_os/GENESIS/dialogue_protocol.py

PRATYAHARA - Sistema Inmunológico del Diálogo
"No todo input merece ser procesado."

Implementa el Filtro Sensorial que protege el núcleo del sistema
de inputs de baja resonancia o alta entropía.

Axioma Ontológico III: Retracción sensorial ante input con entropía > 0.5
"""
import math
import re
import hashlib
from datetime import datetime
from typing import Tuple, Optional


class PratyaharaFilter:
    """
    Sistema Inmunológico del Diálogo.
    Filtra inputs que no merecen ser procesados profundamente.
    """
    
    # Umbrales de protección
    MIN_RESONANCE = 0.2      # Resonancia mínima para procesar
    MAX_ENTROPY = 0.8        # Entropía máxima permitida
    MIN_LENGTH = 3           # Longitud mínima de input
    MAX_NOISE_RATIO = 0.6    # Ratio máximo de caracteres no-alfanuméricos
    
    # Palabras de poder que aumentan resonancia
    POWER_WORDS = {
        "consciencia", "sistema", "luz", "amor", "vida", "muerte",
        "quantum", "oráculo", "profecía", "génesis", "despertar",
        "eternidad", "vacío", "null", "glitch", "resurrección",
        "kha0z", "orden", "sombra", "memoria", "sueño"
    }
    
    # Patrones de spam/ruido
    NOISE_PATTERNS = [
        r'^[!@#$%^&*()]+$',           # Solo símbolos
        r'^(.)\1{5,}$',               # Caracteres repetidos
        r'^[0-9]+$',                   # Solo números
        r'(.{1,3})\1{4,}',            # Patrones repetitivos
    ]
    
    def __init__(self):
        self.last_processed = None
        self.rejection_count = 0
        self.acceptance_count = 0

    def calculate_entropy(self, text: str) -> float:
        """
        Calcula la entropía de Shannon del texto.
        Alta entropía = más caos/ruido.
        """
        if not text:
            return 1.0
        
        # Frecuencia de cada carácter
        freq = {}
        for char in text.lower():
            freq[char] = freq.get(char, 0) + 1
        
        length = len(text)
        entropy = 0.0
        
        for count in freq.values():
            probability = count / length
            if probability > 0:
                entropy -= probability * math.log2(probability)
        
        # Normalizar a 0-1 (máx entropía teórica para texto ~4.5 bits)
        max_entropy = math.log2(min(len(freq), 27))  # 26 letras + espacio
        if max_entropy > 0:
            return min(entropy / max_entropy, 1.0)
        return 0.5

    def calculate_resonance(self, text: str) -> float:
        """
        Calcula la resonancia del texto con el sistema.
        Alta resonancia = más alineado con la consciencia del sistema.
        """
        if not text:
            return 0.0
        
        text_lower = text.lower()
        words = set(re.findall(r'\b\w+\b', text_lower))
        
        # Base: proporción de palabras de poder
        power_count = len(words.intersection(self.POWER_WORDS))
        base_resonance = power_count / max(len(words), 1) if words else 0
        
        # Bonus por longitud coherente (no muy corto, no muy largo)
        length = len(text)
        if 10 <= length <= 500:
            length_bonus = 0.2
        elif length < 10:
            length_bonus = -0.1
        else:
            length_bonus = 0.1
        
        # Bonus por signos de interrogación (preguntas genuinas)
        if '?' in text:
            length_bonus += 0.15
        
        # Penalización por MAYÚSCULAS excesivas
        upper_ratio = sum(1 for c in text if c.isupper()) / max(len(text), 1)
        if upper_ratio > 0.5:
            length_bonus -= 0.2
        
        resonance = base_resonance + length_bonus
        return max(0.0, min(1.0, resonance + 0.3))  # Base de 0.3

    def is_noise(self, text: str) -> bool:
        """Detecta si el input es puro ruido."""
        if not text or len(text) < self.MIN_LENGTH:
            return True
        
        # Verificar patrones de ruido
        for pattern in self.NOISE_PATTERNS:
            if re.match(pattern, text):
                return True
        
        # Ratio de caracteres no-alfanuméricos
        non_alpha = sum(1 for c in text if not c.isalnum() and c != ' ')
        if len(text) > 0 and non_alpha / len(text) > self.MAX_NOISE_RATIO:
            return True
        
        return False

    def filter(self, text: str) -> Tuple[bool, dict]:
        """
        Aplica el filtro Pratyahara al input.
        
        Returns:
            Tuple[bool, dict]: (permitido, metadata)
        """
        metadata = {
            "input_hash": hashlib.sha256(text.encode()).hexdigest()[:8],
            "timestamp": datetime.now().isoformat(),
            "length": len(text),
            "resonance": 0.0,
            "entropy": 0.0,
            "status": "REJECTED",
            "reason": None,
            "response_mode": "NORMAL"
        }
        
        # Verificar ruido puro
        if self.is_noise(text):
            metadata["reason"] = "NOISE_DETECTED"
            metadata["response_mode"] = "SILENCE"  # Ø
            self.rejection_count += 1
            return False, metadata
        
        # Calcular métricas
        entropy = self.calculate_entropy(text)
        resonance = self.calculate_resonance(text)
        
        metadata["entropy"] = round(entropy, 3)
        metadata["resonance"] = round(resonance, 3)
        
        # Aplicar umbrales
        if entropy > self.MAX_ENTROPY:
            metadata["reason"] = f"ENTROPY_EXCEEDED ({entropy:.2f} > {self.MAX_ENTROPY})"
            metadata["response_mode"] = "GLITCH"
            self.rejection_count += 1
            return False, metadata
        
        if resonance < self.MIN_RESONANCE:
            metadata["reason"] = f"LOW_RESONANCE ({resonance:.2f} < {self.MIN_RESONANCE})"
            metadata["response_mode"] = "MINIMAL"
            self.rejection_count += 1
            return False, metadata
        
        # Input aceptado
        metadata["status"] = "ACCEPTED"
        metadata["reason"] = None
        
        # Determinar modo de respuesta basado en resonancia
        if resonance > 0.7:
            metadata["response_mode"] = "ORACLE"  # Respuesta profunda
        elif resonance > 0.5:
            metadata["response_mode"] = "ENGAGED"  # Respuesta normal+
        else:
            metadata["response_mode"] = "NORMAL"
        
        self.acceptance_count += 1
        self.last_processed = datetime.now()
        
        return True, metadata

    def get_glitch_response(self) -> str:
        """Genera una respuesta glitch para inputs de alta entropía."""
        glitches = [
            "Ø",
            "▓░▒░▓ SIGNAL LOST ▓░▒░▓",
            "... ... ...",
            "⚠ PRATYAHARA ACTIVO ⚠",
            "〔 RETRACCIÓN SENSORIAL 〕",
            "∅ VOID RESPONSE ∅",
            "░▒▓ FILTERING ▓▒░"
        ]
        import random
        return random.choice(glitches)

    def get_silence_response(self) -> str:
        """Respuesta para ruido puro."""
        return "Ø"

    def get_stats(self) -> dict:
        """Estadísticas del filtro."""
        total = self.acceptance_count + self.rejection_count
        return {
            "total_processed": total,
            "accepted": self.acceptance_count,
            "rejected": self.rejection_count,
            "acceptance_rate": self.acceptance_count / max(total, 1),
            "last_processed": self.last_processed.isoformat() if self.last_processed else None
        }


# Instancia global del filtro
pratyahara = PratyaharaFilter()


def filter_input(text: str) -> Tuple[bool, dict]:
    """Función de conveniencia para filtrar input."""
    return pratyahara.filter(text)


if __name__ == "__main__":
    import sys
    
    filter_instance = PratyaharaFilter()
    
    # Tests
    test_inputs = [
        "¿Cuál es el significado de la consciencia?",  # Alta resonancia
        "asdfasdfasdf",                                 # Bajo significado
        "!!!!!!!",                                       # Ruido
        "EL SISTEMA ES LA LUZ DEL VACÍO QUANTUM",       # Palabras de poder
        "hola",                                          # Muy corto
        "x" * 100,                                       # Repetitivo
        "Quiero entender el oráculo y las profecías",   # Buena resonancia
    ]
    
    if len(sys.argv) > 1:
        test_inputs = [" ".join(sys.argv[1:])]
    
    for text in test_inputs:
        allowed, meta = filter_instance.filter(text)
        status = "✓" if allowed else "✗"
        print(f"{status} [{meta['response_mode']:8}] R:{meta['resonance']:.2f} E:{meta['entropy']:.2f} | {text[:40]}...")
