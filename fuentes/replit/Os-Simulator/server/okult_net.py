"""
OkultSocket / AØ resilient network — Fase 1 (sin acople A∅/RadikalState).

Capa estructural de resiliencia sobre Flask-SocketIO:
- Recibe la instancia EXISTENTE de SocketIO (NO crea otra).
- Estado por sid: '1' (conectado) | '0_okult' (latente recuperable).
- Buffer limitado por sid con deque(maxlen).
- dropped_events por sid: deuda real (entropía medible, no oculta).
- Fast-forward backend: si L = len(buffer) + dropped > umbral, envía snapshot
  comprimido en vez de la ráfaga completa para no ahogar al cliente.
- Cleanup AKE: TTL configurable para sids muertos en estado 0_okult.
- Background pulse opcional (start_background_task del propio sio).

Reglas de oro respetadas:
1. Construir e iniciar son dos verbos distintos: __init__ NO arranca loops;
   start() lo hace con guardia _started.
2. NUNCA crea SocketIO(app); recibe la instancia ya creada.
3. Feature flag OKULT_SOCKET_ENABLED (env) — si OFF, emit_vital pasa directo
   y el comportamiento del sistema es idéntico al previo.
4. Sin dependencia obligatoria del kernel A∅ (Fase 2 será opcional).

Frase arquitectónica:
    "0_okult es el estado latente recuperable de la red: no sustituye la
     reconexión de Socket.IO, la estructura y la hace medible mediante A∅."
"""
import os
import time
import threading
from collections import defaultdict, deque
from typing import Optional, Callable, Dict, Any


