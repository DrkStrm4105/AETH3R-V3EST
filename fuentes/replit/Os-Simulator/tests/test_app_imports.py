"""
Smoke test: verifica que todos los imports críticos de app.py
se resuelven sin ImportError.

Si un refactor mueve un módulo sin actualizar la ruta de import,
este test falla inmediatamente en lugar de dejar que el servidor
arranque en modo roto.

Ejecutar:
    python3 -m unittest tests.test_app_imports -v
o via suite_completa:
    python3 -m unittest discover -s tests -p "test_*.py"
"""
import importlib
import unittest


CRITICAL_IMPORTS = [
    # (módulo, atributo_o_None)
    ("flask",                                    None),
    ("flask_cors",                               None),
    ("flask_socketio",                           None),
    ("core.nucleo",                              "DeterministicAgent"),
    ("aeth3r_os.boot",                           "Aeth3RSystem"),
    ("core.data.memoria",                        "MemoriaTernaria"),
    ("core.qml.quantum_circuit",                 "QuantumCircuit"),
    ("core.qml.quantum_circuit",                 "TernaryQubit"),
    ("core.qml.trainer",                         "QuantumTrainer"),
    ("core.qml.trainer",                         "QuantumDataset"),
    ("core.qml_node",                            "qml_observer"),
    ("core.socket_events",                       "init_socketio"),
    ("core.socket_events",                       "emit_pulse"),
    ("core.socket_events",                       "emit_dream_update"),
    ("server.okult_net",                         "OkultSocket"),
    ("server.okult_net",                         "OKULT_SOCKET_ENABLED"),
    ("core.cognitive.fractal_tape",              "get_fractal_tape"),
    ("core.physics.gml_parser",                 "GMLParser"),
    ("core.economic.mpqc_controller",           "get_mpqc"),
    ("server.auth",                              "init_auth"),
    ("server.auth",                              "check_auth_before_request"),
    ("server.auth",                              "require_auth"),
    ("server.auth",                              "validate_ws_token"),
    ("server.event_bus",                         "event_bus"),
    ("aeth3r_core.node_packet",                 "NodePacket"),
    ("aeth3r_core.fit_gml_audit",               "init_fit_gml_audit"),
    ("aeth3r_core.fit_gml_audit",               "get_audit_status"),
    # blueprints
    ("server.blueprints.ecosystem_bp",          "bp"),
    ("server.blueprints.omega_bp",              "bp"),
    ("server.blueprints.bnx_crystal_bp",        "bp"),
    ("server.blueprints.kernel_bp",             "bp"),
    ("server.blueprints.persistence_bp",        "bp"),
    ("server.blueprints.modules_bp",            "bp"),
    ("server.blueprints.ai_layers_bp",          "bp"),
    ("server.blueprints.quantum_market_bp",     "bp"),
]


class TestAppImports(unittest.TestCase):
    """Cada import crítico de app.py debe resolverse sin error."""

    def _check(self, module_name: str, attr: str | None) -> None:
        try:
            mod = importlib.import_module(module_name)
        except ImportError as exc:
            self.fail(
                f"ImportError al cargar '{module_name}': {exc}\n"
                f"  → Revisa si el módulo fue movido o renombrado."
            )
        if attr is not None:
            self.assertTrue(
                hasattr(mod, attr),
                f"'{module_name}' no expone el atributo '{attr}'. "
                f"¿Fue renombrado o eliminado?"
            )


def _make_test(module_name: str, attr):
    """Fábrica de métodos de test individuales (un test por entrada)."""
    safe = (module_name + ("." + attr if attr else "")).replace(".", "_")

    def test_method(self):
        self._check(module_name, attr)

    test_method.__name__ = f"test_import_{safe}"
    test_method.__doc__ = (
        f"Import smoke: {module_name}"
        + (f".{attr}" if attr else "")
    )
    return test_method.__name__, test_method


# Generar dinámicamente un método de test por entrada de CRITICAL_IMPORTS
for _mod, _attr in CRITICAL_IMPORTS:
    _name, _fn = _make_test(_mod, _attr)
    setattr(TestAppImports, _name, _fn)


if __name__ == "__main__":
    unittest.main()
