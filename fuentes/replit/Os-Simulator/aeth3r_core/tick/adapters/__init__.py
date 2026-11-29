"""
aeth3r_core.tick.adapters — adapters concretos para los 11 ticks reales
========================================================================

Cada adapter envuelve un tick existente del sistema y lo expone bajo el
contrato `TickSource` (ver `aeth3r_core/tick/protocol.py`).

**Cero cambios** en los módulos envueltos. Cero cambios en endpoints.
Los adapters son una CAPA encima.

Sub-fases de C1.1:

- **C1.1-A**: adapters deterministas puros.
  - `WalletTickAdapter`  → envuelve `aeth3r_core.fractal_wallet.FractalWallet.tick()`
  - `CrystalTickAdapter` → envuelve `aeth3r_core.time_crystal.TimeCrystalEngine.tick()`

- **C1.1-B**: ticks con fase explícita pero estado más complejo.
  - **Paso 1**: `VortexTickAdapter` → envuelve
    `server.ssb_hermes_orchestrator.VortexOrchestrator.advance_tick()`.
    Plantilla para ticks NO deterministas con fase enum.
  - **Paso 2 (esta entrega)**: `NexusTickAdapter` → envuelve
    `server.nexus_temporal.TemporalNexus.execute_tick(compassion_factor)`.
    Primer adapter donde Física ↔ Economía ↔ Salud queda explícita en
    `measurement`. Redistribuye energía a 4 órganos cuánticos y emite
    1 TimeCrystal por tick.
  - **Paso 3 (esta entrega)**: `HeartbeatTickAdapter` → envuelve
    `server.master_integration.MasterIntegration.execute_heartbeat()`.
    **Meta-tick**: pulsa 10 sub-órganos en cascada. Declara
    `meta_tick = True` como atributo (extensión informal del Protocol;
    se formaliza en C2). NO es scheduler todavía.

- **C1.1-C**: anomalías (`kronos` GET-mutador, `trinity-fuga` shape
  anidado, `reloj`, satélites).
"""

from aeth3r_core.tick.adapters.wallet import WalletTickAdapter
from aeth3r_core.tick.adapters.crystal import CrystalTickAdapter
from aeth3r_core.tick.adapters.vortex import VortexTickAdapter
from aeth3r_core.tick.adapters.nexus import NexusTickAdapter
from aeth3r_core.tick.adapters.heartbeat import HeartbeatTickAdapter
from aeth3r_core.tick.adapters.kronos import KronosTickAdapter
from aeth3r_core.tick.adapters.reloj import RelojTickAdapter
from aeth3r_core.tick.adapters.trinity_fuga import TrinityFugaTickAdapter
from aeth3r_core.tick.adapters.modules_heartbeat import (
    ModulesHeartbeatTickAdapter,
)
from aeth3r_core.tick.adapters.symbiosis import (
    SymbiosisPulseTickAdapter,
)
from aeth3r_core.tick.adapters.omega import (
    OmegaHeartbeatTickAdapter,
)
from aeth3r_core.tick.adapters.self_network import (
    SelfNetworkTickAdapter,
)

__all__ = [
    "WalletTickAdapter",
    "CrystalTickAdapter",
    "VortexTickAdapter",
    "NexusTickAdapter",
    "HeartbeatTickAdapter",
    "KronosTickAdapter",
    "RelojTickAdapter",
    "TrinityFugaTickAdapter",
    "ModulesHeartbeatTickAdapter",
    "SymbiosisPulseTickAdapter",
    "OmegaHeartbeatTickAdapter",
    "SelfNetworkTickAdapter",
]
