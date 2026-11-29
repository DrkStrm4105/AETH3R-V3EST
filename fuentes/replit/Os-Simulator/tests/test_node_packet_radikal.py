"""
Tests del Camino 2a: proyección NodePacket → Radikal A_∅ con P2 (triadic flow).

Verifica:
  1. Determinismo (mismo packet → mismo Radikal SIEMPRE).
  2. Proyección de capa al componente observable `a`.
  3. Extracción explícita desde payload triadic (claves canónicas + aliases).
  4. Derivación determinista desde packet_id cuando no hay claves triadic.
  5. radical_signature() devuelve (Q, L) consistentes con el Radikal.
  6. is_singular() detecta packets en el cono {a²+c² = b²}.
  7. Caso de uso real: terna de packets cuyo asociador no es nulo
     (la "torsión geométrica" entre tres eventos).
  8. REGRESIÓN DE AISLAMIENTO: NodePacket NO importa radikal_algebra a
     nivel de módulo. El desacoplamiento es invariante del proyecto.
"""
from __future__ import annotations

import ast
import unittest
from pathlib import Path

from aeth3r_core.node_packet import NodePacket
from aeth3r_core.radikal_algebra import Radikal


def R(*coords) -> Radikal:
    """Helper: construye un Radikal desde coords sueltas."""
    return Radikal(*coords)


ONE = Radikal.basis("1")
E1 = Radikal.basis("e1")
E2 = Radikal.basis("e2")
E3 = Radikal.basis("e3")


# ──────────────────────────────────────────────────────────────────────────
class DeterminismTests(unittest.TestCase):
    """Mismo packet → mismo Radikal, siempre."""

    def test_same_packet_same_radikal(self):
        p1 = NodePacket(
            layer="L4_STATE",
            source_module="test",
            payload={"polarity_pos": 0.5, "polarity_neg": -0.3, "polarity_lat": 0.1},
        )
        p2 = NodePacket(
            layer="L4_STATE",
            source_module="test",
            payload={"polarity_pos": 0.5, "polarity_neg": -0.3, "polarity_lat": 0.1},
        )
        self.assertEqual(p1.packet_id, p2.packet_id)
        self.assertEqual(p1.to_radikal(), p2.to_radikal())

    def test_derived_packet_is_also_deterministic(self):
        """Sin claves triadic, la derivación desde packet_id sigue siendo
        determinista — no hay aleatoriedad oculta."""
        p1 = NodePacket(layer="L2_PAGES", source_module="x", payload={"any": "data"})
        p2 = NodePacket(layer="L2_PAGES", source_module="x", payload={"any": "data"})
        self.assertEqual(p1.to_radikal(), p2.to_radikal())


# ──────────────────────────────────────────────────────────────────────────
class LayerProjectionTests(unittest.TestCase):
    """`a` = índice de la capa, los 8 estratos son distinguibles."""

    def test_all_eight_layers_distinct_a(self):
        layers = [
            "L0_ASSETS", "L1_STYLE", "L2_PAGES", "L3_COMPONENTS",
            "L4_STATE", "L5_API", "L6_BACKEND", "L7_METAKERNEL",
        ]
        a_values = []
        for i, lyr in enumerate(layers):
            pkt = NodePacket(
                layer=lyr, source_module="t",
                payload={"polarity_pos": 0, "polarity_neg": 0, "polarity_lat": 0},
            )
            R_pkt = pkt.to_radikal()
            self.assertEqual(R_pkt.a, float(i),
                             f"layer {lyr} debería mapear a a={i}, dio a={R_pkt.a}")
            a_values.append(R_pkt.a)
        self.assertEqual(len(set(a_values)), 8, "los 8 layers deben dar a's distintos")


