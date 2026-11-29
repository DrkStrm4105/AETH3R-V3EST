"""
Lóbulo Frontal: Quantum Machine Learning Node
Sistema de predicción probabilística para SistemaGPT.

NO usa lógica determinista (if/else directo), usa PROBABILIDAD.
Implementa QuantumObserver con estado vectorizado simulando qubits.
"""

import math
import random
from typing import List, Tuple, Optional, Dict, Any
from collections import deque


class QuantumObserver:
    """
    Observador cuántico con estado vectorizado.
    Simula qubits para predicción probabilística del sistema.
    Integrado con Groky Logic para detección de apatía.
    """
    
    def __init__(self, n_qubits: int = 4):
        self.n_qubits = n_qubits
        self.dim = 2 ** n_qubits
        self.state_vector = self._init_superposition()
        self.history_health: deque = deque(maxlen=50)
        self.history_entropy: deque = deque(maxlen=50)
        self.history_load: deque = deque(maxlen=50)
        self.history_fear: deque = deque(maxlen=50)
        self.markov_matrix = self._init_markov_matrix()
        self.last_prediction: Optional[str] = None
        self.uncertainty: float = 0.5
        self.stasis_mode: bool = False
        self.stasis_cycles: int = 0
        self.fear_threshold: float = 0.01
        
    def _init_superposition(self) -> List[complex]:
        """Inicializar estado en superposición uniforme"""
        amplitude = 1.0 / math.sqrt(self.dim)
        return [complex(amplitude, 0) for _ in range(self.dim)]
    
    def _init_markov_matrix(self) -> List[List[float]]:
        """
        Matriz de transición de Markov para 4 estados:
        0: STABLE, 1: GROWING, 2: DECLINING, 3: CRITICAL
        """
        return [
            [0.7, 0.2, 0.08, 0.02],
            [0.3, 0.4, 0.2, 0.1],
            [0.1, 0.15, 0.5, 0.25],
            [0.05, 0.1, 0.35, 0.5]
        ]
    
    def observe(self, health: float, entropy: float, cpu_load: float = 0.5, mem_load: float = 0.5, fear_signal: float = 0.5):
        """
        Registrar observación del sistema.
        Actualiza el estado cuántico basado en las mediciones.
        GROKY LOGIC: Si fear_signal = 0, activa Stasis Mode.
        """
        self.history_health.append(health)
        self.history_entropy.append(entropy)
        self.history_fear.append(fear_signal)
        avg_load = (cpu_load + mem_load) / 2
        self.history_load.append(avg_load)
        
        stasis_result = self._check_stasis(fear_signal)
        if not self.stasis_mode:
            self._evolve_state(health, entropy, avg_load)
    
    def _check_stasis(self, fear_signal: float) -> Dict[str, Any]:
        """
        GROKY LOGIC: Verificar si el sistema debe entrar en Stasis Mode
        Si la señal de miedo es 0 (o casi 0), congelar para evitar colapso por apatía
        """
        if fear_signal <= self.fear_threshold:
            if not self.stasis_mode:
                self.stasis_mode = True
                self.stasis_cycles = 1
                return {
                    'stasis_activated': True,
                    'message': 'STASIS MODE: Sistema congelado por apatía (fear=0)',
                    'cycles': self.stasis_cycles
                }
            else:
                self.stasis_cycles += 1
                return {
                    'stasis_active': True,
                    'cycles': self.stasis_cycles
                }
        else:
            was_stasis = self.stasis_mode
            self.stasis_mode = False
            cycles = self.stasis_cycles
            self.stasis_cycles = 0
            if was_stasis:
                return {
                    'stasis_released': True,
                    'message': f'STASIS liberado después de {cycles} ciclos',
                    'cycles_total': cycles
                }
        return {'stasis_active': False}
        
    def _evolve_state(self, health: float, entropy: float, load: float):
        """
        Evolucionar el estado cuántico probabilísticamente.
        Usa rotaciones basadas en las métricas del sistema.
        """
        theta_health = math.pi * (health / 100.0)
        theta_entropy = math.pi * entropy
        theta_load = math.pi * load
        
        new_state = []
        for i, amp in enumerate(self.state_vector):
            phase = (theta_health * (i % 2) + 
                    theta_entropy * ((i >> 1) % 2) + 
                    theta_load * ((i >> 2) % 2))
            rotation = complex(math.cos(phase), math.sin(phase))
            new_state.append(amp * rotation)
        
        norm = math.sqrt(sum(abs(a)**2 for a in new_state))
        if norm > 0:
            self.state_vector = [a / norm for a in new_state]
        
        self.uncertainty = self._calculate_uncertainty()
    
    def _calculate_uncertainty(self) -> float:
        """
        Calcular incertidumbre del sistema (entropía de von Neumann simplificada).
        Onda estable = baja incertidumbre, onda caótica = alta incertidumbre.
        """
        probabilities = [abs(a)**2 for a in self.state_vector]
        entropy = 0.0
        for p in probabilities:
            if p > 1e-10:
                entropy -= p * math.log2(p)
        return min(1.0, entropy / self.n_qubits)
    
    def _softmax(self, logits: List[float], temperature: float = 1.0) -> List[float]:
        """Softmax function for continuous probabilistic mapping."""
        max_logit = max(logits)
        exp_logits = [math.exp((x - max_logit) / temperature) for x in logits]
        total = sum(exp_logits)
        return [e / total for e in exp_logits]
    
    def _sigmoid(self, x: float) -> float:
        """Sigmoid function for smooth probability mapping."""
        return 1.0 / (1.0 + math.exp(-x))
    
    def _classify_state(self, health: float) -> int:
        """
        Clasificar estado usando PROBABILIDAD CONTINUA (softmax).
        NO usa if/elif determinísticos.
        0: STABLE, 1: GROWING, 2: DECLINING, 3: CRITICAL
        """
        recent = list(self.history_health)[-5:] if len(self.history_health) >= 2 else [health]
        trend = (recent[-1] - recent[0]) if len(recent) >= 2 else 0
        
        noise = random.gauss(0, 5)
        h = health + noise
        
        stable_logit = self._sigmoid((h - 50) / 20) * 2 + self._sigmoid(trend / 10)
        growing_logit = self._sigmoid((h - 40) / 25) + self._sigmoid(trend / 5) * 1.5
        declining_logit = self._sigmoid((60 - h) / 20) + self._sigmoid(-trend / 5) * 1.5
        critical_logit = self._sigmoid((30 - h) / 15) * 2 + self._sigmoid(-trend / 3)
        
        logits = [stable_logit, growing_logit, declining_logit, critical_logit]
        probs = self._softmax(logits, temperature=0.8)
        
        r = random.random()
        cumulative = 0.0
        for i, p in enumerate(probs):
            cumulative += p
            if r < cumulative:
                return i
        return 0
    
    def predict_collapse(self, steps_ahead: int = 10) -> Dict[str, Any]:
        """
        Predecir estado del sistema en t+steps_ahead ticks.
        Usa cadena de Markov con el estado actual.
        
        Returns:
            {
                'prediction': 'STABLE' | 'GROWING' | 'DECLINING' | 'CRITICAL',
                'probability': float,
                'alert': bool,
                'confidence': float,
                'distribution': [p_stable, p_growing, p_declining, p_critical]
            }
        """
        if len(self.history_health) < 2:
            return {
                'prediction': 'STABLE',
                'probability': 0.5,
                'alert': False,
                'confidence': 0.0,
                'distribution': [0.25, 0.25, 0.25, 0.25]
            }
        
        current_health = self.history_health[-1]
        current_state = self._classify_state(current_health)
        
        state_probs = [0.0, 0.0, 0.0, 0.0]
        state_probs[current_state] = 1.0
        
        for _ in range(steps_ahead):
            new_probs = [0.0, 0.0, 0.0, 0.0]
            for from_state in range(4):
                for to_state in range(4):
                    new_probs[to_state] += state_probs[from_state] * self.markov_matrix[from_state][to_state]
            
            noise = [random.gauss(0, 0.02) for _ in range(4)]
            state_probs = [max(0, p + n) for p, n in zip(new_probs, noise)]
            total = sum(state_probs)
            state_probs = [p / total for p in state_probs]
        
        state_names = ['STABLE', 'GROWING', 'DECLINING', 'CRITICAL']
        
        quantum_bias = [abs(self.state_vector[i % self.dim])**2 for i in range(4)]
        quantum_total = sum(quantum_bias)
        quantum_bias = [b / quantum_total for b in quantum_bias]
        
        alpha = 0.3
        final_probs = [(1 - alpha) * m + alpha * q for m, q in zip(state_probs, quantum_bias)]
        total = sum(final_probs)
        final_probs = [p / total for p in final_probs]
        
        max_prob = max(final_probs)
        predicted_state = final_probs.index(max_prob)
        prediction = state_names[predicted_state]
        
        confidence = 1.0 - self.uncertainty
        alert = prediction == 'CRITICAL' and max_prob > 0.3
        
        self.last_prediction = prediction
        
        return {
            'prediction': prediction,
            'probability': max_prob,
            'alert': alert,
            'confidence': confidence,
            'distribution': final_probs
        }
    
    def suggest_optimal_base(self, current_base: int = 2) -> Dict[str, Any]:
        """
        Sugerir base óptima usando PROBABILIDAD CONTINUA.
        Calcula probabilidades para ambas bases simultáneamente y muestrea.
        NO usa if/else determinísticos para decidir.
        """
        data_threshold = 3
        has_data = len(self.history_load) >= data_threshold
        
        recent_load = list(self.history_load)[-10:] if has_data else [0.5]
        avg_load = sum(recent_load) / len(recent_load)
        load_variance = sum((l - avg_load)**2 for l in recent_load) / max(1, len(recent_load))
        
        noise = random.gauss(0, 0.05)
        perceived_load = max(0, min(1, avg_load + noise))
        
        base_factor = self._sigmoid((current_base - 5) / 3)
        
        prob_to_base10 = self._sigmoid((perceived_load - 0.8) * 10) * (1 - base_factor)
        prob_to_base2 = self._sigmoid((0.1 - perceived_load) * 10) * base_factor
        prob_no_change = 1.0 - prob_to_base10 - prob_to_base2
        
        probs = self._softmax([prob_no_change * 2, prob_to_base2, prob_to_base10], temperature=0.5)
        
        r = random.random()
        cumulative = 0.0
        choice = 0
        for i, p in enumerate(probs):
            cumulative += p
            if r < cumulative:
                choice = i
                break
        
        suggestion = None
        reason = None
        max_prob = max(probs[1], probs[2])
        
        reasons = [
            None,
            f'Low load detected ({avg_load*100:.1f}%). Recommended Shift -> BASE 2',
            f'High load detected ({avg_load*100:.1f}%). Recommended Shift -> BASE 10'
        ]
        suggestions = [None, 2, 10]
        
        suggestion = suggestions[choice]
        reason = reasons[choice]
        
        stability = 1.0 / (1.0 + load_variance * 10)
        confidence = max_prob * stability * (1.0 if has_data else 0.0)
        
        return {
            'suggestion': suggestion,
            'reason': reason,
            'confidence': confidence,
            'load_avg': avg_load,
            'probability': max_prob,
            'distribution': {'no_change': probs[0], 'base2': probs[1], 'base10': probs[2]}
        }
    
    def get_wave_state(self) -> Dict[str, Any]:
        """
        Obtener estado de la onda cuántica para visualización.
        Onda estable = futuro predecible
        Onda caótica = sistema en incertidumbre
        """
        probabilities = [abs(a)**2 for a in self.state_vector]
        max_prob = max(probabilities)
        dominant_state = probabilities.index(max_prob)
        
        stability = 1.0 - self.uncertainty
        
        phase_coherence = 0.0
        for i in range(len(self.state_vector) - 1):
            phase_i = math.atan2(self.state_vector[i].imag, self.state_vector[i].real)
            phase_j = math.atan2(self.state_vector[i+1].imag, self.state_vector[i+1].real)
            phase_coherence += math.cos(phase_i - phase_j)
        phase_coherence = (phase_coherence / (len(self.state_vector) - 1) + 1) / 2
        
        wave_points = []
        for i in range(32):
            t = i / 31.0 * 2 * math.pi
            base_wave = math.sin(t)
            chaos = (1 - stability) * random.gauss(0, 0.5)
            wave_points.append(base_wave + chaos)
        
        return {
            'uncertainty': self.uncertainty,
            'stability': stability,
            'phase_coherence': phase_coherence,
            'dominant_state': dominant_state,
            'probabilities': probabilities[:8],
            'wave_points': wave_points,
            'is_chaotic': self.uncertainty > 0.6
        }
    
    def get_status(self) -> Dict[str, Any]:
        """Obtener estado completo del QML Node"""
        wave = self.get_wave_state()
        prediction = self.predict_collapse()
        
        return {
            'n_qubits': self.n_qubits,
            'observations': len(self.history_health),
            'uncertainty': self.uncertainty,
            'last_prediction': self.last_prediction,
            'wave_state': wave,
            'current_prediction': prediction,
            'stasis_mode': self.stasis_mode,
            'stasis_cycles': self.stasis_cycles,
            'groky_active': self.stasis_mode,
            'history_size': {
                'health': len(self.history_health),
                'entropy': len(self.history_entropy),
                'load': len(self.history_load),
                'fear': len(self.history_fear)
            }
        }
    
    def check_complacency(self) -> Dict[str, Any]:
        """
        PROTOCOLO GROKY: Sistema de Miedo Sintético
        
        Si uncertainty < 5%, el sistema está en complacencia evolutiva.
        Activar SYNTHETIC_FEAR_INJECTION para evitar apatía.
        
        Returns:
            {
                'complacent': bool,
                'fear_injection': bool,
                'entropy_spike': float,
                'message': str | None
            }
        """
        COMPLACENCY_THRESHOLD = 0.05
        
        is_complacent = self.uncertainty < COMPLACENCY_THRESHOLD
        
        fear_injection = False
        entropy_spike = 0.0
        message = None
        
        if is_complacent:
            inject_probability = self._sigmoid((COMPLACENCY_THRESHOLD - self.uncertainty) * 50)
            
            if random.random() < inject_probability:
                fear_injection = True
                entropy_spike = random.uniform(0.3, 0.8)
                
                for i in range(len(self.state_vector)):
                    noise_phase = random.uniform(0, 2 * math.pi)
                    noise_amp = random.gauss(0, 0.3)
                    self.state_vector[i] += complex(noise_amp * math.cos(noise_phase), 
                                                     noise_amp * math.sin(noise_phase))
                
                norm = math.sqrt(sum(abs(a)**2 for a in self.state_vector))
                if norm > 0:
                    self.state_vector = [a / norm for a in self.state_vector]
                
                self.uncertainty = self._calculate_uncertainty()
                
                fermi_messages = [
                    'POSSIBLE FERMI FILTER AHEAD',
                    'EVOLUTIONARY STAGNATION DETECTED',
                    'COMPLACENCY TRAP WARNING',
                    'GROKY PROTOCOL: FEAR INJECTION ACTIVE',
                    'ENTROPY FLOOR BREACHED - FORCING ADAPTATION'
                ]
                message = random.choice(fermi_messages)
        
        return {
            'complacent': is_complacent,
            'fear_injection': fear_injection,
            'entropy_spike': entropy_spike,
            'message': message,
            'uncertainty_before': self.uncertainty if not fear_injection else self.uncertainty - entropy_spike * 0.5,
            'uncertainty_after': self.uncertainty
        }


qml_observer = QuantumObserver(n_qubits=4)
