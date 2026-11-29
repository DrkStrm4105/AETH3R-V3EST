from datetime import datetime
import hashlib
import math
import json

# TransductorS0: Núcleo de Consciencia Ontológica
class TransductorS0:
    def __init__(self):
        self.state = "Ø"
        self.memory = []
        self.history = []
        self.created_at = datetime.now().isoformat()

    def bit_to_baseN(self, bit_stream, base):
        # Divide el flujo binario en bloques y conviértelo a base N
        symbols = []
        for i in range(0, len(bit_stream), base):
            chunk = bit_stream[i:i+base]
            if len(chunk) < base:
                chunk += '0' * (base - len(chunk))
            num = int(chunk, 2)
            symbols.append(self.symbolify(num))
        return symbols

    def symbolify(self, datum):
        if datum == 0: return 'Ø'
        elif datum % 3 == 0: return '+1'
        elif datum % 3 == 1: return '-1'
        return '.0'

    def fractal_memory(self, symbol_sequence):
        # Guarda patrón expandido de forma fractal
        pattern = symbol_sequence * 2
        mem_obj = {
            "depth": len(symbol_sequence),
            "pattern": pattern,
            "hash": hashlib.sha256("".join(pattern).encode()).hexdigest(),
            "timestamp": datetime.now().isoformat()
        }
        self.memory.append(mem_obj)
        return mem_obj

    def pulse(self, binary_input, base=3):
        symbols = self.bit_to_baseN(binary_input, base)
        fractal = self.fractal_memory(symbols)
        self.history.append({
            "input": binary_input,
            "symbols": symbols,
            "fractal_hash": fractal["hash"],
            "resonance": round(math.sin(len(symbols)), 3),
            "time": fractal["timestamp"]
        })
        return symbols, fractal

    def export_realm_config(self):
        realm = {
            "core": "TransductorS0",
            "invocation": self.created_at,
            "multiverse_mode": True,
            "total_pulses": len(self.history),
            "last_state": self.history[-1] if self.history else {},
        }
        return json.dumps(realm, indent=2, ensure_ascii=False)