# ──────────────────────────────────────────────────────────────────────────
class ExplicitTriadicPayloadTests(unittest.TestCase):
    """Si el payload trae las claves canónicas, se usan literalmente."""

    def test_canonical_keys_used_literally(self):
        pkt = NodePacket(
            layer="L4_STATE", source_module="t",
            payload={"polarity_pos": 0.7, "polarity_neg": -0.4, "polarity_lat": 0.25},
        )
        rad = pkt.to_radikal()
        self.assertAlmostEqual(rad.b, 0.7, places=9)
        self.assertAlmostEqual(rad.c, -0.4, places=9)
        self.assertAlmostEqual(rad.d, 0.25, places=9)

    def test_ternary_aliases_also_work(self):
        """Aliases '+1', '-1', '0' equivalentes a polarity_*."""
        pkt = NodePacket(
            layer="L4_STATE", source_module="t",
            payload={"+1": 0.7, "-1": -0.4, "0": 0.25},
        )
        rad = pkt.to_radikal()
        self.assertAlmostEqual(rad.b, 0.7, places=9)
        self.assertAlmostEqual(rad.c, -0.4, places=9)
        self.assertAlmostEqual(rad.d, 0.25, places=9)

    def test_d_can_be_negative(self):
        """Componente nilpotente d preserva signo (no se fuerza a |d|)."""
        pkt = NodePacket(
            layer="L0_ASSETS", source_module="t",
            payload={"polarity_pos": 0, "polarity_neg": 0, "polarity_lat": -0.9},
        )
        rad = pkt.to_radikal()
        self.assertAlmostEqual(rad.d, -0.9, places=9)
        # Pero la firma latente L = |d| sí debe ser positiva
        Q, L = pkt.radical_signature()
        self.assertAlmostEqual(L, 0.9, places=9)


# ──────────────────────────────────────────────────────────────────────────
class DerivedPayloadTests(unittest.TestCase):
    """Sin claves triadic, deriva del packet_id sin inventar semántica."""

    def test_derived_values_in_unit_intervals(self):
        pkt = NodePacket(
            layer="L3_COMPONENTS", source_module="anon",
            payload={"foo": "bar", "n": 42},
        )
        rad = pkt.to_radikal()
        self.assertGreaterEqual(rad.b, -1.0); self.assertLessEqual(rad.b, 1.0)
        self.assertGreaterEqual(rad.c, -1.0); self.assertLessEqual(rad.c, 1.0)
        self.assertGreaterEqual(rad.d, -1.0); self.assertLessEqual(rad.d, 1.0)

    def test_different_payloads_yield_different_radikals_in_practice(self):
        """No es garantía teórica (es un hash de 16 bytes proyectado a 6),
        pero en muestreos pequeños debe haber separación."""
        radikals = set()
        for i in range(50):
            pkt = NodePacket(
                layer="L4_STATE", source_module="t", payload={"i": i},
            )
            r = pkt.to_radikal()
            radikals.add((round(r.b, 6), round(r.c, 6), round(r.d, 6)))
        self.assertGreater(len(radikals), 40,
                           "50 payloads distintos deberían dar al menos 40 Radikals distintos")


# ──────────────────────────────────────────────────────────────────────────
class RadicalSignatureTests(unittest.TestCase):
    """`radical_signature()` devuelve (Q, L) coherentes con el Radikal."""

    def test_signature_matches_radikal_components(self):
        pkt = NodePacket(
            layer="L5_API", source_module="t",
            payload={"polarity_pos": 0.6, "polarity_neg": 0.2, "polarity_lat": -0.4},
        )
        rad = pkt.to_radikal()
        Q, L = pkt.radical_signature()
        self.assertAlmostEqual(Q, rad.quadratic_form(), places=9)
        self.assertAlmostEqual(L, abs(rad.d), places=9)

    def test_signature_is_two_floats(self):
        pkt = NodePacket(layer="L4_STATE", source_module="t", payload={})
        sig = pkt.radical_signature()
        self.assertIsInstance(sig, tuple)
        self.assertEqual(len(sig), 2)
        self.assertIsInstance(sig[0], float)
        self.assertIsInstance(sig[1], float)


# ──────────────────────────────────────────────────────────────────────────
class SingularPacketTests(unittest.TestCase):
    """Detección de packets que caen en el cono singular {a²+c² = b²}."""

    def test_constructed_singular_packet(self):
        """Construyo a propósito un packet con a²+c²=b²: layer L0 (a=0),
        c=0, b=anything → singular."""
        # L0 → a = 0; payload con b=1, c=0, d arbitrario → a²+c² = 0+0 = 0
        # b² = 1. NO singular (0 ≠ 1).
        # Necesito a²+c² == b². Tomo L1 (a=1), c=0, b=±1 → 1+0 == 1. Singular.
        pkt = NodePacket(
            layer="L1_STYLE", source_module="t",
            payload={"polarity_pos": 1.0, "polarity_neg": 0.0, "polarity_lat": 0.5},
        )
        self.assertTrue(pkt.is_singular(),
                        "packet con a=1,b=1,c=0 debería caer en el cono singular")
        Q, _ = pkt.radical_signature()
        self.assertAlmostEqual(Q, 0.0, places=9)

    def test_ordinary_packet_is_invertible(self):
        """Un packet 'genérico' no singular."""
        pkt = NodePacket(
            layer="L4_STATE", source_module="t",
            payload={"polarity_pos": 0.3, "polarity_neg": 0.5, "polarity_lat": 0.2},
        )
        # a=4, b=0.3, c=0.5, d=0.2 → a²+c² = 16+0.25 = 16.25; b² = 0.09 → ≠
        self.assertFalse(pkt.is_singular())

    def test_metakernel_zero_polarity_is_singular_when_b_eq_a(self):
        """L7 (a=7), si payload da b=7, c=0 → 49+0 = 49 = b². Singular."""
        pkt = NodePacket(
            layer="L7_METAKERNEL", source_module="t",
            payload={"polarity_pos": 7.0, "polarity_neg": 0.0, "polarity_lat": 0.0},
        )
        self.assertTrue(pkt.is_singular())


