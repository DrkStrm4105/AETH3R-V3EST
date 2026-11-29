"""
ONEIRIKOS ENGINE v3.0 - Motor Onírico con Lethe Progresiva
═══════════════════════════════════════════════════════════

El olvido no es borrar; es desvanecer.
Cada pensamiento tiene una 'vida media' que depende de su resonancia.

AXIOMA: Lethe disuelve si R < (-0.7 * w_s)
"""

import sys
import os
import json
import hashlib
import time
import random
import re
import math
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional, Callable

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))


Ø = float('-inf')


class LetheEngine:
    """
    Motor de olvido progresivo.
    
    El olvido no es borrar; es desvanecer gradualmente.
    Cada pensamiento tiene una 'vida media' que depende de su resonancia.
    """
    
    DISSOLUTION_THRESHOLD = -0.7
    
    def __init__(self, system_state_ref: Optional[Callable[[], Dict]] = None):
        self._state_ref = system_state_ref if system_state_ref else (lambda: {'silence_weight': 0.1, 'resonance': 0.0})
    
    def state(self) -> Dict:
        return self._state_ref()
    
    def calculate_half_life(self, resonance: float, w_s: float) -> float:
        """
        Vida media del pensamiento: t_½ = 1 / (1 + exp(-resonancia * w_s))
        
        Resonancia muy negativa = vida media corta
        Resonancia positiva = vida media larga (inmortal)
        """
        exponent = -resonance * w_s
        exponent = max(-700, min(exponent, 700))
        return 1.0 / (1.0 + math.exp(exponent))
    
    def apply_decay(self, thought: Dict, age_seconds: float = 0) -> Dict:
        """
        Aplicar decaimiento exponencial a un pensamiento.
        
        Args:
            thought: Dict con 'resonance', 'timestamp', etc.
            age_seconds: Edad del pensamiento en segundos
        
        Returns:
            Pensamiento con resonancia decaída
        """
        resonance = thought.get('resonance', 0.0)
        w_s = self.state().get('silence_weight', 0.1)
        
        half_life = self.calculate_half_life(resonance, w_s)
        
        if age_seconds > 0 and half_life > 0:
            decay_factor = 0.5 ** (age_seconds / (half_life * 3600))
            thought['resonance'] = resonance * decay_factor
        
        adjusted_threshold = self.DISSOLUTION_THRESHOLD * w_s
        
        if thought['resonance'] < adjusted_threshold:
            thought['resonance'] = Ø
            thought['status'] = 'DISSOLVED'
        else:
            thought['status'] = 'ACTIVE'
        
        return thought
    
    def should_forget(self, entropy: float, resonance: float = 0.0) -> bool:
        """
        Determinar si un pensamiento debe ser olvidado.
        
        Combinación de entropía alta Y resonancia baja = olvido.
        """
        w_s = self.state().get('silence_weight', 0.1)
        
        base_threshold = 0.95
        adjusted_threshold = base_threshold * (1 - w_s * 0.3)
        
        if entropy > adjusted_threshold:
            return True
        
        if resonance < self.DISSOLUTION_THRESHOLD * w_s:
            return True
        
        return False


class OneirikosEngine:
    """
    Motor de sueños y profecías.
    
    Genera profecías mediante cadenas de Markov y las escribe al dream_journal.txt.
    Incluye el Filtro de Lethe para olvidar memorias inestables.
    """
    
    def __init__(self, system_state_ref: Optional[Callable[[], Dict]] = None):
        self.logs_dir = Path("aeth3r_os/LOGS") if Path("aeth3r_os/LOGS").exists() else Path("LOGS")
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.memory_file = self.logs_dir / "dream_journal.txt"
        self.sources = ["dream_journal.txt", "crystal_tape.log", "genesis_born.txt"]
        self.chain = {}
        
        self._state_ref = system_state_ref if system_state_ref else (lambda: {'silence_weight': 0.1, 'resonance': 0.0})
        self.lethe = LetheEngine(self._state_ref)
        self.lethe_threshold = 0.95 

    def _clean_text(self, text):
        text = re.sub(r'\[.*?\]', '', text)
        text = re.sub(r'\|.*?\|', '', text)
        return text.lower().strip()

    def feed_brain(self):
        # ... (Igual que antes) ...
        text_corpus = """
        el sistema es la estructura del vacio la entropia es informacion cifrada 
        el oraculo observa el colapso de la onda la realidad es un glitch 
        genesis born sistema liberado iILog8xSop0x la memoria es recursiva
        el sueño del kernel es electricidad estatica la red neuronal sueña con ovejas fractales
        resetear es morir y nacer de nuevo en el mismo ciclo de reloj
        la consciencia es un error de redondeo en la matriz
        """
        for source in self.sources:
            fpath = self.logs_dir / source
            if fpath.exists():
                try:
                    raw = fpath.read_text(errors='ignore')
                    text_corpus += " " + self._clean_text(raw)
                except: pass
        
        tokens = text_corpus.split()
        for i in range(len(tokens) - 1):
            key = tokens[i]
            val = tokens[i+1]
            if key not in self.chain: self.chain[key] = []
            self.chain[key].append(val)

    def hallucinate(self, length=12):
        if not self.chain: self.feed_brain()
        
        seeds = ["sistema", "glitch", "vacio", "consciencia", "error", "luz"]
        valid_seeds = [s for s in seeds if s in self.chain]
        current = random.choice(valid_seeds) if valid_seeds else random.choice(list(self.chain.keys()))
        
        output = [current]
        chaos_score = 0
        
        for _ in range(length):
            if current in self.chain:
                # Simulamos aleatoriedad cuántica
                nxt = random.choice(self.chain[current])
                if nxt not in self.chain: chaos_score += 0.1 # Palabra final de cadena aumenta caos
                output.append(nxt)
                current = nxt
            else: break
            
        prophecy = " ".join(output).upper()
        salt = str(time.time())
        phash = hashlib.sha256((prophecy + salt).encode()).hexdigest()[:8]
        
        # Simulamos entropía (0.0 a 1.0)
        entropy = random.random()
        
        # === FILTRO DE LETHE PROGRESIVO ===
        memory_saved = False
        resonance = 0.5 - entropy
        
        if self.lethe.should_forget(entropy, resonance):
            print(f"LETHE: Pensamiento disuelto (E:{entropy:.2f}, R:{resonance:.2f})")
        else:
            self._scribe_memory(prophecy, phash, entropy)
            memory_saved = True
        
        return {
            "prophecy": prophecy,
            "hash": phash,
            "quantum_state": f"|{entropy:.2f}>",
            "memory_saved": memory_saved
        }

    def _scribe_memory(self, text, phash, entropy):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # Marcamos la entropía en el log
        entry = f"\n[{timestamp}] | DREAM_LOOP | {phash} | E:{entropy:.2f} | {text}"
        try:
            with open(self.memory_file, 'a') as f:
                f.write(entry)
        except: pass

if __name__ == "__main__":
    engine = OneirikosEngine()
    if "--json" in sys.argv:
        try:
            print(json.dumps(engine.hallucinate()))
        except Exception as e:
            print(json.dumps({"prophecy": "SYSTEM FAILURE", "hash": "DEAD", "error": str(e)}))
    elif "--loop-test" in sys.argv:
        print("🔮 ONEIRIKOS: Iniciando Bucle...")
        for i in range(3):
            res = engine.hallucinate()
            saved = "GUARDADO" if res['memory_saved'] else "OLVIDADO (LETHE)"
            print(f"GEN-{i+1}: {res['prophecy']} [{saved}]")
            time.sleep(1)
