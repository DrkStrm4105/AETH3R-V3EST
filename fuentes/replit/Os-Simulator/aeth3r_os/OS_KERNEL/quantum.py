import math
import random
import time
import json

class QuantumKernel:
    """
    Simulador de Mecánica Cuántica para Sistemas Ontológicos.
    Maneja Qubits, Superposición y Entrelazamiento Simulado.
    """
    def __init__(self):
        self.state_vector = [1.0, 0.0] # Inicializado en |0>
        self.coherence = 1.0
        self.entangled_nodes = []

    def hadamard_gate(self):
        """
        Aplica una puerta Hadamard (H) para poner el sistema en Superposición.
        Transforma |0> en (|0> + |1>) / sqrt(2)
        """
        self.state_vector = [
            (1 / math.sqrt(2)),
            (1 / math.sqrt(2))
        ]
        self.coherence = 0.99 # Ligera decoherencia por operación
        return self.state_vector

    def apply_noise(self, entropy_level):
        """Introduce ruido ambiental (decoherencia)"""
        noise = entropy_level * 0.1
        self.state_vector[0] -= noise
        self.state_vector[1] += noise
        self.coherence -= noise
        # Normalizar vector
        norm = math.sqrt(self.state_vector[0]**2 + self.state_vector[1]**2)
        self.state_vector = [x/norm for x in self.state_vector]

    def measure(self):
        """
        Colapsa la función de onda.
        Devuelve 0 o 1 basado en la probabilidad de las amplitudes.
        """
        prob_0 = self.state_vector[0] ** 2
        # El Universo decide:
        outcome = 0 if random.random() < prob_0 else 1
        
        # Actualizar estado post-medición (Colapso)
        self.state_vector = [1.0, 0.0] if outcome == 0 else [0.0, 1.0]
        return outcome

    def get_system_status(self):
        """Devuelve el estado en formato JSON para el Frontend"""
        return json.dumps({
            "amplitude_0": round(self.state_vector[0], 4),
            "amplitude_1": round(self.state_vector[1], 4),
            "coherence": round(self.coherence, 4),
            "superposition": 0.3 < self.state_vector[0] < 0.9
        })

# --- PRUEBA DE CAMPO (Ejecutable desde CMD) ---
if __name__ == "__main__":
    qpu = QuantumKernel()
    print("[⚛️] INICIANDO QUANTUM PROCESSING UNIT (QPU)...")
    print(f"Estado Inicial: |0> (Amp: {qpu.state_vector})")
    
    print("\n[H] APLICANDO PUERTA HADAMARD (Creando Superposición)...")
    qpu.hadamard_gate()
    print(f"Estado: {qpu.state_vector}")
    print("El sistema está en todos los estados a la vez.")
    
    print("\n[!] MIDIENDO EL SISTEMA (Colapso)...")
    time.sleep(1)
    resultado = qpu.measure()
    print(f"RESULTADO: |{resultado}>")
    
    if resultado == 1:
        print(">> El gato está VIVO.")
    else:
        print(">> El gato está MUERTO.")