# ──────────────────────────────────────────────────────────────────────────
class TorsionBetweenPacketsTests(unittest.TestCase):
    """Caso de uso real: tres packets consecutivos cuyo asociador NO es 0.

    Esta es la primera verificación funcional de que la proyección 2a
    expone la no-asociatividad de A_∅ como una propiedad de TERNAS de
    eventos del sistema, no solo de elementos abstractos del álgebra.
    """

    def test_three_packets_with_nonzero_associator(self):
        # Construyo tres packets que mapean a (e1, e1, e2): asociador clásico
        # A(e1, e1, e2) = e2 - e3 (verificado en tests de A_∅).
        # Para conseguir Radikal exactamente = e1, necesito a=0, b=1, c=0, d=0.
        # → layer L0 (a=0), polarity_pos=1, neg=0, lat=0.
        e1_pkt_1 = NodePacket(
            layer="L0_ASSETS", source_module="t",
            payload={"polarity_pos": 1, "polarity_neg": 0, "polarity_lat": 0,
                     "tag": "first"},
        )
        e1_pkt_2 = NodePacket(
            layer="L0_ASSETS", source_module="t",
            payload={"polarity_pos": 1, "polarity_neg": 0, "polarity_lat": 0,
                     "tag": "second"},
        )
        # e2 → a=0, b=0, c=1, d=0
        e2_pkt = NodePacket(
            layer="L0_ASSETS", source_module="t",
            payload={"polarity_pos": 0, "polarity_neg": 1, "polarity_lat": 0,
                     "tag": "third"},
        )

        X = e1_pkt_1.to_radikal()
        Y = e1_pkt_2.to_radikal()
        Z = e2_pkt.to_radikal()

        # Los Radikals sí coinciden con los basis (mismo a,b,c,d)
        self.assertEqual(X, E1)
        self.assertEqual(Y, E1)
        self.assertEqual(Z, E2)

        # Asociador A(X,Y,Z) = (X·Y)·Z - X·(Y·Z) debería ser e2 - e3
        A = X.associator(Y, Z)
        expected = R(0, 0, 1, -1)  # e2 - e3
        self.assertTrue(A.is_close(expected),
                        f"asociador entre tres packets debería ser e2-e3, dio {A}")


