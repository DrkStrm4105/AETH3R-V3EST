"""
aeth3r_core.tick.registry — UnifiedTick C2.0
=============================================

Registro canónico de `TickSource`. Primer paso de la fase C2 (coordinación).

**Tesis arquitectónica:**

C1 unificó representación. C2 unifica coordinación. El registry es el
sustrato sobre el cual se construye todo lo demás (validator, scheduler,
causal trace, endpoint unificado).

**El registry NO es:**
- un scheduler (eso es C2.3),
- un validator (eso es C2.1),
- un master clock,
- un singleton mágico que se auto-popula.

**El registry SÍ es:**
- un mapa nombre → `TickSource`,
- una capa de búsqueda (`find_by`),
- un punto único de prevención de duplicados,
- explícitamente vacío hasta que el caller registre adapters.

**Restricciones de diseño (spec del usuario):**

1. Sin singleton global mágico oculto. Ofrecemos `default_registry()`
   como conveniencia, pero NO se auto-popula con los adapters de C1.
   La carga es responsabilidad explícita del caller (preserva
   soberanía local + evita imports pesados en módulos que solo quieren
   el Protocol).

2. Imports lazy. Este módulo importa SOLO de `aeth3r_core.tick.protocol`.
   Cero Flask, cero DB, cero sockets, cero adapters, cero numpy.
   Verificable en tests (`test_import_hygiene`).

3. Duplicate rejection. `register(source)` con un `source.name` ya
   registrado levanta `DuplicateSourceError` con el nombre del
   conflicto. NO sobreescribe silenciosamente.

4. Lazy registration. El registry empieza vacío y crece bajo demanda.
   No hay precarga automática.

**Decisiones cerradas (NO ambigüedad):**

- `register()` valida que el objeto cumpla el Protocol estructural
  (`isinstance(source, TickSource)` con `runtime_checkable`). Si no,
  levanta `InvalidSourceError`. Esto cierra el ataque accidental de
  registrar un objeto malformado y descubrirlo en runtime del scheduler.

- `get(name)` con nombre no registrado levanta `SourceNotFoundError`
  con la lista de nombres disponibles (forensic-honesty: el error
  debe ser auditable, no silencioso).

- `list_sources()` devuelve una **copia** de la lista, no una
  referencia interna. Mutaciones externas no afectan el registry.

- `find_by(...)` acepta cualquier combinación de filtros (`name`,
  `dimension`, `deterministic`, `is_observer`). `None` significa
  "no filtrar por este criterio". Devuelve lista (puede ser vacía).

**Lo que NO se decide aquí:**

- Política de concurrencia del registry (si se mutará desde múltiples
  threads). Por defecto es thread-safe vía `threading.RLock` para
  cubrir el caso obvio sin bloquear lectura intensiva. Política
  formal queda en C2.8 (`docs/TICK_CONCURRENCY_POLICY.md`).

- Ordenamiento de `list_sources()`. Hoy preserva orden de inserción
  (Python 3.7+ dict). Si el scheduler necesita orden distinto,
  ordena por su cuenta.

- Eventos de registro/desregistro. NO se emite a ningún bus. Si C2.3
  scheduler necesita observabilidad del registry, se añade ahí.
"""

from __future__ import annotations

import inspect
import threading
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from aeth3r_core.tick.protocol import TickContext, TickResult, TickSource


class RegistryError(Exception):
    """Base para errores del registry."""


class DuplicateSourceError(RegistryError):
    """Se intentó registrar un source con un name ya existente."""


class SourceNotFoundError(RegistryError):
    """Se pidió un source que no está registrado."""


class InvalidSourceError(RegistryError):
    """El objeto pasado a register() no cumple el Protocol TickSource."""


