"""
Aeth3rContext - Contexto del Sistema Æth3R-OS
Almacena el estado actual del sistema ontológico
"""
import time

class Hippocampus:
    """Memoria de largo plazo del sistema"""
    def __init__(self):
        self.memories = []
        self.snapshots = []
        
    def store(self, event):
        self.memories.append(event)
        if len(self.memories) > 1000:
            self.memories = self.memories[-1000:]
            
    def recall(self, n=10):
        return self.memories[-n:] if self.memories else []
    
    def get_stats(self):
        return {
            'total_memories': len(self.memories),
            'snapshots': len(self.snapshots)
        }

class Aeth3rContext:
    """Contexto principal del sistema Æth3R"""
    
    def __init__(self):
        self.state = 'Ø'
        self.health = 1.0
        self.resonance = 0.0
        self.entropy = 0.0
        self.tick = 0
        self.events = []
        self.event_count = 0
        self.last_update = time.time()
        self.memory = {}
        self.hippocampus = Hippocampus()
        
        # Estado emocional para compatibilidad con boot.py
        self.pain_cycles = 0
        self.silence_weight = 0.0
        self.avg_resonance = 0.0
        
    def update(self, resonance_val=None, expression=None, **kwargs):
        """Actualizar el contexto"""
        if resonance_val is not None:
            self.resonance = resonance_val
            # Actualizar promedio
            self.avg_resonance = (self.avg_resonance * self.event_count + resonance_val) / (self.event_count + 1)
            
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
                
        self.last_update = time.time()
        self.event_count += 1
        
        event = {
            'tick': self.tick,
            'state': self.state,
            'resonance': self.resonance,
            'expression': expression,
            'time': self.last_update
        }
        self.events.append(event)
        self.hippocampus.store(event)
        
        if len(self.events) > 100:
            self.events = self.events[-100:]
    
    def get_summary(self):
        """Obtener resumen del contexto (compatible con boot.py)"""
        return {
            'state': self.state,
            'health': self.health,
            'resonance': self.resonance,
            'entropy': self.entropy,
            'tick': self.tick,
            'event_count': self.event_count,
            'last_update': self.last_update,
            'emotional_state': {
                'entropy': self.entropy,
                'avg_resonance': self.avg_resonance,
                'pain_cycles': self.pain_cycles,
                'silence_weight': self.silence_weight
            }
        }
    
    def recall(self, n=10):
        """Recordar los últimos n eventos"""
        return self.events[-n:] if self.events else []
    
    def save_state(self):
        """Guardar estado actual (placeholder)"""
        pass