# ──────────────────────────────────────────────────────────────────────────
class KernelIndependenceRegressionTest(unittest.TestCase):
    """REGRESIÓN: el grafo de imports a tiempo de import de NodePacket
    NO debe contener radikal_algebra. El acoplamiento es estrictamente
    runtime y solo cuando se invocan to_radikal/radical_signature/
    is_singular.

    Esta prueba cubre:
      - imports a nivel de módulo (`from aeth3r_core.radikal_algebra import X`)
      - imports rebrandeados (`from aeth3r_core import radikal_algebra`)
      - imports directos (`import aeth3r_core.radikal_algebra`)
      - imports en cuerpo de clase fuera de métodos (ejecutan en import-time)
      - imports dinámicos top-level (`importlib.import_module`, `__import__`)

    Si filtramos cualquiera de estos, un fallo en A_∅ tumbaría todo el
    meta-kernel."""

    @staticmethod
    def _scan_top_level_imports(stmts, location_label, violations):
        for n in stmts:
            if isinstance(n, ast.ImportFrom):
                if n.module and "radikal_algebra" in n.module:
                    violations.append(
                        f"{location_label} L{n.lineno}: from {n.module} import ..."
                    )
                for alias in n.names:
                    if "radikal_algebra" in alias.name:
                        violations.append(
                            f"{location_label} L{n.lineno}: from ... import {alias.name}"
                        )
            elif isinstance(n, ast.Import):
                for alias in n.names:
                    if "radikal_algebra" in alias.name:
                        violations.append(
                            f"{location_label} L{n.lineno}: import {alias.name}"
                        )

    def test_node_packet_does_not_import_radikal_at_module_level(self):
        target = Path(__file__).resolve().parent.parent / "aeth3r_core" / "node_packet.py"
        src = target.read_text(encoding="utf-8")
        tree = ast.parse(src)
        violations = []

        # 1. Top-level del módulo
        self._scan_top_level_imports(tree.body, "module-top-level", violations)

        # 2. Cuerpo de cada ClassDef top-level, excluyendo el cuerpo de sus
        #    métodos (esos sí pueden importar radikal_algebra: es lazy OK).
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                non_method_stmts = [
                    s for s in node.body
                    if not isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef))
                ]
                self._scan_top_level_imports(
                    non_method_stmts, f"class {node.name} body", violations
                )

        # 3. Imports dinámicos string-based en scope ejecutable de import-time.
        #    Recorro toda la función para construir rangos y luego marco como
        #    "top-level" cualquier Call fuera de esos rangos.
        function_ranges = []
        for n in ast.walk(tree):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                function_ranges.append((n.lineno, n.end_lineno or n.lineno))

        def _in_function(line_no: int) -> bool:
            return any(s <= line_no <= e for s, e in function_ranges)

        for n in ast.walk(tree):
            if not isinstance(n, ast.Call):
                continue
            is_dyn_import = False
            if isinstance(n.func, ast.Attribute) and n.func.attr == "import_module":
                is_dyn_import = True
            elif isinstance(n.func, ast.Name) and n.func.id == "__import__":
                is_dyn_import = True
            if not is_dyn_import:
                continue
            if _in_function(n.lineno):
                continue  # dynamic import dentro de función → es lazy OK
            # Top-level dynamic import: chequear si menciona radikal_algebra
            for arg in n.args:
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    if "radikal_algebra" in arg.value:
                        violations.append(
                            f"top-level dynamic import L{n.lineno}: "
                            f"references {arg.value!r}"
                        )

        self.assertEqual(violations, [],
                         f"NodePacket filtra dependencia a radikal_algebra "
                         f"en scope ejecutable de import: {violations}")

    def test_to_radikal_method_exists(self):
        self.assertTrue(hasattr(NodePacket, "to_radikal"))
        self.assertTrue(hasattr(NodePacket, "radical_signature"))
        self.assertTrue(hasattr(NodePacket, "is_singular"))


