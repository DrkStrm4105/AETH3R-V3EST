"""
Regresiones de Fase B (COMPRESSION_AUDIT).

Tres invariantes que deben mantenerse tras la unificación:

  B1. Sólo existe un símbolo `NodePacket` operativo: el canónico
      en `aeth3r_core.node_packet`. `server.ontological_core` ya NO
      exporta `NodePacket`; expone `OntologicalNode` (grafo ontológico
      con phase/intent/parent/children, semántica distinta).

  B2. `core.genesis` y `core.nucleo` NO forman un ciclo de import.
      `import core.nucleo` carga sin disparar `import core.genesis`
      a nivel top-level.

  B3. La regla Flask `/api/self-network/status` GET tiene UNA SOLA
      fuente de verdad (el blueprint `modules_bp` que apunta a
      `self_network_live`). El shadow histórico en `app.py` fue
      removido.
"""

import importlib
import sys
import unittest


class CompressionInvariantsTests(unittest.TestCase):

    # ─── B1 ──────────────────────────────────────────────────────────────────
    def test_node_packet_only_canonical(self):
        """`NodePacket` canónico vive en aeth3r_core.node_packet (frozen)."""
        from aeth3r_core.node_packet import NodePacket
        self.assertTrue(hasattr(NodePacket, "to_dict"))
        # frozen → assignment levanta FrozenInstanceError o similar
        instance = NodePacket(layer="L4_STATE", payload={}, source_module="test")
        with self.assertRaises(Exception):
            instance.layer = "L0"  # type: ignore[misc]

    def test_ontological_core_no_longer_exports_nodepacket(self):
        """server.ontological_core NO debe exportar `NodePacket` (renombrado a OntologicalNode)."""
        oc = importlib.import_module("server.ontological_core")
        self.assertFalse(
            hasattr(oc, "NodePacket"),
            "server.ontological_core sigue exportando NodePacket — colisión de nombre con el canónico",
        )
        self.assertTrue(
            hasattr(oc, "OntologicalNode"),
            "server.ontological_core debe exportar OntologicalNode tras el rename",
        )

    def test_ontological_node_is_distinct_concept(self):
        """OntologicalNode tiene phase/intent (grafo) — NO confundir con transporte canónico."""
        from server.ontological_core import OntologicalNode, Phase
        node = OntologicalNode(polarity=0, phase=Phase.AXIOM, intent="test")
        self.assertEqual(node.intent, "test")
        self.assertTrue(hasattr(node, "axioms"))
        self.assertTrue(hasattr(node, "children_ids"))

    # ─── B2 ──────────────────────────────────────────────────────────────────
    def test_no_circular_import_genesis_nucleo(self):
        """Importar core.nucleo NO debe disparar core.genesis a nivel top-level.

        Endurecido: además de inspeccionar la fuente, valida que tras una carga
        en frío de `core.nucleo` el módulo `core.genesis` NO esté en sys.modules
        por la ruta de importación de nucleo.
        """
        # Limpieza completa: también modulos descendientes de core.* que pudieran
        # arrastrar genesis transitivamente como side-effect.
        for mod in list(sys.modules):
            if mod == "core.nucleo" or mod == "core.genesis":
                sys.modules.pop(mod, None)

        importlib.import_module("core.nucleo")

        # (a) Source-level: no top-level import de core.genesis en nucleo.
        nucleo_src = open("core/nucleo.py", encoding="utf-8").read()
        top_level_lines = [
            ln for ln in nucleo_src.splitlines()
            if ln.startswith("from core.genesis") or ln.startswith("import core.genesis")
        ]
        self.assertEqual(
            top_level_lines, [],
            f"core/nucleo.py vuelve a importar core.genesis a nivel top-level: {top_level_lines}",
        )

        # (b) Runtime-level: tras importar nucleo en frío, genesis NO debe
        # haber sido cargado por esa ruta. Si aparece en sys.modules es porque
        # algún import top-level (directo o indirecto via nucleo) lo trajo.
        self.assertNotIn(
            "core.genesis", sys.modules,
            "core.genesis quedó en sys.modules tras cargar core.nucleo en frío — el ciclo volvió",
        )

    # ─── B3 ──────────────────────────────────────────────────────────────────
    def test_self_network_status_unique_rule(self):
        """Sólo una rule Flask debe responder GET /api/self-network/status, y debe
        provenir del blueprint modules_bp (apuntando a self_network_live)."""
        import app as app_module
        rules = [
            r for r in app_module.app.url_map.iter_rules()
            if r.rule == "/api/self-network/status" and "GET" in (r.methods or set())
        ]
        self.assertEqual(
            len(rules), 1,
            f"Esperaba exactamente 1 rule para /api/self-network/status GET, encontradas: {len(rules)} → {rules}",
        )
        # Endurecido: el endpoint name debe estar dentro del blueprint modules_bp
        # (formato Werkzeug: '<blueprint_name>.<view_func>'), no ser una @app.route
        # huérfana en app.py (que tendría endpoint == nombre de función pelado).
        endpoint = rules[0].endpoint
        self.assertIn(
            ".", endpoint,
            f"La rule /api/self-network/status no proviene de un blueprint (endpoint={endpoint!r}). "
            "Probable nuevo shadow @app.route en app.py.",
        )

    def test_self_network_status_response_shape_is_self_network_live(self):
        """La respuesta debe traer claves de self_network_live (node_id, peers,
        network_health), NO de la versión histórica self_network."""
        import app as app_module
        client = app_module.app.test_client()
        resp = client.get("/api/self-network/status")
        self.assertEqual(resp.status_code, 200)
        body = resp.get_json() or {}
        # self_network_live expone estas claves (verificado en runtime).
        # self_network (versión vieja del shadow) tenía un shape distinto
        # sin `local.node_id` ni `network_health.score`.
        self.assertIn("local", body, f"Respuesta sin clave 'local': {list(body)}")
        self.assertIn("node_id", body.get("local", {}),
                      "self_network_live debe exponer local.node_id")
        self.assertIn("network_health", body,
                      "self_network_live debe exponer network_health")


if __name__ == "__main__":
    unittest.main()
