"""
Falsadores F1-F9 del G6GemAdapter (G6GEM-Φ-001).

F1  identidad invariante al canal
F2  no escribe disco / no storage/
F3  no ejecuta intención (sólo valida + construye + 1 emit)
F4  origin preservado pero neutro respecto al id
F5  rechazo limpio (no-dict => error tipificado, no excepción)
F6  sin uuid4 (id reproducible por contenido)
F7  anti-colapso semántico (distinto contenido => distinto id)
F8  preservación lossless del sobre
F9  invariancia por orden de claves anidadas
"""

import copy
import unittest
from unittest import mock

from aeth3r_core.ingress.g6gem_adapter import adapt_g6gem, INGRESS_EVENT


class FakeBus:
    """Bus de prueba: registra los emit sin tocar el singleton real."""

    def __init__(self):
        self.emits = []

    def emit(self, event_type, data=None, source="system"):
        self.emits.append({"type": event_type, "data": data, "source": source})


def make_envelope(**over):
    env = {
        "protocol": "G6Gem",
        "version": "0.1",
        "packet_type": "embajada",
        "root_id": "X4-0Z",
        "origin": {"system": "replit", "node": "n1", "timestamp": "2026-06-08T00:00:00Z"},
        "intent": {"verb": "register", "domain": "patent", "target": "asset-1", "priority": 1},
        "payload": {"text": "hola"},
        "context": {"project": "aeth3r", "module": "ingress", "mode": "test"},
        "validation": {"signature_mode": "none", "checksum": "abc"},
        "return": {"expected_output": "ack", "log_required": True},
    }
    env.update(over)
    return env


def emitted_packet(bus):
    """Extrae el NodePacket (dict) del último emit del FakeBus."""
    return bus.emits[-1]["data"]["node_packet"]


class TestG6GemAdapterHappyPath(unittest.TestCase):
    def test_ok_basico(self):
        bus = FakeBus()
        res = adapt_g6gem(make_envelope(), bus=bus)
        self.assertTrue(res["ok"])
        self.assertEqual(res["emitted_event"], INGRESS_EVENT)
        self.assertEqual(res["root_id"], "X4-0Z")
        self.assertTrue(res["packet_id"])
        self.assertEqual(len(bus.emits), 1)

    def test_acepta_dict_y_str_mismo_id(self):
        import json
        env = make_envelope()
        bus1, bus2 = FakeBus(), FakeBus()
        r_dict = adapt_g6gem(env, bus=bus1)
        r_str = adapt_g6gem(json.dumps(env), bus=bus2)
        self.assertEqual(r_dict["packet_id"], r_str["packet_id"])

    def test_layer_source_correlation(self):
        bus = FakeBus()
        adapt_g6gem(make_envelope(), bus=bus)
        np = emitted_packet(bus)
        self.assertEqual(np["layer"], "L5_API")
        self.assertEqual(np["source_module"], "g6gem_adapter")
        self.assertEqual(np["correlation_id"], "X4-0Z")


class TestF1_InvarianteAlCanal(unittest.TestCase):
    def test_mismo_id_distinto_canal(self):
        a = make_envelope(origin={"system": "gmail", "node": "g", "timestamp": "t1"})
        b = make_envelope(origin={"system": "vscode", "node": "v", "timestamp": "t2"})
        ra = adapt_g6gem(a, bus=FakeBus())
        rb = adapt_g6gem(b, bus=FakeBus())
        self.assertEqual(ra["packet_id"], rb["packet_id"])

    def test_version_packet_type_return_no_afectan_id(self):
        base = adapt_g6gem(make_envelope(), bus=FakeBus())["packet_id"]
        otro = adapt_g6gem(
            make_envelope(packet_type="otra", **{"return": {"expected_output": "x"}}),
            bus=FakeBus(),
        )["packet_id"]
        self.assertEqual(base, otro)


class TestF4_OriginNeutroYPreservado(unittest.TestCase):
    def test_origin_preservado_en_payload(self):
        bus = FakeBus()
        adapt_g6gem(make_envelope(), bus=bus)
        np = emitted_packet(bus)
        self.assertEqual(np["payload"]["origin"]["system"], "replit")

    def test_origin_no_cambia_id(self):
        base = adapt_g6gem(make_envelope(), bus=FakeBus())["packet_id"]
        cambiado = adapt_g6gem(
            make_envelope(origin={"system": "marte"}), bus=FakeBus()
        )["packet_id"]
        self.assertEqual(base, cambiado)


