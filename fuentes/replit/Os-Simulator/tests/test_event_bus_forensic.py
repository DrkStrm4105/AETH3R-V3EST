"""
G6Gem-02 — Forensic Bus Hardening (G6GEM-02-Φ-001).

Falsadores del registro inmutable de `_event_log`:
FB1  mutar el data tras emit no altera la evidencia registrada
FB2  un subscriber que muta event.data no altera la evidencia registrada
FB3  data_keys de la evidencia = claves al momento del emit (regresión)

Frase de pared: si el bus recuerda por referencia, no recuerda.
"""

import unittest

from server.event_bus import EventBus


class TestForensicBusHardening(unittest.TestCase):
    def setUp(self):
        self.bus = EventBus()  # singleton
        self._tipos = (
            "test.forensic.fb1", "test.forensic.fb2",
            "test.forensic.fb3", "test.forensic.fb4",
        )

    def tearDown(self):
        # no contaminar el singleton para otros tests
        for t in self._tipos:
            self.bus._subscribers.pop(t, None)

    def test_fb1_mutar_data_tras_emit_no_altera_evidencia(self):
        data = {"nested": {"v": "original"}, "n": 1}
        self.bus.emit("test.forensic.fb1", data, source="test")
        logged = self.bus._event_log[-1]
        # mutación posterior del emisor (anidada + raíz)
        data["nested"]["v"] = "TAMPERED"
        data["inyectada"] = "x"
        self.assertEqual(logged.data["nested"]["v"], "original")
        self.assertNotIn("inyectada", logged.data)

    def test_fb2_subscriber_mutador_no_altera_evidencia(self):
        def mutador(ev):
            ev.data["nested"]["v"] = "TAMPERED_BY_SUB"
            ev.data["sub_inyectada"] = "y"

        self.bus.subscribe("test.forensic.fb2", mutador)
        data = {"nested": {"v": "original"}}
        self.bus.emit("test.forensic.fb2", data, source="test")
        logged = self.bus._event_log[-1]
        self.assertEqual(logged.data["nested"]["v"], "original")
        self.assertNotIn("sub_inyectada", logged.data)

    def test_fb3_data_keys_estables(self):
        data = {"a": 1, "b": {"c": 2}}
        self.bus.emit("test.forensic.fb3", data, source="test")
        logged = self.bus._event_log[-1]
        self.assertEqual(set(logged.data.keys()), {"a", "b"})

    def test_fb4_degradacion_a_shallow_declara_metrica(self):
        # payload que rompe deepcopy Y json (default=str): fuerza fallback shallow.
        class Bomba:
            def __deepcopy__(self, memo):
                raise RuntimeError("no deepcopy")

            def __repr__(self):
                raise RuntimeError("no repr")

        before = self.bus._metrics["snapshot_degraded"]
        self.bus.emit("test.forensic.fb4", {"x": Bomba()}, source="test")
        after = self.bus._metrics["snapshot_degraded"]
        # la degradación se DECLARA, no se finge inmunidad profunda
        self.assertEqual(after, before + 1)
        logged = self.bus._event_log[-1]
        self.assertIn("x", logged.data)


if __name__ == "__main__":
    unittest.main(verbosity=2)
