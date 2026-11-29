"""
WalletTickAdapter — envuelve `FractalWallet.tick()` bajo `TickSource`.

Dimensión: `internal_value` (saldo y flujo de divisas internas).

NO modifica `aeth3r_core.fractal_wallet`. Solo envuelve.

Determinismo:
    El cambio de balances en `tick()` ES determinista (operaciones puras
    sobre `Decimal` con constantes fijas). La eventual transacción de
    spillover Klein incluye un `id` derivado de `time.time()`, pero eso
    NO afecta el delta de balances ni el `measurement`. Por eso:
        - `WalletTickAdapter.deterministic = True` (contrato del source)
        - `TickResult.deterministic = True` por invocación
        - el `id` no determinista de la txn vive en estado interno del
          wallet, NO en el `TickResult`.

dry_run:
    `FractalWallet.tick()` muta balances directamente (no tiene modo
    simulación). Por C1.1-A: si `ctx.dry_run=True`, el adapter NO
    invoca `tick()` y devuelve `TickResult` con
    `warnings=["dry_run_not_supported_yet"]` + `state_delta={}`.
    Honestidad sobre la limitación; ningún simulacro silencioso.
"""

from __future__ import annotations

import time
from decimal import Decimal
from typing import Any, Dict, Optional

from aeth3r_core.tick.protocol import TickContext, TickResult


_BALANCE_FIELDS = ("pulse", "air", "glow", "klein", "root", "link")


class WalletTickAdapter:
    """Adapter del wallet a la interfaz `TickSource`."""

    name: str = "wallet"
    dimension: str = "internal_value"
    deterministic: bool = True
    is_observer: bool = False

    def __init__(self, wallet: Any) -> None:
        """
        Args:
            wallet: instancia de `aeth3r_core.fractal_wallet.FractalWallet`.
                    No se valida tipo (acoplamiento débil para tests).
        """
        self._wallet = wallet

    def _snapshot_balances(self) -> Dict[str, float]:
        """Lectura de los 6 balances internos como floats."""
        bal = self._wallet.balance
        snap: Dict[str, float] = {}
        for field in _BALANCE_FIELDS:
            value = getattr(bal, field, None)
            if value is None:
                continue
            if isinstance(value, Decimal):
                snap[field] = float(value)
            else:
                snap[field] = float(value)
        return snap

    def tick(self, ctx: TickContext) -> TickResult:
        if ctx.dry_run:
            return TickResult(
                source=self.name,
                phase_before=None,
                phase_after=None,
                state_delta={},
                warnings=["dry_run_not_supported_yet"],
                duration_ms=0.0,
                deterministic=True,
                tick_id=ctx.tick_id,
                correlation_id=ctx.correlation_id,
                side_effects=[],
                measurement={},
            )

        before = self._snapshot_balances()
        klein_before = before.get("klein", 0.0)

        t0 = time.perf_counter()
        self._wallet.tick()
        duration_ms = (time.perf_counter() - t0) * 1000.0

        after = self._snapshot_balances()
        klein_after = after.get("klein", 0.0)

        state_delta: Dict[str, Any] = {}
        for field in _BALANCE_FIELDS:
            if field in before and field in after and before[field] != after[field]:
                state_delta[field] = {
                    "before": before[field],
                    "after": after[field],
                    "diff": after[field] - before[field],
                }

        side_effects = ["mutated: wallet.balance"]
        if klein_after != klein_before:
            side_effects.append("triggered: klein_spillover")

        return TickResult(
            source=self.name,
            phase_before=None,
            phase_after=None,
            state_delta=state_delta,
            warnings=[],
            errors=[],
            duration_ms=duration_ms,
            deterministic=True,
            tick_id=ctx.tick_id,
            correlation_id=ctx.correlation_id,
            side_effects=side_effects,
            measurement=after,
        )

    def current_phase(self) -> Optional[str]:
        """`wallet` no declara fase explícita (spec C0 §1.1)."""
        return None

    def supports_dry_run(self) -> bool:
        """C1.1-A: no soporta dry-run real. Devuelve warning explícito."""
        return False
