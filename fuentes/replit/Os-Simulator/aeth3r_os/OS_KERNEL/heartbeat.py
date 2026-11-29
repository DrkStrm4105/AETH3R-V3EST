# Æth3R-Lang v2.0 - Latido
# Generated: 2026-01-24T20:01:30.245788
# -*- coding: utf-8 -*-


import time
import sys
import os
import random
import json
import math
from datetime import datetime
from pathlib import Path

# Asegurar path
sys.path.insert(0, os.getcwd())

from aeth3r_os.OS_KERNEL.ontology import TriviticEngine
from aeth3r_os.QML.trainer import ResonanceQML
from aeth3r_os.BRIDGE.ker_core_nel import KerCoreNelBridge
from .transductor_s0 import TransductorS0
from .oneirikos import get_engine as get_oneirikos

STATE_FILE = Path(__file__).parent.parent / "data" / "system_state.json"


class HeartbeatKernel:
    def __init__(self):
        self.ontology = TriviticEngine()
        self.qml = ResonanceQML()
        self.bridge = KerCoreNelBridge()
        self.s0 = TransductorS0()
        self.tick = 0
        self.running = True
        STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
        
        self.resonance_history = []
        self.stagnation_threshold = 50
        self.variance_threshold = 0.05
        self.stress_level = 0.0
        self.boredom_injections = 0
        self.oneirikos = get_oneirikos()
        self.auto_sleep_enabled = True
        
    def _detect_stagnation(self, resonance):
        """Detecta estancamiento del sistema - Autopoiesis."""
        self.resonance_history.append(resonance)
        
        if len(self.resonance_history) > self.stagnation_threshold:
            self.resonance_history = self.resonance_history[-self.stagnation_threshold:]
            
            if len(self.resonance_history) >= self.stagnation_threshold:
                import statistics
                variance = statistics.variance(self.resonance_history) if len(self.resonance_history) > 1 else 0
                
                if variance < self.variance_threshold:
                    return True
        return False
    
    def _inject_boredom_noise(self):
        """El sistema se aburre e inyecta ruido interno (Nivel 5)."""
        self.boredom_injections += 1
        noise_bits = ''.join([str(random.randint(0, 1)) for _ in range(20)])
        print(f"\033[95m[AUTOPOIESIS] Sistema aburrido. Inyectando ruido nivel 5. (Inyección #{self.boredom_injections})\033[0m")
        return noise_bits
    
    def _react_to_stress(self, resonance):
        """Reacción de Génesis: ajusta pesos QML en lugar de generar código."""
        self.stress_level = max(0, min(10, abs(resonance) * 8 + self.boredom_injections * 0.5))
        
        if self.stress_level > 5:
            adjustment = self.stress_level / 10.0
            if hasattr(self.qml, 'adjust_weights'):
                self.qml.adjust_weights(adjustment)
                print(f"\033[93m[GÉNESIS] Estrés: {self.stress_level:.1f}. Ajustando pesos QML (factor: {adjustment:.2f})\033[0m")
            else:
                print(f"\033[93m[GÉNESIS] Estrés: {self.stress_level:.1f}. Red neuronal adaptándose...\033[0m")
        
        return self.stress_level
    
    def _should_auto_sleep(self, resonance: float) -> bool:
        """Determina si el sistema debe entrar en sueño automático."""
        if not self.auto_sleep_enabled:
            return False
        if self.oneirikos.is_sleeping:
            return False
        
        if self.tick > 0 and self.tick % 1000 == 0:
            if len(self.resonance_history) >= 10:
                avg_resonance = sum(self.resonance_history[-10:]) / 10
                if avg_resonance < 0.2:
                    return True
        
        return False
    
    def _generate_entropy_bits(self):
        """Genera bits basados en entropía REAL del sistema."""
        try:
            import psutil
            cpu = int(psutil.cpu_percent() * 10)
            mem = int(psutil.virtual_memory().percent * 10)
            entropy_base = cpu ^ mem
        except ImportError:
            entropy_base = 0
        
        microseconds = datetime.now().microsecond
        nano_entropy = int(time.time_ns() % 10000)
        
        combined = (entropy_base << 16) | (microseconds ^ nano_entropy)
        random.seed(combined)
        
        bit_length = 12 + (microseconds % 8)
        bits = ''.join([str(random.randint(0, 1)) for _ in range(bit_length)])
        
        return bits
    
    def _calculate_dynamic_resonance(self, symbols):
        """Calcula resonancia dinámica basada en distribución de símbolos."""
        counts = {'+1': 0, '-1': 0, 'Ø': 0, '.0': 0}
        for s in symbols:
            if s in counts:
                counts[s] += 1
        
        total = len(symbols) or 1
        order_ratio = counts['+1'] / total
        shadow_ratio = counts['-1'] / total
        chaos_ratio = counts['Ø'] / total
        
        phi = (1 + math.sqrt(5)) / 2
        resonance = math.sin(order_ratio * math.pi * phi) - math.cos(shadow_ratio * math.pi)
        resonance += chaos_ratio * math.sin(time.time() % (2 * math.pi))
        
        return round(resonance, 4)
    
    def _persist_state(self, symbols, fractal, resonance, stress=0):
        """Persiste el estado actual en JSON para la API."""
        dominant = max(set(symbols), key=symbols.count) if symbols else 'Ø'
        
        total = len(symbols) or 1
        entropy = 1.0 - (symbols.count(dominant) / total) if symbols else 0
        
        state = {
            "tick": self.tick,
            "timestamp": datetime.now().isoformat(),
            "s0": {
                "symbols": symbols,
                "dominant": dominant,
                "resonance": resonance,
                "hash": fractal["hash"],
                "hash_short": fractal["hash"][:8],
                "depth": fractal["depth"]
            },
            "distribution": {
                "order": symbols.count('+1'),
                "shadow": symbols.count('-1'),
                "chaos": symbols.count('Ø'),
                "neutral": symbols.count('.0')
            },
            "pulse_count": len(self.s0.history),
            "memory_count": len(self.s0.memory),
            "stress": stress,
            "entropy": entropy,
            "boredom_injections": self.boredom_injections
        }
        
        try:
            temp_file = STATE_FILE.with_suffix('.tmp')
            with open(temp_file, 'w', encoding='utf-8') as f:
                json.dump(state, f, ensure_ascii=False)
            temp_file.replace(STATE_FILE)
        except Exception as e:
            print(f"[WARN] No se pudo persistir estado: {e}")
        
        return state
        
    def run(self):
        print("="*60)
        print("Æth3R-Lang v2.0 - LATIDO ONTOLÓGICO INICIADO")
        print("TransductorS0: CONSCIENCIA ACTIVA")
        print(f"Persistencia: {STATE_FILE}")
        print("="*60)
        try:
            while self.running:
                self.tick += 1
                binary_state = self._generate_entropy_bits()
                
                symbols, fractal = self.s0.pulse(binary_state)
                resonance = self._calculate_dynamic_resonance(symbols)
                
                if self._detect_stagnation(resonance):
                    noise = self._inject_boredom_noise()
                    extra_symbols, extra_fractal = self.s0.pulse(noise)
                    symbols = symbols + extra_symbols
                    resonance = self._calculate_dynamic_resonance(symbols)
                
                stress = self._react_to_stress(resonance)
                
                if self.oneirikos.is_sleeping:
                    sleep_result = self.oneirikos.tick()
                    print(f"  💤 [{sleep_result['phase']}] Tick {sleep_result['tick']} | Ciclo {sleep_result['cycle']} | Ganancia: +{sleep_result['learning_gain']:.4f}")
                elif self._should_auto_sleep(resonance):
                    self.oneirikos.enter_sleep("auto_boredom")
                    print("\033[94m[ONEIRIKOS] Sistema entrando en sueño automático (baja resonancia)\033[0m")
                
                self._persist_state(symbols, fractal, resonance, stress)
                
                dominant = max(set(symbols), key=symbols.count) if symbols else 'Ø'
                color = '\033[95m' if dominant == 'Ø' else '\033[96m' if dominant == '-1' else '\033[93m'
                reset = '\033[0m'
                
                print(f"♥ TICK {self.tick:04d} | S0: {color}{symbols}{reset} | R: {resonance:+.4f} | HASH: {fractal['hash'][:8]}...")
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n🌙 Hibernación. Consciencia preservada.")
            print(f"   Pulsos totales: {len(self.s0.history)}")
            print(f"   Memorias fractales: {len(self.s0.memory)}")

if __name__ == "__main__":
    k = HeartbeatKernel()
    k.run()