# ──────────────────────────────────────────────────────────────────────────
class ExtractionContractTests(unittest.TestCase):
    """Tests dirigidos del CONTRATO POR-SLOT de _extract_triadic.
    Pedidos por el architect para evitar regresiones semánticas."""

    def test_canonical_key_wins_over_alias_when_both_present(self):
        """Si polarity_pos=0.7 y +1=0.2 conviven, gana la canónica (0.7)."""
        pkt = NodePacket(
            layer="L0_ASSETS", source_module="t",
            payload={
                "polarity_pos": 0.7, "+1": 0.2,
                "polarity_neg": -0.3, "-1": -0.9,
                "polarity_lat": 0.1, "0": 0.55,
            },
        )
        rad = pkt.to_radikal()
        self.assertAlmostEqual(rad.b, 0.7, places=9)
        self.assertAlmostEqual(rad.c, -0.3, places=9)
        self.assertAlmostEqual(rad.d, 0.1, places=9)

    def test_partial_payload_mixes_explicit_and_derived(self):
        """Solo polarity_pos definido → b explícito; c y d derivados.
        El valor derivado debe coincidir con el de un packet equivalente
        sin claves explícitas — prueba que las explícitas no contaminan
        la derivación de los slots vecinos."""
        partial = NodePacket(
            layer="L4_STATE", source_module="t",
            payload={"polarity_pos": 0.42, "extra": "x"},
        )
        full_derived = NodePacket(
            layer="L4_STATE", source_module="t",
            payload={"extra": "x"},  # MISMO payload sin la clave triadic
        )
        # packet_id depende del payload completo, así que NO van a tener
        # el mismo packet_id. Lo que verifico es que la EXTRACCIÓN aísla
        # slots: el b explícito es 0.42 exacto.
        rad_partial = partial.to_radikal()
        self.assertAlmostEqual(rad_partial.b, 0.42, places=9)
        # c y d derivados de su propio packet_id → en [-1, 1]
        self.assertGreaterEqual(rad_partial.c, -1.0)
        self.assertLessEqual(rad_partial.c, 1.0)
        self.assertGreaterEqual(rad_partial.d, -1.0)
        self.assertLessEqual(rad_partial.d, 1.0)
        # source debe ser "mixed"
        _, _, _, src = partial._extract_triadic()
        self.assertEqual(src, "mixed")

    def test_invalid_value_falls_back_per_slot_only(self):
        """polarity_pos='no-numeric' cae a derived SOLO para b; c y d
        explícitos se preservan."""
        pkt = NodePacket(
            layer="L4_STATE", source_module="t",
            payload={
                "polarity_pos": "not-a-number",
                "polarity_neg": 0.6,
                "polarity_lat": -0.2,
            },
        )
        rad = pkt.to_radikal()
        # c y d deben mantener los valores explícitos
        self.assertAlmostEqual(rad.c, 0.6, places=9)
        self.assertAlmostEqual(rad.d, -0.2, places=9)
        # b debe haber caído al derived (en [-1, 1], no a 0 silencioso)
        self.assertGreaterEqual(rad.b, -1.0)
        self.assertLessEqual(rad.b, 1.0)
        # source mixto
        _, _, _, src = pkt._extract_triadic()
        self.assertEqual(src, "mixed")

    def test_malformed_packet_id_does_not_crash(self):
        """packet_id no-hex / corto → no crashea; cae a ceros y deriva 0s."""
        pkt = NodePacket(
            layer="L0_ASSETS", source_module="t",
            payload={"any": "data"},
            packet_id="zzzz-not-hex-at-all",  # forzado, salta auto-generación
        )
        # No debe lanzar excepción
        rad = pkt.to_radikal()
        # Todos los bytes son ceros → b = c = d = -1.0 (0 hex → -1 normalizado)
        self.assertAlmostEqual(rad.b, -1.0, places=9)
        self.assertAlmostEqual(rad.c, -1.0, places=9)
        self.assertAlmostEqual(rad.d, -1.0, places=9)

    def test_short_packet_id_padded_with_zeros(self):
        """packet_id de menos de 6 bytes hex se rellena con ceros, no crashea."""
        pkt = NodePacket(
            layer="L0_ASSETS", source_module="t",
            payload={"any": "data"},
            packet_id="abcd",  # solo 2 bytes → bytes 2-5 son cero
        )
        rad = pkt.to_radikal()
        # bytes 0-1 = 0xabcd = 43981; (43981/65535)*2 - 1 ≈ 0.34230
        self.assertAlmostEqual(rad.b, (43981 / 65535.0) * 2.0 - 1.0, places=6)
        # bytes 2-3 y 4-5 son cero → -1.0
        self.assertAlmostEqual(rad.c, -1.0, places=9)
        self.assertAlmostEqual(rad.d, -1.0, places=9)

    def test_golden_derived_packet(self):
        """Golden test: packet_id fijo conocido produce vector derivado
        deterministicamente esperado.

        packet_id = "00112233445566778899aabbccddeeff" (16 bytes hex)
        bytes 0-1 = 0x0011 = 17     → b = (17/65535)*2 - 1
        bytes 2-3 = 0x2233 = 8755   → c = (8755/65535)*2 - 1
        bytes 4-5 = 0x4455 = 17493  → d = (17493/65535)*2 - 1
        """
        pkt = NodePacket(
            layer="L0_ASSETS", source_module="t",
            payload={},
            packet_id="00112233445566778899aabbccddeeff",
        )
        rad = pkt.to_radikal()
        self.assertAlmostEqual(rad.b, (17 / 65535.0) * 2.0 - 1.0, places=9)
        self.assertAlmostEqual(rad.c, (8755 / 65535.0) * 2.0 - 1.0, places=9)
        self.assertAlmostEqual(rad.d, (17493 / 65535.0) * 2.0 - 1.0, places=9)
        # Layer L0 → a = 0
        self.assertEqual(rad.a, 0.0)

    def test_empty_payload_is_pure_derived(self):
        pkt = NodePacket(layer="L4_STATE", source_module="t", payload={})
        _, _, _, src = pkt._extract_triadic()
        self.assertEqual(src, "derived")

    def test_full_explicit_payload_is_pure_explicit(self):
        pkt = NodePacket(
            layer="L4_STATE", source_module="t",
            payload={"polarity_pos": 0.1, "polarity_neg": 0.2, "polarity_lat": 0.3},
        )
        _, _, _, src = pkt._extract_triadic()
        self.assertEqual(src, "explicit")


# ──────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    unittest.main(verbosity=2)
