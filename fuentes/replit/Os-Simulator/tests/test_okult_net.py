"""
Tests para server/okult_net.py — OkultSocket Fase 1 (sin acople A∅).

Cubre:
- connect → '1', disconnect → '0_okult'
- buffer respeta maxlen
- dropped_events incrementa al desbordar
- flush normal emite akashic_sync
- flush con L > umbral emite akashic_sync_fastforward
- start() no duplica background task
- stop() detiene loop (stop_requested)
- cleanup elimina sids expirados
- flag OFF → comportamiento previo (passthrough)
- snapshot_provider DI funciona
- métricas globales y por sid
- emit_vital con cliente desconocido bufferiza
"""
import time
import threading
import unittest
from server.okult_net import OkultSocket, init_okult_socket


class FakeSocketIO:
    """Doble de Flask-SocketIO para tests unitarios."""
    def __init__(self):
        self.emitted = []  # lista de dicts {event, data, to}
        self.bg_tasks = []  # callables registrados (no se ejecutan)
        self.bg_args = []  # args con los que se invocaría cada bg task
        self.sleep_calls = []
        self._emit_lock = threading.Lock()

    def emit(self, event, data, to=None):
        with self._emit_lock:
            self.emitted.append({"event": event, "data": data, "to": to})

    def start_background_task(self, fn, *args, **kwargs):
        self.bg_tasks.append(fn)
        self.bg_args.append(args)
        return fn  # NO ejecuta para mantener test síncrono

    def sleep(self, seconds):
        self.sleep_calls.append(seconds)


def make_okult(enabled=True, **kwargs):
    sio = FakeSocketIO()
    defaults = dict(max_buffer=10, fast_forward_threshold=5, cleanup_ttl=60.0,
                    pulse_interval=0.1, cleanup_every_n_loops=2)
    defaults.update(kwargs)
    okult = OkultSocket(sio, enabled=enabled, **defaults)
    return okult, sio


# -------------------------------------------------- Construcción / validación

class TestConstruction(unittest.TestCase):
    def test_requires_sio_instance(self):
        with self.assertRaises(ValueError):
            OkultSocket(None)

    def test_validates_max_buffer(self):
        with self.assertRaises(ValueError):
            OkultSocket(FakeSocketIO(), max_buffer=0)

    def test_validates_threshold(self):
        with self.assertRaises(ValueError):
            OkultSocket(FakeSocketIO(), fast_forward_threshold=0)

    def test_validates_cleanup_ttl(self):
        with self.assertRaises(ValueError):
            OkultSocket(FakeSocketIO(), cleanup_ttl=0)

    def test_validates_pulse_interval(self):
        with self.assertRaises(ValueError):
            OkultSocket(FakeSocketIO(), pulse_interval=-1)

    def test_init_does_not_start_loop(self):
        """Construir e iniciar son dos verbos distintos."""
        okult, sio = make_okult(enabled=True)
        self.assertFalse(okult._started)
        self.assertEqual(sio.bg_tasks, [])


# ---------------------------------------------------------- Estado por sid

class TestConnectionState(unittest.TestCase):
    def test_mark_connect_sets_state_1(self):
        okult, _ = make_okult()
        okult.mark_connect("sid-A")
        self.assertEqual(okult.client_state["sid-A"], "1")
        self.assertIn("sid-A", okult.last_seen)

    def test_mark_disconnect_sets_state_0_okult(self):
        okult, _ = make_okult()
        okult.mark_connect("sid-A")
        okult.mark_disconnect("sid-A")
        self.assertEqual(okult.client_state["sid-A"], "0_okult")

    def test_reconnect_flushes_buffer(self):
        okult, sio = make_okult()
        okult.mark_disconnect("sid-A")
        okult.emit_vital("sid-A", "evt", {"n": 1})
        okult.emit_vital("sid-A", "evt", {"n": 2})
        sio.emitted.clear()
        okult.mark_connect("sid-A")
        # Tras reconexión el buffer se vacía con akashic_sync
        self.assertEqual(len(sio.emitted), 1)
        self.assertEqual(sio.emitted[0]["event"], "akashic_sync")
        self.assertEqual(len(sio.emitted[0]["data"]), 2)


