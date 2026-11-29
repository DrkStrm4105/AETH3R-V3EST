# Æth3R-Lang v2.1 - Cerebelo QML
# Predicción basada en historial de resonancia
# -*- coding: utf-8 -*-

from datetime import datetime
import math

class ResonanceQML:
    """
    Motor de Aprendizaje Cuántico (QML) - Predicción por Resonancia
    
    Predice el estado futuro del sistema basándose en:
    - Historial de resonancias
    - Entropía acumulada
    - Patrones de estados
    """
    
    def __init__(self, memory_limit=100):
        self.memory = []
        self.memory_limit = memory_limit
        self.entropy_history = []
        self.state_patterns = {}
        
    def record_emotion(self, state, resonance, entropy=0.0):
        """
        Registrar evento emocional en memoria.
        
        Args:
            state: Estado ontológico actual
            resonance: Valor de resonancia (-1.0 a 1.0)
            entropy: Nivel de entropía actual
        """
        event = {
            't': datetime.now().isoformat(),
            's': state,
            'r': resonance,
            'e': entropy
        }
        
        self.memory.append(event)
        self.entropy_history.append(entropy)
        
        # Actualizar patrones de estados
        if state not in self.state_patterns:
            self.state_patterns[state] = {'count': 0, 'resonance_sum': 0.0}
        self.state_patterns[state]['count'] += 1
        self.state_patterns[state]['resonance_sum'] += resonance
        
        # Limitar memoria
        if len(self.memory) > self.memory_limit:
            self.memory = self.memory[-self.memory_limit:]
            self.entropy_history = self.entropy_history[-self.memory_limit:]
    
    def _calculate_recent_entropy(self, window=10):
        """Calcular entropía promedio reciente"""
        if not self.entropy_history:
            return 0.0
        
        recent = self.entropy_history[-window:]
        return sum(recent) / len(recent)
    
    def _calculate_resonance_trend(self, window=10):
        """
        Calcular tendencia de resonancia.
        Retorna: valor positivo = mejorando, negativo = empeorando
        """
        if len(self.memory) < 2:
            return 0.0
        
        recent = self.memory[-window:]
        if len(recent) < 2:
            return 0.0
        
        # Calcular pendiente de resonancia
        first_half = recent[:len(recent)//2]
        second_half = recent[len(recent)//2:]
        
        avg_first = sum(e['r'] for e in first_half) / len(first_half) if first_half else 0
        avg_second = sum(e['r'] for e in second_half) / len(second_half) if second_half else 0
        
        return avg_second - avg_first
    
    def _get_dominant_state(self):
        """Obtener el estado dominante del historial"""
        if not self.state_patterns:
            return 'Ø'
        
        return max(self.state_patterns.keys(), 
                   key=lambda s: self.state_patterns[s]['count'])
    
    def predict_t_plus(self, steps=10):
        """
        Predecir resonancia futura basada en historial.
        
        La predicción depende de:
        1. Entropía reciente (alta = baja predicción)
        2. Tendencia de resonancia
        3. Volatilidad del sistema
        
        Args:
            steps: Pasos en el futuro a predecir
            
        Returns:
            float: Predicción de resonancia (0.0 a 1.0)
        """
        # Base de optimismo cuántico
        base_prediction = 0.75
        
        if not self.memory:
            return base_prediction
        
        # 1. Factor de entropía (alta entropía = menor predicción)
        recent_entropy = self._calculate_recent_entropy()
        entropy_factor = 1.0 / (1.0 + recent_entropy)  # 0.5 a 1.0
        
        # 2. Factor de tendencia
        trend = self._calculate_resonance_trend()
        trend_factor = 0.5 + (trend * 0.5)  # 0.0 a 1.0
        trend_factor = max(0.0, min(1.0, trend_factor))
        
        # 3. Factor de volatilidad (varianza de resonancia)
        if len(self.memory) > 2:
            resonances = [e['r'] for e in self.memory[-20:]]
            avg_r = sum(resonances) / len(resonances)
            variance = sum((r - avg_r) ** 2 for r in resonances) / len(resonances)
            volatility_factor = 1.0 / (1.0 + math.sqrt(variance))
        else:
            volatility_factor = 1.0
        
        # 4. Factor de tiempo (predicciones lejanas son menos precisas)
        time_decay = math.exp(-steps * 0.05)  # Decaimiento exponencial
        
        # Combinar factores
        prediction = base_prediction * entropy_factor * trend_factor * volatility_factor * time_decay
        
        # Añadir influencia del estado dominante
        dominant = self._get_dominant_state()
        if dominant in ['+1', '+2']:
            prediction *= 1.1
        elif dominant in ['-1', '-2']:
            prediction *= 0.9
        
        # Limitar al rango válido
        return max(0.0, min(1.0, prediction))
    
    def predict_next_state(self):
        """
        Predecir el próximo estado ontológico más probable.
        
        Returns:
            tuple: (estado_predicho, confianza)
        """
        if not self.state_patterns:
            return ('Ø', 0.5)
        
        # Encontrar estado más frecuente
        total = sum(p['count'] for p in self.state_patterns.values())
        if total == 0:
            return ('Ø', 0.5)
        
        dominant = self._get_dominant_state()
        confidence = self.state_patterns[dominant]['count'] / total
        
        return (dominant, confidence)
    
    def get_system_health(self):
        """
        Evaluar salud del sistema basada en patrones.
        
        Returns:
            dict: Métricas de salud
        """
        if not self.memory:
            return {
                'health': 1.0,
                'entropy_trend': 'stable',
                'resonance_trend': 'stable',
                'dominant_state': 'Ø',
                'prediction': 0.75
            }
        
        entropy = self._calculate_recent_entropy()
        trend = self._calculate_resonance_trend()
        prediction = self.predict_t_plus()
        
        # Calcular salud general
        health = (1.0 - entropy) * 0.4 + (trend + 1) * 0.3 + prediction * 0.3
        health = max(0.0, min(1.0, health))
        
        return {
            'health': health,
            'entropy_trend': 'rising' if entropy > 0.5 else 'stable' if entropy > 0.2 else 'low',
            'resonance_trend': 'improving' if trend > 0.1 else 'declining' if trend < -0.1 else 'stable',
            'dominant_state': self._get_dominant_state(),
            'prediction': prediction,
            'memory_size': len(self.memory)
        }
    
    def clear_memory(self):
        """Limpiar memoria del sistema"""
        self.memory = []
        self.entropy_history = []
        self.state_patterns = {}