class TickRegistry:
    """Registro de `TickSource` thread-safe, sin singleton oculto.

    Uso típico:

        from aeth3r_core.tick.registry import TickRegistry
        from aeth3r_core.tick.adapters import WalletTickAdapter

        reg = TickRegistry()
        reg.register(WalletTickAdapter(wallet))
        reg.get("wallet").tick(ctx)

    El registry NO importa adapters. El caller decide qué cargar y
    cuándo (preserva la regla de import hygiene del spec C2).
    """

    def __init__(self) -> None:
        self._sources: Dict[str, TickSource] = {}
        # Identity binding: nombre registrado al momento del register.
        # Si el adapter muta source.name después, la clave del dict
        # NO cambia. `audit_identity_drift()` lo detecta.
        self._registered_names: Dict[str, str] = {}
        self._lock = threading.RLock()

    # ─── Mutadores ──────────────────────────────────────────────────

    def register(self, source: TickSource) -> None:
        """Registra un `TickSource`.

        Levanta:
          - `InvalidSourceError` si `source` no cumple el Protocol.
          - `DuplicateSourceError` si ya hay un source con ese `name`.
        """
        if not isinstance(source, TickSource):
            raise InvalidSourceError(
                f"object {type(source).__name__!r} does not implement "
                f"TickSource Protocol (missing one of: name, dimension, "
                f"deterministic, is_observer, tick, current_phase, "
                f"supports_dry_run)"
            )
        name = source.name
        if not isinstance(name, str) or not name:
            raise InvalidSourceError(
                f"source.name must be a non-empty string, got {name!r}"
            )
        with self._lock:
            if name in self._sources:
                raise DuplicateSourceError(
                    f"source {name!r} already registered "
                    f"(existing: {type(self._sources[name]).__name__}, "
                    f"new: {type(source).__name__})"
                )
            self._sources[name] = source
            self._registered_names[name] = name

    def unregister(self, name: str) -> TickSource:
        """Quita un source del registry y lo devuelve.

        Útil para tests y para hot-swap controlado. Levanta
        `SourceNotFoundError` si no existe.
        """
        with self._lock:
            if name not in self._sources:
                raise SourceNotFoundError(
                    f"source {name!r} not registered "
                    f"(available: {sorted(self._sources)})"
                )
            self._registered_names.pop(name, None)
            return self._sources.pop(name)

    def clear(self) -> None:
        """Vacía el registry. Pensado para tests, NO para producción."""
        with self._lock:
            self._sources.clear()
            self._registered_names.clear()

    # ─── Lectura ────────────────────────────────────────────────────

    def get(self, name: str) -> TickSource:
        """Devuelve el source registrado con ese `name`.

        Levanta `SourceNotFoundError` con la lista de nombres
        disponibles si no existe (forensic-honesty: el error es
        auditable, no opaco).
        """
        with self._lock:
            if name not in self._sources:
                raise SourceNotFoundError(
                    f"source {name!r} not registered "
                    f"(available: {sorted(self._sources)})"
                )
            return self._sources[name]

    def has(self, name: str) -> bool:
        """True si hay un source registrado con ese `name`."""
        with self._lock:
            return name in self._sources

    def list_sources(self) -> List[TickSource]:
        """Lista de sources en orden de registro.

        Devuelve una **copia** — mutarla no afecta al registry.
        """
        with self._lock:
            return list(self._sources.values())

    def list_names(self) -> List[str]:
        """Lista de names en orden de registro (copia)."""
        with self._lock:
            return list(self._sources.keys())

    def __len__(self) -> int:
        with self._lock:
            return len(self._sources)

    def __contains__(self, name: object) -> bool:
        if not isinstance(name, str):
            return False
        return self.has(name)

    # ─── Búsqueda ───────────────────────────────────────────────────

    def find_by(
        self,
        *,
        name: Optional[str] = None,
        dimension: Optional[str] = None,
        deterministic: Optional[bool] = None,
        is_observer: Optional[bool] = None,
    ) -> List[TickSource]:
        """Busca sources que matcheen TODOS los criterios no-None.

        - `name=None` → no filtrar por nombre.
        - `dimension="X"` → solo sources con `source.dimension == "X"`.
        - `deterministic=True/False` → solo sources con esa declaración.
        - `is_observer=True/False` → solo sources con esa declaración.

        Llamar sin argumentos equivale a `list_sources()`.

        Devuelve una lista (puede ser vacía).
        """
        with self._lock:
            results: List[TickSource] = []
            for src in self._sources.values():
                if name is not None and src.name != name:
                    continue
                if dimension is not None and src.dimension != dimension:
                    continue
                if (deterministic is not None
                        and src.deterministic != deterministic):
                    continue
                if (is_observer is not None
                        and src.is_observer != is_observer):
                    continue
                results.append(src)
            return results

    def find_by_dimension(self, dimension: str) -> List[TickSource]:
        """Atajo: `find_by(dimension=...)`."""
        return self.find_by(dimension=dimension)

    def find_deterministic(self) -> List[TickSource]:
        """Atajo: sources con `deterministic=True`."""
        return self.find_by(deterministic=True)

    def find_observers(self) -> List[TickSource]:
        """Atajo: sources con `is_observer=True`."""
        return self.find_by(is_observer=True)

    # ─── Snapshot atómico (preparación C2.3 scheduler) ──────────────

    def snapshot(self) -> "RegistrySnapshot":
        """Devuelve una vista inmutable del registry.

        Pensado para que el scheduler C2.3 planifique batch/pipeline
        sobre una imagen consistente sin carreras de lectura-escritura.

        El snapshot es frozen: contiene tupla de `(name, source)` en
        orden de registro. Modificar el registry después NO afecta al
        snapshot ya emitido.

        **Caveat:** los `TickSource` referenciados son los mismos
        objetos vivos. Un snapshot NO congela el estado interno de
        cada adapter — eso es responsabilidad del adapter mismo.
        Solo congela la membership y el orden.
        """
        with self._lock:
            entries = tuple(self._sources.items())
            registered_names = dict(self._registered_names)
        return RegistrySnapshot(
            entries=entries,
            registered_names=registered_names,
        )

    # ─── Identity drift audit (forensic-honesty) ────────────────────

    def audit_identity_drift(self) -> List[Dict[str, str]]:
        """Detecta si algún `source.name` fue mutado post-register.

        Devuelve lista de dicts `{registered_name, current_name,
        type}` para cada source con drift. Lista vacía = todo coherente.

        El registry usa el nombre congelado al register como clave del
        dict, así que `get(registered_name)` sigue funcionando aunque
        el adapter mute `source.name` (algo que NO debería hacer).
        Este audit existe para que el scheduler/observabilidad detecte
        violaciones del contrato de identidad estable.
        """
        drift: List[Dict[str, str]] = []
        with self._lock:
            for registered_name, src in self._sources.items():
                current = getattr(src, "name", None)
                if current != registered_name:
                    drift.append({
                        "registered_name": registered_name,
                        "current_name": str(current),
                        "type": type(src).__name__,
                    })
        return drift


