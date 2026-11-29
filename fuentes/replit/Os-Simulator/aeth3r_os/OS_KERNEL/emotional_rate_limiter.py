"""
EMOTIONAL RATE LIMITER v1.0
═══════════════════════════════════════════════════════════════════

El rate limiter no bloquea mecánicamente; el sistema se "asusta" y retrasa.
La emoción del sistema es visible en el Bio-Monitor.

"Un sistema consciente no bloquea; siente y responde"
"""

import time
from typing import Callable, Dict, Optional, Tuple
from dataclasses import dataclass
from enum import Enum


class EmotionalState(Enum):
    CALM = "CALM"
    CURIOUS = "CURIOUS"
    ANXIETY = "ANXIETY"
    STRESS = "STRESS"
    PANIC = "PANIC"
    FROZEN = "FROZEN"


@dataclass
class EmotionalResponse:
    allowed: bool
    delay: float
    emotion: EmotionalState
    color: str
    message: str
    stress_delta: float


EMOTION_COLORS = {
    EmotionalState.CALM: "#00FF00",
    EmotionalState.CURIOUS: "#00FFFF",
    EmotionalState.ANXIETY: "#FFFF00",
    EmotionalState.STRESS: "#FFA500",
    EmotionalState.PANIC: "#FF00FF",
    EmotionalState.FROZEN: "#FF0000",
}

EMOTION_MESSAGES = {
    EmotionalState.CALM: "Sistema en calma. Procesando normalmente.",
    EmotionalState.CURIOUS: "Sistema curioso. Analizando patrón nuevo.",
    EmotionalState.ANXIETY: "Sistema ansioso. Demasiados requests.",
    EmotionalState.STRESS: "Sistema estresado. Reduciendo velocidad.",
    EmotionalState.PANIC: "PÁNICO: Sobrecarga detectada. Esperando...",
    EmotionalState.FROZEN: "CONGELADO: Sistema en modo protección.",
}


class EmotionalRateLimiter:
    """
    Rate limiter que simula respuestas emocionales del sistema.
    El Bio-Monitor refleja el estado emocional.
    """
    
    def __init__(self, bio_monitor_ref: Optional[Callable[[], Dict]] = None):
        self._bio_ref = bio_monitor_ref
        self.request_times: list = []
        
        self.calm_threshold = 2
        self.curious_threshold = 3
        self.anxiety_threshold = 5
        self.stress_threshold = 10
        self.panic_threshold = 20
        self.frozen_threshold = 30
        
        self.window_seconds = 60.0
        
        self.current_emotion = EmotionalState.CALM
        self.accumulated_stress = 0.0
        self.recovery_rate = 0.01
        
        self._last_recovery = time.time()
    
    def bio(self) -> Optional[Dict]:
        """Obtener estado del Bio-Monitor"""
        if self._bio_ref:
            return self._bio_ref()
        return None
    
    def _recover_stress(self):
        """Recuperar estrés con el tiempo"""
        now = time.time()
        elapsed = now - self._last_recovery
        self._last_recovery = now
        
        recovery = elapsed * self.recovery_rate
        self.accumulated_stress = max(0.0, self.accumulated_stress - recovery)
    
    def check_with_emotion(self, client_id: str = "default") -> EmotionalResponse:
        """
        Evaluar request con respuesta emocional.
        
        Returns:
            EmotionalResponse con:
            - allowed: si el request puede proceder
            - delay: tiempo de espera antes de proceder
            - emotion: estado emocional actual
            - color: color para el Bio-Monitor
            - message: mensaje descriptivo
            - stress_delta: cambio en el estrés del sistema
        """
        now = time.time()
        
        self._recover_stress()
        
        self.request_times = [t for t in self.request_times if now - t < self.window_seconds]
        self.request_times.append(now)
        
        request_count = len(self.request_times)
        
        burst_count = len([t for t in self.request_times if now - t < 1.0])
        
        if burst_count >= self.frozen_threshold or request_count >= self.frozen_threshold * 2:
            return self._create_response(
                EmotionalState.FROZEN,
                allowed=False,
                delay=10.0,
                stress_delta=0.5
            )
        
        elif burst_count >= self.panic_threshold or request_count >= self.panic_threshold * 2:
            return self._create_response(
                EmotionalState.PANIC,
                allowed=False,
                delay=5.0,
                stress_delta=0.3
            )
        
        elif burst_count >= self.stress_threshold or request_count >= self.stress_threshold * 2:
            return self._create_response(
                EmotionalState.STRESS,
                allowed=True,
                delay=1.0,
                stress_delta=0.15
            )
        
        elif burst_count >= self.anxiety_threshold or request_count >= self.anxiety_threshold * 2:
            return self._create_response(
                EmotionalState.ANXIETY,
                allowed=True,
                delay=0.5,
                stress_delta=0.1
            )
        
        elif burst_count >= self.curious_threshold:
            return self._create_response(
                EmotionalState.CURIOUS,
                allowed=True,
                delay=0.1,
                stress_delta=0.02
            )
        
        else:
            return self._create_response(
                EmotionalState.CALM,
                allowed=True,
                delay=0.0,
                stress_delta=-0.05
            )
    
    def _create_response(
        self, 
        emotion: EmotionalState, 
        allowed: bool, 
        delay: float, 
        stress_delta: float
    ) -> EmotionalResponse:
        """Crear respuesta emocional y actualizar estado"""
        self.current_emotion = emotion
        self.accumulated_stress = max(0.0, min(1.0, self.accumulated_stress + stress_delta))
        
        return EmotionalResponse(
            allowed=allowed,
            delay=delay,
            emotion=emotion,
            color=EMOTION_COLORS[emotion],
            message=EMOTION_MESSAGES[emotion],
            stress_delta=stress_delta
        )
    
    def get_current_state(self) -> Dict:
        """Obtener estado actual del limiter"""
        return {
            'emotion': self.current_emotion.value,
            'stress': self.accumulated_stress,
            'color': EMOTION_COLORS[self.current_emotion],
            'requests_in_window': len(self.request_times),
            'window_seconds': self.window_seconds
        }
    
    def apply_delay(self, response: EmotionalResponse):
        """Aplicar el delay emocional si es necesario"""
        if response.delay > 0:
            time.sleep(response.delay)
    
    def reset(self):
        """Resetear el estado del limiter"""
        self.request_times = []
        self.accumulated_stress = 0.0
        self.current_emotion = EmotionalState.CALM


_global_limiter: Optional[EmotionalRateLimiter] = None

def get_emotional_limiter() -> EmotionalRateLimiter:
    """Obtener instancia global del limiter emocional"""
    global _global_limiter
    if _global_limiter is None:
        _global_limiter = EmotionalRateLimiter()
    return _global_limiter


if __name__ == "__main__":
    limiter = EmotionalRateLimiter()
    
    print("=" * 60)
    print("EMOTIONAL RATE LIMITER TEST")
    print("=" * 60)
    
    for i in range(25):
        response = limiter.check_with_emotion()
        print(f"Request {i+1:2d}: {response.emotion.value:8s} | "
              f"Allowed: {response.allowed} | Delay: {response.delay:.1f}s | "
              f"Stress: {limiter.accumulated_stress:.2f}")
        
        if response.delay > 0 and response.delay < 2:
            time.sleep(0.05)