# ---------------------------------------------------- Buffer + dropped_events

class TestBuffering(unittest.TestCase):
    def test_buffer_respects_maxlen(self):
        okult, _ = make_okult(max_buffer=3, fast_forward_threshold=1000)
        okult.mark_disconnect("sid-A")
        for i in range(10):
            okult.emit_vital("sid-A", "evt", {"n": i})
        self.assertEqual(len(okult.buffers["sid-A"]), 3)

    def test_dropped_events_increment_on_overflow(self):
        okult, _ = make_okult(max_buffer=3, fast_forward_threshold=1000)
        okult.mark_disconnect("sid-A")
        for i in range(10):
            okult.emit_vital("sid-A", "evt", {"n": i})
        # 10 enviados, buffer cap 3 → 7 desbordes registrados
        self.assertEqual(okult.dropped_events["sid-A"], 7)

    def test_emit_vital_passes_through_when_state_1(self):
        okult, sio = make_okult()
        okult.mark_connect("sid-A")
        sio.emitted.clear()
        okult.emit_vital("sid-A", "evt", {"k": "v"})
        self.assertEqual(len(sio.emitted), 1)
        self.assertEqual(sio.emitted[0]["event"], "evt")
        self.assertEqual(sio.emitted[0]["to"], "sid-A")
        self.assertEqual(len(okult.buffers["sid-A"]), 0)

    def test_emit_vital_unknown_sid_buffers(self):
        """sid sin mark_connect previo se trata como 0_okult: bufferiza."""
        okult, sio = make_okult()
        okult.emit_vital("sid-X", "evt", {"k": "v"})
        self.assertEqual(len(okult.buffers["sid-X"]), 1)
        self.assertEqual(sio.emitted, [])

    def test_unknown_sid_classified_as_0_okult_for_cleanup(self):
        """Hardening: un sid desconocido recibido en emit_vital se marca
        '0_okult' para que la autofagia pueda recolectarlo (evita leak)."""
        okult, _ = make_okult(cleanup_ttl=0.01)
        okult.emit_vital("ghost-sid", "evt", {"n": 1})
        self.assertEqual(okult.client_state.get("ghost-sid"), "0_okult")
        # Forzamos last_seen al pasado para gatillar cleanup
        okult.last_seen["ghost-sid"] = time.time() - 10.0
        n = okult.autofagia_cleanup()
        self.assertEqual(n, 1)
        self.assertNotIn("ghost-sid", okult.client_state)
        self.assertNotIn("ghost-sid", okult.buffers)


# ---------------------------------------------------- Flush + Fast-forward

class TestFlushBehavior(unittest.TestCase):
    def test_flush_normal_emits_akashic_sync(self):
        okult, sio = make_okult(max_buffer=20, fast_forward_threshold=10)
        okult.mark_disconnect("sid-A")
        for i in range(3):
            okult.emit_vital("sid-A", "evt", {"n": i})
        sio.emitted.clear()
        emitted = okult.flush_buffer("sid-A")
        self.assertEqual(emitted, "akashic_sync")
        self.assertEqual(len(sio.emitted), 1)
        self.assertEqual(sio.emitted[0]["event"], "akashic_sync")
        self.assertEqual(len(sio.emitted[0]["data"]), 3)
        self.assertEqual(len(okult.buffers["sid-A"]), 0)

    def test_flush_above_threshold_emits_fastforward(self):
        okult, sio = make_okult(max_buffer=20, fast_forward_threshold=5)
        okult.mark_disconnect("sid-A")
        for i in range(8):  # 8 > 5
            okult.emit_vital("sid-A", "evt", {"n": i})
        sio.emitted.clear()
        emitted = okult.flush_buffer("sid-A")
        self.assertEqual(emitted, "akashic_sync_fastforward")
        self.assertEqual(len(sio.emitted), 1)
        self.assertEqual(sio.emitted[0]["event"], "akashic_sync_fastforward")
        # Snapshot por defecto
        self.assertIn("type", sio.emitted[0]["data"])
        self.assertEqual(sio.emitted[0]["data"]["status"], "fastforward")
        self.assertEqual(okult.dropped_events["sid-A"], 0)

    def test_fastforward_uses_dropped_in_latent_charge(self):
        """L = len(buffer) + dropped: aunque buffer esté capado, dropped activa fastfwd."""
        okult, sio = make_okult(max_buffer=3, fast_forward_threshold=5)
        okult.mark_disconnect("sid-A")
        for i in range(10):  # buffer=3, dropped=7 → L=10 > 5
            okult.emit_vital("sid-A", "evt", {"n": i})
        sio.emitted.clear()
        okult.flush_buffer("sid-A")
        self.assertEqual(sio.emitted[0]["event"], "akashic_sync_fastforward")

    def test_flush_empty_buffer_noop(self):
        okult, sio = make_okult()
        okult.mark_disconnect("sid-A")
        emitted = okult.flush_buffer("sid-A")
        self.assertIsNone(emitted)
        self.assertEqual(sio.emitted, [])