def _env_flag(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


OKULT_SOCKET_ENABLED = _env_flag("OKULT_SOCKET_ENABLED", default=False)
FORCE_WEBSOCKET = _env_flag("FORCE_WEBSOCKET", default=False)


class OkultSocket:
    """Wrapper estructural sobre una instancia existente de Flask-SocketIO."""

    def __init__(
        self,
        sio,
        max_buffer: int = 2048,
        fast_forward_threshold: int = 500,
        cleanup_ttl: float = 3600.0,
        pulse_interval: float = 60.0 / 97.0,
        enabled: Optional[bool] = None,
        cleanup_every_n_loops: int = 100,
    ):
        if sio is None:
            raise ValueError("OkultSocket requires an existing SocketIO instance")
        if max_buffer <= 0:
            raise ValueError("max_buffer must be > 0")
        if fast_forward_threshold <= 0:
            raise ValueError("fast_forward_threshold must be > 0")
        if cleanup_ttl <= 0:
            raise ValueError("cleanup_ttl must be > 0")
        if pulse_interval <= 0:
            raise ValueError("pulse_interval must be > 0")
        if cleanup_every_n_loops <= 0:
            raise ValueError("cleanup_every_n_loops must be > 0")

        self.sio = sio
        self.enabled = OKULT_SOCKET_ENABLED if enabled is None else bool(enabled)

        self.client_state: Dict[str, str] = {}
        self.buffers: Dict[str, deque] = defaultdict(lambda: deque(maxlen=max_buffer))
        self.dropped_events: Dict[str, int] = defaultdict(int)
        self.last_seen: Dict[str, float] = {}

        self.max_buffer_size = max_buffer
        self.FAST_FORWARD_THRESHOLD = fast_forward_threshold
        self.cleanup_ttl = cleanup_ttl
        self.pulse_interval = pulse_interval
        self.cleanup_every_n_loops = cleanup_every_n_loops

        self._started = False
        self.stop_requested = False
        self.pulse_thread = None
        # Token de generación del loop: cada start() incrementa; el loop sale
        # cuando su token deja de coincidir con el actual. Esto evita que un
        # stop() rápido seguido de start() deje dos loops vivos en threading mode.
        self._loop_generation = 0

        # Lock reentrante: protege todas las estructuras compartidas
        # (client_state, buffers, dropped_events, last_seen, lifecycle flags)
        # de races entre handlers connect/disconnect, background pulse,
        # endpoints de métricas y cualquier emisor concurrente.
        self._lock = threading.RLock()

        self._snapshot_provider: Optional[Callable[[], Dict[str, Any]]] = None
        self._pulse_payload_provider: Optional[Callable[[], Dict[str, Any]]] = None

    # ------------------------------------------------------------------ DI

    def set_snapshot_provider(self, fn: Callable[[], Dict[str, Any]]) -> None:
        """Inyecta la fuente de verdad para el snapshot de fast-forward."""
        self._snapshot_provider = fn

    def set_pulse_payload_provider(self, fn: Callable[[], Dict[str, Any]]) -> None:
        """Inyecta el payload del pulso periódico (telemetría)."""
        self._pulse_payload_provider = fn

    # ------------------------------------------------------------- Lifecycle

    def start(self) -> bool:
        """Arranca el pulso de fondo. Idempotente. Devuelve True si arrancó ahora."""
        with self._lock:
            if self._started or not self.enabled:
                return False
            self._started = True
            self.stop_requested = False
            self._loop_generation += 1
            my_generation = self._loop_generation
        # start_background_task fuera del lock para no bloquear si el backend
        # tarda en spawnear el thread.
        self.pulse_thread = self.sio.start_background_task(
            self._ecosystem_background_pulse, my_generation
        )
        return True

    def stop(self) -> None:
        """Pide parada cooperativa al loop. Idempotente.

        Incrementa _loop_generation: cualquier loop vivo cuyo token ya no
        coincida con la generación actual sale en su próxima iteración.
        Esto blinda el caso stop() rápido + start() (no quedan dos loops vivos).
        """
        with self._lock:
            self.stop_requested = True
            self._started = False
            self._loop_generation += 1

    # ----------------------------------------------------- Connection state

    def mark_connect(self, sid: str) -> None:
        with self._lock:
            self.client_state[sid] = "1"
            self.last_seen[sid] = time.time()
        self.flush_buffer(sid)

    def mark_disconnect(self, sid: str) -> None:
        with self._lock:
            self.client_state[sid] = "0_okult"
            self.last_seen[sid] = time.time()

    # ----------------------------------------------------- Emit (vital path)

    def emit_vital(self, sid: str, event: str, data: Any) -> None:
        """Emite a un sid: directo si conectado, bufferiza si está en 0_okult.

        sid sin estado previo (desconocido) se marca como '0_okult' para que
        la autofagia pueda recolectarlo si el TTL expira (evita leak por
        sids transitorios que nunca pasaron por mark_disconnect).
        """
        if not self.enabled:
            self.sio.emit(event, data, to=sid)
            return

        with self._lock:
            self.last_seen[sid] = time.time()
            current = self.client_state.get(sid)

            if current == "1":
                # liberamos el lock antes de emitir para no bloquear emisores
                pass
            else:
                # 0_okult o desconocido: clasificamos como 0_okult explícito
                # para que autofagia lo recoja si excede TTL.
                if current is None:
                    self.client_state[sid] = "0_okult"
                if len(self.buffers[sid]) == self.max_buffer_size:
                    self.dropped_events[sid] += 1
                self.buffers[sid].append({"event": event, "data": data})
                return

        # Estado '1': emisión directa fuera del lock
        self.sio.emit(event, data, to=sid)

    def flush_buffer(self, sid: str) -> Optional[str]:
        """Vacía buffer hacia el cliente. Devuelve el evento emitido o None."""
        with self._lock:
            if not self.buffers.get(sid):
                return None

            latent_charge = len(self.buffers[sid]) + self.dropped_events[sid]
            use_fastforward = latent_charge > self.FAST_FORWARD_THRESHOLD
            burst = None if use_fastforward else list(self.buffers[sid])
            self.buffers[sid].clear()
            self.dropped_events[sid] = 0

        # Emisión y snapshot fuera del lock (snapshot puede ser lento)
        if use_fastforward:
            snapshot = self._generate_system_snapshot()
            self.sio.emit("akashic_sync_fastforward", snapshot, to=sid)
            return "akashic_sync_fastforward"
        else:
            self.sio.emit("akashic_sync", burst, to=sid)
            return "akashic_sync"

    # ----------------------------------------------------------- Telemetría

    def get_sid_metrics(self, sid: str) -> Dict[str, Any]:
        with self._lock:
            return {
                "sid": sid,
                "state": self.client_state.get(sid),
                "buffer_len": len(self.buffers.get(sid, [])),
                "dropped_events": self.dropped_events.get(sid, 0),
                "latent_charge": len(self.buffers.get(sid, [])) + self.dropped_events.get(sid, 0),
                "last_seen": self.last_seen.get(sid),
            }

    def list_sids(self, state: Optional[str] = None) -> list:
        """Snapshot inmutable de los sids conocidos. Tomado bajo lock para
        consistencia con el resto de operaciones concurrentes.

        Si `state` se especifica ('1' o '0_okult'), filtra. Si es None,
        devuelve TODOS los sids (conectados + latentes). Útil para
        broadcast estructural (ej. callback de colapso del camino C).
        """
        with self._lock:
            if state is None:
                return list(self.client_state.keys())
            return [sid for sid, st in self.client_state.items() if st == state]

    def get_global_metrics(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "enabled": self.enabled,
                "started": self._started,
                "total_sids": len(self.client_state),
                "active_sids": sum(1 for s in self.client_state.values() if s == "1"),
                "latent_sids": sum(1 for s in self.client_state.values() if s == "0_okult"),
                "total_buffered": sum(len(b) for b in self.buffers.values()),
                "total_dropped": sum(self.dropped_events.values()),
                "max_buffer_size": self.max_buffer_size,
                "fast_forward_threshold": self.FAST_FORWARD_THRESHOLD,
                "cleanup_ttl": self.cleanup_ttl,
            }

    # -------------------------------------------------- Autofagia (cleanup)

    def autofagia_cleanup(self) -> int:
        """Elimina sids 0_okult cuyo last_seen excede cleanup_ttl. Devuelve cuántos."""
        now = time.time()
        with self._lock:
            expired = [
                sid for sid, last in list(self.last_seen.items())
                if self.client_state.get(sid) == "0_okult"
                and now - last > self.cleanup_ttl
            ]
            for sid in expired:
                self.client_state.pop(sid, None)
                self.buffers.pop(sid, None)
                self.dropped_events.pop(sid, None)
                self.last_seen.pop(sid, None)
            return len(expired)

    # ---------------------------------------------------- Snapshot (fastfwd)

    def _generate_system_snapshot(self) -> Dict[str, Any]:
        if self._snapshot_provider is not None:
            try:
                payload = self._snapshot_provider()
                if isinstance(payload, dict):
                    return payload
            except Exception:
                pass
        return {
            "type": "snapshot",
            "status": "fastforward",
            "timestamp": time.time(),
        }

    # ---------------------------------------------------- Background pulse

    def _ecosystem_background_pulse(self, my_generation: int = 0) -> None:
        """Loop autónomo del pulso. Sale cuando:
        - stop_requested es True, o
        - su my_generation deja de coincidir con _loop_generation (otro start()
          posterior invalidó este loop).

        Cuatro puntos de check cooperativo por iteración:
          1) top-of-loop, antes de dormir
          2) tras sio.sleep(), antes de cualquier trabajo
          3) tras autofagia_cleanup(), antes de emitir
          4) dentro del bucle por-sid, antes de cada emit_vital

        Garantía: tras stop()/start() simultáneo, el loop viejo NO ejecuta un
        ciclo entero adicional. Existe una ventana TOCTOU microscópica entre
        el check #4 y la llamada a sio.emit (la emisión va FUERA del lock por
        contrato no-deadlock con el resto del sistema). En el peor caso un
        loop stale puede emitir a lo más una emisión transitoria por sid antes
        de notar la invalidación. Esto es aceptable: la consistencia de buffers
        y métricas (críticas) está protegida por _lock; los pulsos transitorios
        son idempotentes desde el punto de vista del cliente.
        """
        loops = 0

        def _should_exit() -> bool:
            with self._lock:
                return self.stop_requested or self._loop_generation != my_generation

        while True:
            if _should_exit():
                return
            try:
                self.sio.sleep(self.pulse_interval)
            except Exception:
                return
            # Segundo check: tras dormir, antes de hacer cualquier trabajo,
            # comprobamos de nuevo. Cierra el residuo de la race lifecycle.
            if _should_exit():
                return
            loops += 1

            if loops % self.cleanup_every_n_loops == 0:
                try:
                    self.autofagia_cleanup()
                except Exception:
                    pass
                if _should_exit():
                    return

            try:
                if self._pulse_payload_provider is not None:
                    payload = self._pulse_payload_provider()
                else:
                    payload = {"status": "alive", "bpm": 97, "timestamp": time.time()}
                with self._lock:
                    sids_snapshot = list(self.client_state.keys())
                for sid in sids_snapshot:
                    if _should_exit():
                        return
                    self.emit_vital(sid, "ecosystem_pulse", payload)
            except Exception:
                pass


def init_okult_socket(sio, **kwargs) -> OkultSocket:
    """Factory: construye OkultSocket sobre el sio existente y lo arranca si flag ON."""
    okult = OkultSocket(sio, **kwargs)
    okult.start()
    return okult
