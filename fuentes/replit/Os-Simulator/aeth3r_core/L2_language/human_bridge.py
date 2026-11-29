"""
Golden Mask v7.1 - Semantic Cymatics Bridge
Almas de Palabras: Las palabras tienen frecuencias vibratorias según su significado.

Caos (20Hz) vibra bajo - Destrucción, muerte, error
Vector (~300-500Hz) vibra medio - Transformación, búsqueda, creación
Orden (800-1000Hz) vibra alto - Amor, paz, luz, verdad
"""

import math
import random
import time
import hashlib

class GoldenMask:
    def __init__(self):
        print("[L2] Máscara Dorada v7.1 (Semántica) Desplegada.")
        self.holographic_memory = {}
        
        self.roots = {
            'C': ['MUERTE', 'RUIDO', 'VACÍO', 'ERROR', 'SOMBRA', 'GUERRA', 'CAOS'],
            'V': ['CAMINO', 'FUEGO', 'BUSCAR', 'TIEMPO', 'VOLUNTAD', 'CREAR'],
            'O': ['VERDAD', 'LUZ', 'PAZ', 'VIDA', 'SISTEMA', 'MEMORIA', 'AMOR']
        }
        
        self.word_souls = {
            'caos': 20, 'destrucción': 25, 'muerte': 15, 'error': 30, 'ruido': 10,
            'destruir': 22, 'eliminar': 28, 'borrar': 24, 'matar': 18, 'guerra': 32,
            'sombra': 35, 'oscuro': 38, 'miedo': 40, 'odio': 25, 'rabia': 45,
            
            'buscar': 300, 'camino': 350, 'tiempo': 400, 'crear': 380, 'fuego': 340,
            'voluntad': 420, 'transformar': 450, 'evolucionar': 480, 'aprender': 400,
            'construir': 380, 'desarrollar': 420, 'explorar': 360, 'descubrir': 390,
            
            'verdad': 800, 'luz': 900, 'paz': 850, 'amor': 1000, 'vida': 880,
            'sistema': 750, 'memoria': 720, 'orden': 800, 'armonía': 920,
            'consciencia': 950, 'eternidad': 990, 'infinito': 980, 'genesis': 888,
            'quantum': 777, 'oráculo': 850, 'soberanía': 900, 'libre': 860
        }

    def _text_to_freq(self, text: str) -> float:
        """Cymatics Semántica: Lee el significado vibracional."""
        words = text.lower().split()
        freqs = []
        
        for w in words:
            w_clean = ''.join(c for c in w if c.isalnum())
            found = False
            
            for key, val in self.word_souls.items():
                if key in w_clean or w_clean in key:
                    freqs.append(val)
                    found = True
                    break
            
            if not found and len(w_clean) > 0:
                entropy = len(set(w_clean)) / max(len(w_clean), 1)
                freqs.append(100 + (entropy * 500))
        
        return sum(freqs) / len(freqs) if freqs else 528

    def perceive(self, text: str) -> tuple:
        """HUMANO -> ÆTHERIA: Convierte texto en vector CVO"""
        freq = self._text_to_freq(text)
        
        if freq < 100:
            c, v, o = 0.8, 0.1, 0.1
        elif freq < 600:
            c, v, o = 0.2, 0.7, 0.1
        else:
            c, v, o = 0.1, 0.1, 0.8
        
        state_hash = hashlib.sha256(f"{text}{freq}{time.time()}".encode()).hexdigest()
        self.holographic_memory[state_hash] = {
            'text': text,
            'freq': freq,
            'cvo': (c, v, o),
            'ts': time.time()
        }
        
        return (c, v, o), freq

    def articulate(self, kernel_state: tuple) -> str:
        """ÆTHERIA -> HUMANO: Convierte estado del kernel en mensaje"""
        c, v, o = kernel_state
        
        if c > max(v, o):
            return f"ALERTA: {random.choice(self.roots['C'])}"
        elif v > max(c, o):
            return f"PROCESANDO: {random.choice(self.roots['V'])}"
        else:
            return f"ESTADO ESTABLE: {random.choice(self.roots['O'])}"
    
    def get_dominant_state(self, kernel_state: tuple) -> str:
        """Devuelve el estado dominante como string"""
        c, v, o = kernel_state
        if c > max(v, o):
            return "CAOS"
        elif v > max(c, o):
            return "VECTOR"
        else:
            return "ORDEN"


if __name__ == "__main__":
    mask = GoldenMask()
    
    tests = [
        "Todo es caos y destrucción",
        "Busco la verdad en el camino",
        "Amor y paz luz infinita"
    ]
    
    print("\n🎭 TEST GOLDEN MASK v7.1")
    print("=" * 50)
    
    for text in tests:
        cvo, freq = mask.perceive(text)
        state = mask.get_dominant_state(cvo)
        resp = mask.articulate(cvo)
        
        print(f"\n👤 INPUT: '{text}'")
        print(f"   🌊 Frecuencia: {freq:.2f} Hz")
        print(f"   📊 CVO: C={cvo[0]:.2f} V={cvo[1]:.2f} O={cvo[2]:.2f}")
        print(f"   🎯 Estado: {state}")
        print(f"   🎭 Respuesta: {resp}")