# ---------------------------------------------------------- Snapshot DI

class TestSnapshotProvider(unittest.TestCase):
    def test_default_snapshot_has_required_fields(self):
        okult, _ = make_okult()
        snap = okult._generate_system_snapshot()
        self.assertEqual(snap["type"], "snapshot")
        self.assertEqual(snap["status"], "fastforward")
        self.assertIn("timestamp", snap)

    def test_custom_snapshot_provider_used(self):
        okult, sio = make_okult(max_buffer=20, fast_forward_threshold=2)
        okult.set_snapshot_provider(lambda: {"custom": True, "tick": 42})
        okult.mark_disconnect("sid-A")
        for i in range(5):
            okult.emit_vital("sid-A", "evt", {"n": i})
        okult.flush_buffer("sid-A")
        self.assertEqual(sio.emitted[-1]["event"], "akashic_sync_fastforward")
        self.assertEqual(sio.emitted[-1]["data"], {"custom": True, "tick": 42})

    def test_snapshot_provider_exception_falls_back(self):
        okult, sio = make_okult(max_buffer=20, fast_forward_threshold=2)
        okult.set_snapshot_provider(lambda: (_ for _ in ()).throw(RuntimeError("boom")))
        okult.mark_disconnect("sid-A")
        for i in range(5):
            okult.emit_vital("sid-A", "evt", {"n": i})
        okult.flush_buffer("sid-A")
        self.assertEqual(sio.emitted[-1]["data"]["status"], "fastforward")


# ----------------------------------------------------------- Lifecycle

class TestLifecycle(unittest.TestCase):
    def test_start_does_nothing_when_disabled(self):
        okult, sio = make_okult(enabled=False)
        result = okult.start()
        self.assertFalse(result)
        self.assertFalse(okult._started)
        self.assertEqual(sio.bg_tasks, [])

    def test_start_launches_background_task(self):
        okult, sio = make_okult(enabled=True)
        result = okult.start()
        self.assertTrue(result)
        self.assertTrue(okult._started)
        self.assertEqual(len(sio.bg_tasks), 1)

    def test_start_does_not_duplicate(self):
        okult, sio = make_okult(enabled=True)
        okult.start()
        okult.start()
        okult.start()
        self.assertEqual(len(sio.bg_tasks), 1)

    def test_stop_sets_stop_requested(self):
        okult, _ = make_okult(enabled=True)
        okult.start()
        okult.stop()
        self.assertTrue(okult.stop_requested)
        self.assertFalse(okult._started)

    def test_stop_then_start_reactivates(self):
        okult, sio = make_okult(enabled=True)
        okult.start()
        okult.stop()
        okult.start()
        self.assertEqual(len(sio.bg_tasks), 2)
        self.assertTrue(okult._started)

    def test_restart_invalidates_previous_loop_generation(self):
        """Hardening: cada start() entrega un token único al loop.
        Un loop viejo que aún no observó el stop muere en su próxima iteración
        porque su token ya no coincide con _loop_generation."""
        okult, sio = make_okult(enabled=True)
        okult.start()
        first_gen = sio.bg_args[0][0]
        okult.stop()
        okult.start()
        second_gen = sio.bg_args[1][0]
        self.assertNotEqual(first_gen, second_gen)
        # El loop con first_gen, si se ejecutara una iteración más, vería
        # _loop_generation == second_gen y saldría.
        self.assertEqual(okult._loop_generation, second_gen)
        self.assertNotEqual(okult._loop_generation, first_gen)


