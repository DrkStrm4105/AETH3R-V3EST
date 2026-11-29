"""
MPQCController — Model Predictive "Quantum-inspired" Control (SIMULATED)
=========================================================================

ATENCIÓN — afirmaciones honestas:
- ESTO NO ES COMPUTACIÓN CUÁNTICA REAL.
- No requiere ni usa qiskit, hardware cuántico, ni Hamiltonianos físicos.
- Es un controlador predictivo CLÁSICO inspirado en la estructura de
  Model Predictive Control (MPC). El prefijo "MPQC" es nominal; el sufijo
  '_simulated_classical' aparece en todas las respuestas para que ningún
  consumidor pueda confundirlo con cuántica genuina.

Diseño:
- state ∈ R^d (vector real)
- control ∈ R^m (vector real)
- dinámica interna: state_{t+1} = A · state_t + B · control_t (matrices aprendidas con seed)
- predict_next_state(state, control) → next_state (lineal, determinístico)
- optimize_control(target, horizon) → secuencia de controles que minimiza
  ||state_H - target||² mediante búsqueda greedy con seed fija
- apply_control_simulated(state, control) → (next_state, cost_step)

Integración: el sistema lo expone como RECOMENDACIÓN para Hermes (no autoridad).
Determinístico: misma seed + mismo input → misma salida.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, asdict
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class MPQCState:
    state: List[float]
    step: int = 0
    history_cost: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def _matmul_vec(matrix: List[List[float]], vec: List[float]) -> List[float]:
    """matrix (m x n) · vec (n) → (m). No usa numpy para mantener cero-deps."""
    m = len(matrix)
    n = len(vec)
    return [sum(matrix[i][j] * vec[j] for j in range(n)) for i in range(m)]


def _vec_add(a: List[float], b: List[float]) -> List[float]:
    return [x + y for x, y in zip(a, b)]


def _vec_sub(a: List[float], b: List[float]) -> List[float]:
    return [x - y for x, y in zip(a, b)]


def _vec_norm2(a: List[float]) -> float:
    return sum(x * x for x in a)


class MPQCController:
    """
    Controlador predictivo simulado clásico.

    Parámetros:
    - state_dim: dimensión del vector de estado
    - control_dim: dimensión del vector de control
    - seed: semilla para inicialización reproducible de matrices A y B
    - control_bounds: (low, high) para clip de cada componente del control
    """

    MODE = "simulated_classical"

    def __init__(
        self,
        state_dim: int = 4,
        control_dim: int = 2,
        seed: int = 42,
        control_bounds: Tuple[float, float] = (-1.0, 1.0),
    ):
        if state_dim <= 0 or control_dim <= 0:
            raise ValueError("state_dim and control_dim must be > 0")
        self.state_dim = state_dim
        self.control_dim = control_dim
        self.seed = seed
        self.control_bounds = control_bounds
        self._rng = random.Random(seed)
        # A y B se generan determinísticamente desde seed
        self.A = self._init_A()
        self.B = self._init_B()

    def _init_A(self) -> List[List[float]]:
        """A: matriz state_dim x state_dim cercana a identidad + ruido pequeño."""
        return [
            [
                (1.0 if i == j else 0.0) + self._rng.uniform(-0.1, 0.1)
                for j in range(self.state_dim)
            ]
            for i in range(self.state_dim)
        ]

    def _init_B(self) -> List[List[float]]:
        """B: matriz state_dim x control_dim con valores en [-0.5, 0.5]."""
        return [
            [self._rng.uniform(-0.5, 0.5) for _ in range(self.control_dim)]
            for _ in range(self.state_dim)
        ]

    def _clip_control(self, control: List[float]) -> List[float]:
        lo, hi = self.control_bounds
        return [max(lo, min(hi, c)) for c in control]

    def predict_next_state(self, state: List[float], control: List[float]) -> List[float]:
        """state_{t+1} = A·state + B·control. Determinístico."""
        if len(state) != self.state_dim:
            raise ValueError(f"state must have dim {self.state_dim}, got {len(state)}")
        if len(control) != self.control_dim:
            raise ValueError(f"control must have dim {self.control_dim}, got {len(control)}")
        control = self._clip_control(control)
        return _vec_add(_matmul_vec(self.A, state), _matmul_vec(self.B, control))

    def apply_control_simulated(
        self,
        state: List[float],
        control: List[float],
        target: Optional[List[float]] = None,
    ) -> Dict[str, Any]:
        """Avanza un paso simulado y devuelve next_state + cost (distancia² al target si existe)."""
        next_state = self.predict_next_state(state, control)
        cost = 0.0
        if target is not None:
            if len(target) != self.state_dim:
                raise ValueError(f"target must have dim {self.state_dim}")
            cost = _vec_norm2(_vec_sub(next_state, target))
        return {
            "next_state": next_state,
            "cost": cost,
            "mode": self.MODE,
        }

    def optimize_control(
        self,
        state: List[float],
        target: List[float],
        horizon: int = 5,
        candidates_per_step: int = 16,
    ) -> Dict[str, Any]:
        """
        Búsqueda greedy con seed fija: en cada paso prueba `candidates_per_step`
        controles aleatorios determinísticos y elige el que minimiza la distancia
        al target. Devuelve la secuencia de controles + trayectoria + costo final.

        Determinístico: mismo (state, target, horizon, seed) → misma secuencia.
        """
        if horizon <= 0:
            raise ValueError("horizon must be > 0")
        if len(state) != self.state_dim:
            raise ValueError(f"state must have dim {self.state_dim}")
        if len(target) != self.state_dim:
            raise ValueError(f"target must have dim {self.state_dim}")

        # RNG dedicado para reproducibilidad (no toca self._rng global)
        rng = random.Random((self.seed * 1000003) ^ horizon ^ candidates_per_step)
        lo, hi = self.control_bounds

        cur_state = list(state)
        controls: List[List[float]] = []
        trajectory: List[List[float]] = [cur_state]
        warnings: List[str] = []

        for _ in range(horizon):
            best_ctrl: Optional[List[float]] = None
            best_next: Optional[List[float]] = None
            best_cost = math.inf
            for _ in range(candidates_per_step):
                cand = [rng.uniform(lo, hi) for _ in range(self.control_dim)]
                nxt = self.predict_next_state(cur_state, cand)
                c = _vec_norm2(_vec_sub(nxt, target))
                if c < best_cost:
                    best_cost = c
                    best_ctrl = cand
                    best_next = nxt
            assert best_ctrl is not None and best_next is not None
            controls.append(best_ctrl)
            trajectory.append(best_next)
            cur_state = best_next

        final_cost = _vec_norm2(_vec_sub(cur_state, target))
        if final_cost > _vec_norm2(_vec_sub(state, target)):
            warnings.append("optimize_control did not reduce distance to target — increase horizon or candidates")

        return {
            "controls": controls,
            "trajectory": trajectory,
            "final_state": cur_state,
            "final_cost": final_cost,
            "horizon": horizon,
            "mode": self.MODE,
            "warnings": warnings,
        }

    def to_dict(self) -> Dict[str, Any]:
        return {
            "state_dim": self.state_dim,
            "control_dim": self.control_dim,
            "seed": self.seed,
            "control_bounds": list(self.control_bounds),
            "mode": self.MODE,
        }


# Cache keyed por (state_dim, control_dim, seed) — NO singleton global.
# Esto evita el bug de dim mismatch cuando llamadas posteriores piden otras
# dimensiones que la primera. Cada combinación tiene su propio controller
# determinístico y reusable.
import threading as _threading

_MPQC_CACHE: Dict[Tuple[int, int, int], MPQCController] = {}
_MPQC_CACHE_LOCK = _threading.Lock()


def get_mpqc(state_dim: int = 4, control_dim: int = 2, seed: int = 42) -> MPQCController:
    """
    Devuelve un MPQCController para la combinación (state_dim, control_dim, seed).
    Thread-safe: cache con lock para creación lazy. Cada combinación es independiente,
    así diferentes endpoints pueden pedir distintas dimensiones sin colisión.
    """
    key = (state_dim, control_dim, seed)
    ctl = _MPQC_CACHE.get(key)
    if ctl is not None:
        return ctl
    with _MPQC_CACHE_LOCK:
        ctl = _MPQC_CACHE.get(key)
        if ctl is None:
            ctl = MPQCController(state_dim=state_dim, control_dim=control_dim, seed=seed)
            _MPQC_CACHE[key] = ctl
        return ctl


def reset_mpqc() -> None:
    """Solo para tests."""
    with _MPQC_CACHE_LOCK:
        _MPQC_CACHE.clear()
