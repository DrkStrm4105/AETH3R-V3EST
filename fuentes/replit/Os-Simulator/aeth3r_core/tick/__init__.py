"""
aeth3r_core.tick — Unified Tick Protocol (Fase C1.0)
======================================================

Implementación del contrato común mínimo para fuentes de tick (`TickSource`),
contexto inmutable (`TickContext`) y resultado canónico (`TickResult`).

Spec: docs/UNIFIED_TICK_SPEC.md (Fase C0).

Esta es la fase **C1.0**: solo el protocolo y sus dataclasses frozen.
Los adapters por cada uno de los 11 ticks reales del sistema se añaden en
**C1.1** (`aeth3r_core/tick/adapters/`). Endpoints existentes NO se tocan
hasta C2.

Importación pública:

    from aeth3r_core.tick import TickSource, TickContext, TickResult
"""

from aeth3r_core.tick.protocol import (
    TickSource,
    TickContext,
    TickResult,
)

__all__ = [
    "TickSource",
    "TickContext",
    "TickResult",
]