# ---------------------------------------------------- Thread safety

class TestThreadSafety(unittest.TestCase):
    def test_concurrent_emit_does_not_corrupt_buffer(self):
        """Bajo async_mode='threading', emisores concurrentes no deben
        romper el conteo de buffer ni dropped_events."""
        okult, _ = make_okult(max_buffer=1000, fast_forward_threshold=100000)
        okult.mark_disconnect("sid-A")

        n_threads = 8
        per_thread = 100

        def worker():
            for i in range(per_thread):
                okult.emit_vital("sid-A", "evt", {"n": i})

        threads = [threading.Thread(target=worker) for _ in range(n_threads)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        total_sent = n_threads * per_thread  # 800
        self.assertEqual(len(okult.buffers["sid-A"]), total_sent)
        self.assertEqual(okult.dropped_events["sid-A"], 0)

    def test_concurrent_emit_with_overflow_accounts_correctly(self):
        """Bajo overflow concurrente, len(buffer) + dropped == total enviados."""
        okult, _ = make_okult(max_buffer=50, fast_forward_threshold=100000)
        okult.mark_disconnect("sid-A")

        n_threads = 8
        per_thread = 100  # 800 total, buffer cap 50 → 750 dropped esperados

        def worker():
            for i in range(per_thread):
                okult.emit_vital("sid-A", "evt", {"n": i})

        threads = [threading.Thread(target=worker) for _ in range(n_threads)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        total = len(okult.buffers["sid-A"]) + okult.dropped_events["sid-A"]
        self.assertEqual(total, n_threads * per_thread)
        self.assertEqual(len(okult.buffers["sid-A"]), 50)

    def test_stale_generation_loop_exits_at_top_check(self):
        """Cubre el check #1 (top-of-loop): un loop arrancado con generación
        ya stale sale en la primera comprobación, sin llegar al sleep ni emitir."""
        okult, sio = make_okult(enabled=True, pulse_interval=0.001)
        okult.mark_connect("sid-A")
        sio.emitted.clear()
        okult._loop_generation = 99
        t = threading.Thread(target=okult._ecosystem_background_pulse, args=(42,))
        t.start()
        t.join(timeout=2.0)
        self.assertFalse(t.is_alive(), "loop viejo no salió")
        pulses = [e for e in sio.emitted if e["event"] == "ecosystem_pulse"]
        self.assertEqual(pulses, [], "loop con generación stale emitió pulsos")

    def test_loop_aborts_when_generation_invalidated_during_sleep(self):
        """Cubre el check #2 (post-sleep): el loop pasa el check #1, entra al
        sleep, durante el sleep se invalida la generación (simulando un
        stop()/start() ajenos). Al despertar, el loop debe re-checar y salir
        SIN ejecutar cleanup ni emitir pulsos."""
        okult, sio = make_okult(enabled=True, pulse_interval=0.001)
        okult.mark_connect("sid-A")
        sio.emitted.clear()

        sleep_entered = threading.Event()
        release_sleep = threading.Event()

        def blocking_sleep(_seconds):
            sleep_entered.set()
            # Espera hasta que el test invalide la generación y libere
            release_sleep.wait(timeout=3.0)

        sio.sleep = blocking_sleep
        okult._loop_generation = 1
        t = threading.Thread(target=okult._ecosystem_background_pulse, args=(1,))
        t.start()

        # 1) Esperamos a que el loop pase el check #1 y entre al sleep
        self.assertTrue(sleep_entered.wait(timeout=2.0), "loop no entró a sleep")
        # 2) Mientras está dormido, invalidamos su generación
        with okult._lock:
            okult._loop_generation = 2
        # 3) Liberamos el sleep: el loop debe re-checar y salir
        release_sleep.set()
        t.join(timeout=2.0)
        self.assertFalse(t.is_alive(), "loop no salió tras invalidación post-sleep")
        pulses = [e for e in sio.emitted if e["event"] == "ecosystem_pulse"]
        self.assertEqual(pulses, [],
                         "el check #2 post-sleep falló: loop emitió tras invalidación")

    def test_concurrent_metrics_does_not_crash(self):
        """get_sid_metrics y get_global_metrics deben ser seguros mientras
        emisores concurrentes mutan el estado."""
        okult, _ = make_okult(max_buffer=500, fast_forward_threshold=100000)
        okult.mark_disconnect("sid-A")
        stop = threading.Event()

        def emitter():
            i = 0
            while not stop.is_set():
                okult.emit_vital("sid-A", "evt", {"n": i})
                i += 1

        def reader():
            while not stop.is_set():
                okult.get_sid_metrics("sid-A")
                okult.get_global_metrics()

        threads = [threading.Thread(target=emitter) for _ in range(3)]
        threads += [threading.Thread(target=reader) for _ in range(3)]
        for t in threads:
            t.start()
        time.sleep(0.1)
        stop.set()
        for t in threads:
            t.join()
        # Si llegamos aquí sin excepción, los locks funcionan.
        self.assertGreater(len(okult.buffers["sid-A"]) + okult.dropped_events["sid-A"], 0)


# --------------------------------------------------------- Cleanup AKE

class TestAutofagiaCleanup(unittest.TestCase):
    def test_cleanup_removes_expired_0_okult(self):
        okult, _ = make_okult(cleanup_ttl=0.05)
        okult.mark_disconnect("sid-A")
        okult.emit_vital("sid-A", "evt", {"n": 1})
        time.sleep(0.06)
        # Forzamos que last_seen NO se actualice (no llamamos emit_vital nuevo)
        # Sobreescribimos last_seen al pasado para evitar dependencia de sleep real
        okult.last_seen["sid-A"] = time.time() - 10.0
        n = okult.autofagia_cleanup()
        self.assertEqual(n, 1)
        self.assertNotIn("sid-A", okult.client_state)
        self.assertNotIn("sid-A", okult.buffers)
        self.assertNotIn("sid-A", okult.dropped_events)
        self.assertNotIn("sid-A", okult.last_seen)

    def test_cleanup_keeps_state_1(self):
        okult, _ = make_okult(cleanup_ttl=0.01)
        okult.mark_connect("sid-A")
        okult.last_seen["sid-A"] = time.time() - 10.0
        n = okult.autofagia_cleanup()
        self.assertEqual(n, 0)
        self.assertIn("sid-A", okult.client_state)

    def test_cleanup_keeps_recent_0_okult(self):
        okult, _ = make_okult(cleanup_ttl=3600)
        okult.mark_disconnect("sid-A")
        n = okult.autofagia_cleanup()
        self.assertEqual(n, 0)
        self.assertIn("sid-A", okult.client_state)


# ----------------------------------------------------------- Métricas

class TestMetrics(unittest.TestCase):
    def test_sid_metrics_basic(self):
        okult, _ = make_okult()
        okult.mark_disconnect("sid-A")
        okult.emit_vital("sid-A", "evt", {"n": 1})
        m = okult.get_sid_metrics("sid-A")
        self.assertEqual(m["sid"], "sid-A")
        self.assertEqual(m["state"], "0_okult")
        self.assertEqual(m["buffer_len"], 1)
        self.assertEqual(m["dropped_events"], 0)
        self.assertEqual(m["latent_charge"], 1)
        self.assertIsNotNone(m["last_seen"])

    def test_sid_metrics_unknown_sid(self):
        okult, _ = make_okult()
        m = okult.get_sid_metrics("nope")
        self.assertIsNone(m["state"])
        self.assertEqual(m["buffer_len"], 0)
        self.assertEqual(m["latent_charge"], 0)

    def test_global_metrics(self):
        okult, _ = make_okult(max_buffer=3, fast_forward_threshold=1000)
        okult.mark_connect("sid-A")
        okult.mark_disconnect("sid-B")
        for i in range(7):
            okult.emit_vital("sid-B", "evt", {"n": i})
        gm = okult.get_global_metrics()
        self.assertTrue(gm["enabled"])
        self.assertFalse(gm["started"])
        self.assertEqual(gm["total_sids"], 2)
        self.assertEqual(gm["active_sids"], 1)
        self.assertEqual(gm["latent_sids"], 1)
        self.assertEqual(gm["total_buffered"], 3)
        self.assertEqual(gm["total_dropped"], 4)


# ----------------------------------------------------- Flag OFF (passthrough)

class TestFlagOffBehavior(unittest.TestCase):
    def test_emit_vital_passes_through_when_disabled(self):
        okult, sio = make_okult(enabled=False)
        okult.mark_disconnect("sid-A")  # estado 0_okult pero flag OFF
        okult.emit_vital("sid-A", "evt", {"k": "v"})
        # Flag OFF: emite directo sin bufferizar
        self.assertEqual(len(sio.emitted), 1)
        self.assertEqual(sio.emitted[0]["event"], "evt")
        self.assertEqual(len(okult.buffers.get("sid-A", [])), 0)


# ------------------------------------------------------- Factory init

class TestFactory(unittest.TestCase):
    def test_factory_returns_okult(self):
        sio = FakeSocketIO()
        okult = init_okult_socket(sio, enabled=True, max_buffer=5,
                                  fast_forward_threshold=3, cleanup_ttl=10.0,
                                  pulse_interval=0.01)
        self.assertIsInstance(okult, OkultSocket)
        self.assertTrue(okult._started)

    def test_factory_does_not_start_when_disabled(self):
        sio = FakeSocketIO()
        okult = init_okult_socket(sio, enabled=False, max_buffer=5,
                                  fast_forward_threshold=3, cleanup_ttl=10.0,
                                  pulse_interval=0.01)
        self.assertFalse(okult._started)
        self.assertEqual(sio.bg_tasks, [])


# ------------------------------------------------------- list_sids (Fase 3 prep)

class TestListSids(unittest.TestCase):
    """Snapshot publico de sids — soporte para broadcast estructural (camino C)."""

    def test_empty_when_no_sids(self):
        okult, _ = make_okult()
        self.assertEqual(okult.list_sids(), [])

    def test_returns_all_sids_no_filter(self):
        okult, _ = make_okult()
        okult.mark_connect("sid-A")
        okult.mark_connect("sid-B")
        okult.mark_disconnect("sid-A")
        sids = okult.list_sids()
        self.assertEqual(set(sids), {"sid-A", "sid-B"})

    def test_filter_by_state_active(self):
        okult, _ = make_okult()
        okult.mark_connect("sid-A")
        okult.mark_connect("sid-B")
        okult.mark_disconnect("sid-A")
        self.assertEqual(okult.list_sids(state="1"), ["sid-B"])

    def test_filter_by_state_latent(self):
        okult, _ = make_okult()
        okult.mark_connect("sid-A")
        okult.mark_connect("sid-B")
        okult.mark_disconnect("sid-A")
        self.assertEqual(okult.list_sids(state="0_okult"), ["sid-A"])

    def test_returns_independent_copy(self):
        """Mutar la lista devuelta NO debe afectar el estado interno."""
        okult, _ = make_okult()
        okult.mark_connect("sid-A")
        snapshot = okult.list_sids()
        snapshot.append("sid-FAKE")
        self.assertEqual(okult.list_sids(), ["sid-A"])


if __name__ == "__main__":
    unittest.main()
