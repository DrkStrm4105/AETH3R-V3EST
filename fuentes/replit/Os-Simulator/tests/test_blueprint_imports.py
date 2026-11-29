"""
Smoke test: verifica que los imports transitivos de cada blueprint
se resuelven sin ImportError.

Problema que cubre:
    Los blueprints cargan sus dependencias internas de forma lazy (dentro de
    los handlers, en bloques try/except).  Si un módulo interno se rompe, el
    servidor arranca igual, pero el endpoint devuelve 500 silencioso en la
    primera petición real.  Este test importa explícitamente esos módulos para
    que el error aparezca en tiempo de test, no en producción.

Ejecutar:
    python3 -m unittest tests.test_blueprint_imports -v
o via suite_completa:
    python3 -m unittest discover -s tests -p "test_*.py"
"""
import importlib
import unittest


# ---------------------------------------------------------------------------
# Módulos a verificar
#
# Formato: (módulo, atributo_o_None)
#   - La entrada con atributo=None verifica sólo que el módulo se importa.
#   - Con atributo, verifica además que el objeto existe en el módulo.
#
# Organizado por blueprint de origen para facilitar el mantenimiento.
# ---------------------------------------------------------------------------

BLUEPRINT_TRANSITIVE_IMPORTS = [
    # ── Los propios módulos de blueprint (ya en test_app_imports, duplicados
    #    aquí intencionalmente para mantener este archivo autocontenido) ──────
    ("server.blueprints.ai_layers_bp",      "bp"),
    ("server.blueprints.bnx_crystal_bp",    "bp"),
    ("server.blueprints.ecosystem_bp",      "bp"),
    ("server.blueprints.kernel_bp",         "bp"),
    ("server.blueprints.modules_bp",        "bp"),
    ("server.blueprints.omega_bp",          "bp"),
    ("server.blueprints.persistence_bp",    "bp"),
    ("server.blueprints.quantum_market_bp", "bp"),

    # ── ai_layers_bp ─────────────────────────────────────────────────────────
    ("server.ai_layer_registry",            "get_full_map"),
    ("server.ai_layer_registry",            "get_consciousness_score"),
    ("server.ai_layer_registry",            "get_system_status"),
    ("server.ai_layer_registry",            "LAYER_AI_BINDING"),
    ("server.ai_layer_registry",            "AI_LEVELS"),
    ("server.ai_layer_registry",            "mark_layer_active"),
    ("server.ai_layer_registry",            "mark_layer_idle"),   # line 39 multi-import
    ("server.ai_layer_registry",            "_layer_activity"),
    ("server.self_network_live",            "get_self_network"),
    # third-party / stdlib lazy imports (requests, json, random, decimal) are
    # intentionally excluded: they belong to the Python / OS environment, not
    # to this repo's module graph.  A missing stdlib module would fail many
    # other tests long before it reached this one.

    # ── bnx_crystal_bp ───────────────────────────────────────────────────────
    ("server.event_bus",                    "event_bus"),
    ("aeth3r_core.aeth3r_genesis",          "get_genesis"),
    ("aeth3r_core.time_crystal",            "get_time_crystal"),
    ("aeth3r_core.datakai",                 "get_datakai"),
    ("server.omega_vortex",                 "get_omega_vortex"),

    # ── ecosystem_bp ─────────────────────────────────────────────────────────
    ("server.aether_ecosystem",             "get_ecosystem_status"),
    ("server.aether_ecosystem",             "ecosystem_step"),
    ("server.aether_ecosystem",             "ecosystem_run"),
    ("server.aether_ecosystem",             "get_delta_v_ranking"),
    ("server.aether_ecosystem",             "get_witness"),
    ("server.aether_ecosystem",             "inject_perturbation"),

    # ── kernel_bp ────────────────────────────────────────────────────────────
    ("aeth3r_core.aether_kernel_unified",   "get_unified_kernel"),

    # ── modules_bp ───────────────────────────────────────────────────────────
    ("server.module_registry",              "get_registry_status"),
    ("server.module_registry",              "get_module_snapshot"),
    ("server.module_registry",              "get_flow_controller"),
    ("server.module_registry",              "get_ternary_core"),
    ("server.module_registry",              "get_ethics_core"),
    ("server.module_registry",              "get_singularity_portal"),
    ("server.module_registry",              "get_constitution_validator"),
    ("server.module_registry",              "emit_module_heartbeat"),
    ("server.emergence_engine",             "get_automaton"),

    # ── omega_bp ─────────────────────────────────────────────────────────────
    ("server.omega_vortex",                 "get_omega_dashboard"),
    ("server.omega_vortex",                 "omega_heartbeat"),
    ("server.omega_vortex",                 "get_omega_portfolio"),
    ("server.omega_vortex",                 "get_omega_valuation"),

    # ── quantum_market_bp ────────────────────────────────────────────────────
    ("aeth3r_core.L7_state.intellectual_portfolio", "get_intellectual_portfolio"),
    ("aeth3r_core.L7_state.intellectual_portfolio", "LicenseType"),  # line 87 multi-import
    ("aeth3r_core.L4_swarm.quantum_market",         "get_quantum_market"),
]


class TestBlueprintImports(unittest.TestCase):
    """Cada import transitivo de los blueprints debe resolverse sin error."""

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
        f"Blueprint transitive import: {module_name}"
        + (f".{attr}" if attr else "")
    )
    return test_method.__name__, test_method


# Generar dinámicamente un método de test por entrada
for _mod, _attr in BLUEPRINT_TRANSITIVE_IMPORTS:
    _name, _fn = _make_test(_mod, _attr)
    setattr(TestBlueprintImports, _name, _fn)


if __name__ == "__main__":
    unittest.main()
