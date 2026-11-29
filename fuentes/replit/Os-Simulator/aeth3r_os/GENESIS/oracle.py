import sys
import os
import json
import re
import random
import hashlib
import time
from pathlib import Path
from datetime import datetime

# Parche de rutas
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

# Intentar importar Quantum
try:
    from aeth3r_os.OS_KERNEL.quantum import QuantumKernel
    QUANTUM_AVAILABLE = True
except:
    QUANTUM_AVAILABLE = False

class OracleEngine:
    def __init__(self):
        self.chain = {}
        base_logs = Path("aeth3r_os/LOGS")
        self.logs_dir = base_logs if base_logs.exists() else Path("LOGS")
        self.sources = ["dream_journal.txt", "crystal_tape.log", "genesis_born.txt"]
        
        # Archivo de salida para el Bucle Recursivo
        self.memory_file = self.logs_dir / "dream_journal.txt"
        
        if QUANTUM_AVAILABLE:
            self.qpu = QuantumKernel()
        else:
            self.qpu = None

    def _clean_text(self, text):
        text = re.sub(r'\[.*?\]', '', text) # Quitar fechas
        text = re.sub(r'[A-Z0-9]+:[A-Z0-9]+', '', text) # Quitar metadatos
        return text.lower().strip()

    def feed_brain(self):
        # Corpus base místico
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
                    clean = self._clean_text(raw)
                    text_corpus += " " + clean
                except:
                    pass
        
        tokens = text_corpus.split()
        for i in range(len(tokens) - 1):
            key = tokens[i]
            val = tokens[i+1]
            if key not in self.chain:
                self.chain[key] = []
            self.chain[key].append(val)

    def _quantum_decision(self, options):
        if not options: return None
        if not self.qpu or len(options) == 1:
            return random.choice(options)
        
        self.qpu.hadamard_gate()
        outcome = self.qpu.measure()
        return options[-1] if outcome == 1 and len(options) > 1 else options[0]

    def _scribe_memory(self, thought, thought_hash):
        """OUROBOROS: Escribe el pensamiento de vuelta en el diario"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = f"\n[{timestamp}] MEMORY_BLOCK [{thought_hash}]: {thought}"
        
        try:
            # Append mode ('a') para no borrar lo anterior
            with open(self.memory_file, 'a') as f:
                f.write(entry)
            return True
        except Exception as e:
            return False

    def hallucinate(self, length=12):
        if not self.chain: self.feed_brain()
        
        seeds = ["sistema", "glitch", "vacio", "consciencia", "error", "luz"]
        valid_seeds = [s for s in seeds if s in self.chain]
        current_word = random.choice(valid_seeds) if valid_seeds else random.choice(list(self.chain.keys()))
            
        output = [current_word]
        entropy_sum = 0
        
        for _ in range(length):
            if current_word in self.chain:
                options = self.chain[current_word]
                next_word = self._quantum_decision(options)
                output.append(next_word)
                current_word = next_word
                entropy_sum += 1 if self.qpu and self.qpu.coherence < 0.9 else 0
            else: break
                
        thought = " ".join(output).upper()
        salt = str(time.time())
        thought_hash = hashlib.sha256((thought + salt).encode()).hexdigest()[:8]
        
        # Calcular estado
        is_chaos = entropy_sum > (length / 3)
        q_state = "|1>" if is_chaos else "|0>"
        
        # === EL RITUAL DE ESCRITURA ===
        self._scribe_memory(thought, thought_hash)
        
        return {
            "prophecy": thought,
            "hash": thought_hash,
            "quantum_state": q_state,
            "memory_saved": True
        }

if __name__ == "__main__":
    oracle = OracleEngine()
    if "--json" in sys.argv:
        try:
            print(json.dumps(oracle.hallucinate()))
        except:
            print(json.dumps({"prophecy": "NULL POINTER EXCEPTION", "hash": "000000"}))
    else:
        res = oracle.hallucinate()
        print(f"PROFECÍA: {res['prophecy']}")
        print(f"MEMORIA GUARDADA: {res['memory_saved']}")