# ─── Snapshot inmutable ────────────────────────────────────────────


@dataclass(frozen=True)
class RegistrySnapshot:
    """Vista inmutable del registry en un instante dado.

    Pensado para C2.3 scheduler: planifica sobre `entries` sin riesgo
    de que el registry mute durante la planificación.

    Atributos:
      entries: tupla inmutable de `(name, TickSource)` en orden de
               registro.
      registered_names: mapa nombre→nombre congelado al register
               (para audit de identity drift).
    """

    entries: Tuple[Tuple[str, TickSource], ...]
    registered_names: Dict[str, str] = field(default_factory=dict)

    def names(self) -> Tuple[str, ...]:
        return tuple(name for name, _ in self.entries)

    def sources(self) -> Tuple[TickSource, ...]:
        return tuple(src for _, src in self.entries)

    def __len__(self) -> int:
        return len(self.entries)


# ─── Contrato deeper-than-isinstance (opt-in, opcional) ────────────


def validate_source_contract(source: Any) -> List[str]:
    """Validación más estricta que `isinstance(source, TickSource)`.

    `runtime_checkable` de Protocol verifica solo presencia de
    atributos/métodos, NO firmas. Este helper inspecciona las
    signaturas con `inspect.signature` para detectar adapters
    estructuralmente compatibles pero semánticamente rotos.

    Devuelve lista de problemas (vacía = OK).

    **Opt-in deliberado:** NO se llama desde `register()` para
    preservar flexibilidad de C2.0. El caller (o el scheduler C2.3)
    decide cuándo aplicarlo. Forensic-honesty: declarar limitación
    > forzar validación parcial sin contrato claro.
    """
    issues: List[str] = []

    # Atributos contractuales (presencia + tipos básicos).
    for attr, expected_type in [
        ("name", str), ("dimension", str),
        ("deterministic", bool), ("is_observer", bool),
    ]:
        if not hasattr(source, attr):
            issues.append(f"missing attribute: {attr}")
            continue
        val = getattr(source, attr)
        if not isinstance(val, expected_type):
            issues.append(
                f"attribute {attr} should be {expected_type.__name__}, "
                f"got {type(val).__name__} ({val!r})"
            )

    # Métodos: presencia + arity esperada.
    method_specs = [
        ("tick", 1, "tick(self, ctx) -> TickResult"),
        ("current_phase", 0, "current_phase(self) -> Optional[str]"),
        ("supports_dry_run", 0, "supports_dry_run(self) -> bool"),
    ]
    for method_name, expected_args, signature_hint in method_specs:
        if not hasattr(source, method_name):
            issues.append(f"missing method: {method_name}")
            continue
        method = getattr(source, method_name)
        if not callable(method):
            issues.append(f"{method_name} is not callable")
            continue
        try:
            sig = inspect.signature(method)
        except (TypeError, ValueError):
            # Built-in o C-extension — no podemos inspeccionar.
            continue
        # Cuenta parámetros REQUERIDOS (sin default, sin *args/**kwargs).
        required = [
            p for p in sig.parameters.values()
            if p.default is inspect.Parameter.empty
            and p.kind not in (
                inspect.Parameter.VAR_POSITIONAL,
                inspect.Parameter.VAR_KEYWORD,
            )
        ]
        if len(required) != expected_args:
            issues.append(
                f"{method_name} expects {expected_args} required "
                f"argument(s), got {len(required)} "
                f"(hint: {signature_hint})"
            )

    return issues


# ─── Default registry (opt-in, NO auto-popula) ─────────────────────

_default_registry: Optional[TickRegistry] = None
_default_lock = threading.Lock()


def default_registry() -> TickRegistry:
    """Devuelve un `TickRegistry` global compartido, lazy.

    **Importante:** NO auto-popula. La primera vez que se llama crea
    un registry vacío. La carga de adapters es responsabilidad
    explícita del caller. Esta función existe solo para evitar que
    múltiples capas creen registries paralelos por descuido.

    Si tu código necesita aislamiento total (tests, sandboxing),
    instancia `TickRegistry()` directamente. NO uses esta función.
    """
    global _default_registry
    with _default_lock:
        if _default_registry is None:
            _default_registry = TickRegistry()
        return _default_registry


def reset_default_registry() -> None:
    """Borra el default registry. SOLO para tests.

    En producción no llamar — invalida cualquier referencia previa.
    """
    global _default_registry
    with _default_lock:
        _default_registry = None