class TestF7_AntiColapso(unittest.TestCase):
    def setUp(self):
        self.base = adapt_g6gem(make_envelope(), bus=FakeBus())["packet_id"]

    def test_root_id_cambia_id(self):
        otro = adapt_g6gem(make_envelope(root_id="OTRA-RAIZ"), bus=FakeBus())["packet_id"]
        self.assertNotEqual(self.base, otro)

    def test_intent_cambia_id(self):
        otro = adapt_g6gem(
            make_envelope(intent={"verb": "delete"}), bus=FakeBus()
        )["packet_id"]
        self.assertNotEqual(self.base, otro)

    def test_context_cambia_id(self):
        otro = adapt_g6gem(
            make_envelope(context={"project": "otro"}), bus=FakeBus()
        )["packet_id"]
        self.assertNotEqual(self.base, otro)

    def test_content_cambia_id(self):
        otro = adapt_g6gem(
            make_envelope(payload={"text": "adios"}), bus=FakeBus()
        )["packet_id"]
        self.assertNotEqual(self.base, otro)


class TestF8_Lossless(unittest.TestCase):
    def test_todos_los_campos_preservados(self):
        bus = FakeBus()
        adapt_g6gem(make_envelope(), bus=bus)
        p = emitted_packet(bus)["payload"]
        for k in ("intent", "context", "content", "origin", "validation",
                  "g6gem_version", "packet_type", "return", "root_id"):
            self.assertIn(k, p)
        self.assertEqual(p["packet_type"], "embajada")
        self.assertEqual(p["g6gem_version"], "0.1")


class TestF9_OrdenDeClaves(unittest.TestCase):
    def test_reordenar_claves_anidadas_mismo_id(self):
        a = make_envelope(intent={"verb": "x", "domain": "y", "priority": 1})
        b = make_envelope(intent={"priority": 1, "domain": "y", "verb": "x"})
        ra = adapt_g6gem(a, bus=FakeBus())["packet_id"]
        rb = adapt_g6gem(b, bus=FakeBus())["packet_id"]
        self.assertEqual(ra, rb)


class TestF6_Determinista(unittest.TestCase):
    def test_dos_llamadas_mismo_id(self):
        env = make_envelope()
        r1 = adapt_g6gem(copy.deepcopy(env), bus=FakeBus())["packet_id"]
        r2 = adapt_g6gem(copy.deepcopy(env), bus=FakeBus())["packet_id"]
        self.assertEqual(r1, r2)


class TestF5_RechazoLimpio(unittest.TestCase):
    def test_intent_no_dict(self):
        self.assertEqual(
            adapt_g6gem(make_envelope(intent="x"), bus=FakeBus()),
            {"ok": False, "error": "intent_no_dict"},
        )

    def test_context_no_dict(self):
        self.assertEqual(
            adapt_g6gem(make_envelope(context=["x"]), bus=FakeBus())["error"],
            "context_no_dict",
        )

    def test_payload_no_dict(self):
        self.assertEqual(
            adapt_g6gem(make_envelope(payload="x"), bus=FakeBus())["error"],
            "payload_no_dict",
        )

    def test_protocolo_no_permitido(self):
        self.assertEqual(
            adapt_g6gem(make_envelope(protocol="X"), bus=FakeBus())["error"],
            "protocolo_no_permitido",
        )

    def test_version_no_permitida_y_rechazo_0_1_B(self):
        self.assertEqual(
            adapt_g6gem(make_envelope(version="0.2"), bus=FakeBus())["error"],
            "version_no_permitida",
        )
        self.assertEqual(
            adapt_g6gem(make_envelope(version="0.1-B"), bus=FakeBus())["error"],
            "version_no_permitida",
        )

    def test_falta_root_id(self):
        self.assertEqual(
            adapt_g6gem(make_envelope(root_id=""), bus=FakeBus())["error"],
            "falta_root_id",
        )

    def test_json_invalido(self):
        self.assertEqual(
            adapt_g6gem("{no es json", bus=FakeBus())["error"], "json_invalido"
        )
        self.assertEqual(adapt_g6gem(123, bus=FakeBus())["error"], "json_invalido")

    def test_contenido_no_serializable(self):
        env = make_envelope(payload={"x": {1, 2, 3}})  # set no es JSON-serializable
        self.assertEqual(
            adapt_g6gem(env, bus=FakeBus())["error"], "contenido_no_serializable"
        )

    def test_no_lanza_y_no_emite_en_rechazo(self):
        bus = FakeBus()
        adapt_g6gem(make_envelope(protocol="X"), bus=bus)
        self.assertEqual(len(bus.emits), 0)


