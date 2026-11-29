# Æth3R-Lang v2.1 - Motor Ontológico Completo
# Operadores: & | : ^ / ⊗ ⊢
# -*- coding: utf-8 -*-

import random

class TriviticEngine:
    STATES = {
        '+1': {'val': 1.0, 'type': 'expansion', 'name': 'Luz/Acción'},
        '-1': {'val': -1.0, 'type': 'contraction', 'name': 'Sombra/Reflexión'},
        '0.': {'val': 0.0, 'type': 'zero_potential', 'name': 'Incipiente'},
        'Ø': {'val': 0.0, 'type': 'zero_dense', 'name': 'Centro Absoluto'},
        '.0': {'val': 0.0, 'type': 'zero_memory', 'name': 'Eco Final'},
        '+2': {'val': 1.0, 'type': 'meta_expansion', 'meta': True, 'name': 'Renacimiento'},
        '-2': {'val': -1.0, 'type': 'meta_contraction', 'meta': True, 'name': 'Disolución'},
        '⊗': {'val': 0.0, 'type': 'conflict', 'name': 'Paradoja'}
    }
    
    def __init__(self):
        self.current_state = 'Ø'
        self.resonance = 0.58
        self.entropy_pool = 0.0
        
    def operate(self, operator, state1, state2=None):
        """Ejecutar operación ontológica entre estados"""
        if operator == '&': return self._intersect(state1, state2)
        if operator == '|': return self._cooperate(state1, state2)
        if operator == ':': return self._transform(state1)
        if operator == '^': return self._xor_superposition(state1, state2)
        if operator == '/': return self._divide_entropy(state1, state2)
        if operator == '⊗': return self._paradox(state1, state2)
        if operator == '⊢': return self._deduce(state1, state2)
        return 'Ø'
    
    def _get_val(self, state):
        """Obtener valor numérico de un estado"""
        return self.STATES.get(state, {}).get('val', 0)
    
    def _intersect(self, s1, s2):
        """& (AND) - Intersección: Lo que ambos comparten"""
        v1, v2 = self._get_val(s1), self._get_val(s2)
        if v1 > 0 and v2 > 0: return '+1'
        if v1 < 0 and v2 < 0: return '-1'
        return '.0'  # Equilibrio por aniquilación

    def _cooperate(self, s1, s2):
        """| (OR) - Cooperación: Suma de fuerzas"""
        v1, v2 = self._get_val(s1), self._get_val(s2)
        if v1 > 0 and v2 > 0: return '+2'  # Meta-expansión
        if v1 < 0 and v2 < 0: return '-2'  # Meta-contracción
        if v1 == 0 or v2 == 0: return s1 if v1 != 0 else s2
        return 'Ø'  # Fuerzas opuestas = centro

    def _transform(self, state):
        """
        : (Colapso) - Transformación/Colapso al Centro
        Todo lo activo colapsa a Ø, lo pasivo renace
        """
        if state in ['+1', '+2']: return 'Ø'
        if state in ['-1', '-2']: return '.0'
        if state == '.0': return '0.'  # Memoria se vuelve potencial
        if state == '0.': return '+1'  # Potencial se activa
        return '+1'  # Ø renace

    def _xor_superposition(self, s1, s2):
        """
        ^ (XOR Ternario) - Superposición Cuántica
        Diferencia exclusiva: uno u otro, nunca ambos
        Genera estado de superposición si son opuestos
        """
        v1, v2 = self._get_val(s1), self._get_val(s2)
        
        # Mismo signo = colapso al neutro
        if (v1 > 0 and v2 > 0) or (v1 < 0 and v2 < 0):
            return '0.'  # Potencial puro
        
        # Signos opuestos = superposición (resultado probabilístico)
        if v1 * v2 < 0:
            # Estado de superposición: colapsa a uno de los estados
            # Pero para mantener determinismo, usamos Ø
            return 'Ø'  # Centro absoluto (superposición estable)
        
        # Uno es cero = el otro domina
        if v1 == 0: return s2
        if v2 == 0: return s1
        
        return '0.'

    def _divide_entropy(self, s1, s2):
        """
        / (División de Entropía) - Fragmentación
        Divide la energía del primer estado por el segundo
        Genera entropía como subproducto
        """
        v1, v2 = self._get_val(s1), self._get_val(s2)
        
        # División por cero = paradoja
        if v2 == 0:
            self.entropy_pool += 0.5  # Genera entropía
            return '⊗'  # Paradoja
        
        # División normal
        result = v1 / v2 if v2 != 0 else 0
        
        # Generar entropía proporcional a la división
        self.entropy_pool += abs(result) * 0.1
        
        # Mapear resultado a estado
        if result > 0.5: return '+1'
        if result < -0.5: return '-1'
        if result == 1.0: return 'Ø'  # Unidad = equilibrio
        if result == -1.0: return '.0'  # Anti-unidad = memoria
        return '0.'  # Fracción = potencial

    def _paradox(self, s1, s2):
        """
        ⊗ (Paradoja/Conflicto) - Estados Incompatibles
        Cuando dos realidades no pueden coexistir
        Genera máxima entropía y colapsa a estado indeterminado
        """
        v1, v2 = self._get_val(s1), self._get_val(s2)
        
        # Cualquier conflicto genera entropía
        self.entropy_pool += 1.0
        
        # Estados idénticos en conflicto = aniquilación
        if s1 == s2:
            return '.0'  # Auto-conflicto = eco
        
        # Estados opuestos = paradoja estable
        if v1 * v2 < 0:
            # La paradoja produce un meta-estado
            if abs(v1) > abs(v2): return '+2' if v1 > 0 else '-2'
            return '-2' if v2 < 0 else '+2'
        
        # Un estado cero + activo = absorción
        if v1 == 0 or v2 == 0:
            return '⊗'  # La paradoja persiste
        
        return 'Ø'  # Resolución al centro

    def _deduce(self, s1, s2):
        """
        ⊢ (Deducción) - Implicación lógica
        Si s1 entonces s2, sino inversión
        """
        v1, v2 = self._get_val(s1), self._get_val(s2)
        
        # Expansión implica continuidad
        if v1 > 0:
            return s2  # La premisa permite la conclusión
        
        # Contracción implica negación
        if v1 < 0:
            if v2 > 0: return '-1'
            if v2 < 0: return '+1'
            return 'Ø'
        
        # Neutralidad = potencial de la conclusión
        return '0.' if v2 == 0 else s2

    def get_resonance(self, state_vector):
        """Calcular resonancia basada en vector de estados"""
        if not state_vector:
            return 0.58  # Valor base
        
        total = sum(self._get_val(s) for s in state_vector)
        avg = total / len(state_vector)
        
        # Resonancia normalizada entre -1 y 1
        return max(-1.0, min(1.0, avg))
    
    def get_entropy(self):
        """Obtener entropía acumulada del pool"""
        return self.entropy_pool
    
    def drain_entropy(self, amount=None):
        """Drenar entropía del pool"""
        if amount is None:
            drained = self.entropy_pool
            self.entropy_pool = 0.0
            return drained
        else:
            drained = min(amount, self.entropy_pool)
            self.entropy_pool -= drained
            return drained