class TestF3_SoloEmite(unittest.TestCase):
    def test_exactamente_un_emit(self):
        bus = FakeBus()
        adapt_g6gem(make_envelope(), bus=bus)
        self.assertEqual(len(bus.emits), 1)
        self.assertEqual(bus.emits[0]["type"], INGRESS_EVENT)
        self.assertEqual(bus.emits[0]["source"], "g6gem_adapter")


class TestF2_NoEscribeDisco(unittest.TestCase):
    def test_no_open_ni_makedirs(self):
        import os
        bus = FakeBus()
        with mock.patch("builtins.open", side_effect=AssertionError("escribió disco")), \
             mock.patch.object(os, "makedirs", side_effect=AssertionError("creó dir")):
            res = adapt_g6gem(make_envelope(), bus=bus)
        self.assertTrue(res["ok"])


class TestDefaultBusEsSingleton(unittest.TestCase):
    def test_emite_al_event_bus_real(self):
        from server.event_bus import event_bus
        adapt_g6gem(make_envelope(root_id="SINGLETON-TEST"), bus=None)
        recientes = event_bus.get_recent_events(limit=10, event_type=INGRESS_EVENT)
        self.assertTrue(any(e["source"] == "g6gem_adapter" for e in recientes))


class TestInmutabilidadForense(unittest.TestCase):
    """La evidencia emitida no se reescribe si el sobre original muta después."""

    def test_mutar_intent_tras_ingreso_no_altera_evidencia(self):
        bus = FakeBus()
        env = make_envelope()
        adapt_g6gem(env, bus=bus)
        env["intent"]["verb"] = "TAMPERED"
        emitido = emitted_packet(bus)["payload"]["intent"]["verb"]
        self.assertEqual(emitido, "register")

    def test_mutar_content_tras_ingreso_no_altera_evidencia(self):
        bus = FakeBus()
        env = make_envelope()
        adapt_g6gem(env, bus=bus)
        env["payload"]["text"] = "TAMPERED"
        self.assertEqual(emitted_packet(bus)["payload"]["content"]["text"], "hola")

    def test_mutar_origin_tras_ingreso_no_altera_evidencia(self):
        bus = FakeBus()
        env = make_envelope()
        adapt_g6gem(env, bus=bus)
        env["origin"]["system"] = "TAMPERED"
        self.assertEqual(emitted_packet(bus)["payload"]["origin"]["system"], "replit")

    def test_mutar_context_tras_ingreso_no_altera_evidencia(self):
        bus = FakeBus()
        env = make_envelope()
        adapt_g6gem(env, bus=bus)
        env["context"]["project"] = "TAMPERED"
        self.assertEqual(emitted_packet(bus)["payload"]["context"]["project"], "aeth3r")

    def test_mutar_validation_tras_ingreso_no_altera_evidencia(self):
        bus = FakeBus()
        env = make_envelope()
        adapt_g6gem(env, bus=bus)
        env["validation"]["checksum"] = "TAMPERED"
        self.assertEqual(emitted_packet(bus)["payload"]["validation"]["checksum"], "abc")

    def test_mutar_return_tras_ingreso_no_altera_evidencia(self):
        bus = FakeBus()
        env = make_envelope()
        adapt_g6gem(env, bus=bus)
        env["return"]["expected_output"] = "TAMPERED"
        self.assertEqual(emitted_packet(bus)["payload"]["return"]["expected_output"], "ack")


if __name__ == "__main__":
    unittest.main(verbosity=2)
