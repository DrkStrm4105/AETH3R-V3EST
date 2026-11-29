"""
Fuego de Lab — falsadores de la capa de integridad Mn3m051n3 (HoloNode v0.3).

Cada falsador pasa por el VERIFICADOR REAL (verify_node / verify_chain), no por
comparaciones en memoria (anti falso-verde, leccion de F_HOLO-1 v1). Cada uno
queda anclado a una verdad externa explicita en el docstring.

Cobertura de decisiones: docs/GENESIS_SPEC.md §8 (D-HOLO-1..6) + contrato de
verificacion de dos niveles (§8.1).
"""

import json
import math
import unittest

from aeth3r_core import mn3m051n3 as M


def _chain(*payloads):
    """Construye una cadena valida enlazada (created_at/node_id fijos = determinista)."""
    nodes = []
    prev = M.GENESIS_PREV_HASH
    for i, p in enumerate(payloads):
        n = M.build_node(
            p,
            navigation={"summary": f"s{i}"},
            prev_hash=prev,
            node_id=f"HN-FIX{i:08d}",
            created_at="2026-06-15T00:00:00.000000Z",
            caused_by=(None if i == 0 else f"HN-FIX{i-1:08d}"),
        )
        nodes.append(n)
        prev = n["self_hash"]
    return nodes


class TestPosturaCripto(unittest.TestCase):
    def test_crypto_secure_flag_false(self):
        """Verdad externa: Regla #0. La postura es False, no negociable."""
        self.assertIs(M.CRYPTOGRAPHICALLY_SECURE, False)
        self.assertIn("NOT CRYPTOGRAPHICALLY SECURE", M.security_note())

    def test_header_declara_crypto_false(self):
        """Verdad externa: la honestidad viaja DENTRO del nodo, no solo en el modulo."""
        n = M.build_node({"a": 1})
        self.assertIs(n["header"]["crypto_secure"], False)


class TestFHolo1PodaVerificable(unittest.TestCase):
    """F_HOLO-1: payload podado mantiene verificabilidad SIN reclamo de autenticidad.
    Verdad externa: descartar el contenido pesado no debe romper el sello (D-HOLO-1/5).
    Pasa por verify_node REAL (no comparacion en memoria)."""

    def test_nodo_full_verifica(self):
        n = M.build_node({"data": "texto pesado"})
        self.assertTrue(M.verify_node(n)["ok"])

    def test_poda_preserva_self_hash_y_verifica(self):
        n = M.build_node({"data": "texto pesado"}, node_id="HN-X", created_at="2026-06-15T00:00:00.000000Z")
        pruned = M.prune_payload(n, reason="ahorro de espacio")
        self.assertEqual(pruned["self_hash"], n["self_hash"])  # sello invariante a la poda
        self.assertIsNone(pruned["payload"])
        self.assertEqual(pruned["lifecycle"]["payload_state"], "pruned")
        self.assertIsNotNone(pruned["lifecycle"]["pruned_at"])  # tombstone
        self.assertEqual(pruned["lifecycle"]["pruned_reason"], "ahorro de espacio")
        report = M.verify_node(pruned)
        self.assertTrue(report["ok"], report)  # VERIFICADOR REAL da PASS al nodo podado

    def test_poda_no_rompe_la_cadena(self):
        n0, n1, n2 = _chain({"a": 0}, {"b": 1}, {"c": 2})
        n1_pruned = M.prune_payload(n1, reason="test")
        chain = [n0, n1_pruned, n2]
        report = M.verify_chain(chain)
        self.assertTrue(report["ok"], report)  # continuidad intacta tras podar el del medio

    def test_doble_poda_falla_loud(self):
        """Verdad externa: la poda es transicion unica; repetir es error tipificado."""
        n = M.build_node({"a": 1})
        pruned = M.prune_payload(n, reason="r1")
        with self.assertRaises(M.Mn3m051n3Error):
            M.prune_payload(pruned, reason="r2")


class TestFHolo2NoAutenticidad(unittest.TestCase):
    """F_HOLO-2: NO es autenticidad (Regla #0). Verdad externa: sin clave, un
    atacante con acceso de escritura recompone la cadena y verify da PASS sobre
    contenido FALSIFICADO. El test FIJA esta limitacion como invariante honesto:
    si algun dia verify 'detectara' la recomposicion sin clave, seria falsa
    seguridad y este test lo revelaria."""

    def test_atacante_recompone_y_verifica_ok(self):
        n = M.build_node({"saldo": 100}, node_id="HN-A", created_at="2026-06-15T00:00:00.000000Z")
        self.assertTrue(M.verify_node(n)["ok"])
        fake = json.loads(json.dumps(n))
        fake["payload"] = {"saldo": 999999}                       # contenido falsificado
        fake["header"]["payload_digest"] = M.canonical_digest(fake["payload"])  # recalcula huella
        fake["self_hash"] = M.canonical_digest(fake["header"])    # recalcula sello
        # El verificador da PASS: integridad NO es autenticidad.
        self.assertTrue(M.verify_node(fake)["ok"])


class TestFHolo3TamperingIngenuo(unittest.TestCase):
    """F_HOLO-3: tampering ingenuo (modificar sin recomputar) ES detectado.
    Verdad externa: corrupcion accidental o edicion torpe rompe el digest."""

    def test_payload_alterado_sin_recomputar_falla(self):
        n = M.build_node({"saldo": 100})
        n["payload"]["saldo"] = 999999  # alterado, digest NO recomputado
        report = M.verify_node(n)
        self.assertFalse(report["ok"])
        self.assertFalse(report["payload_ok"])

    def test_header_alterado_sin_recomputar_falla(self):
        n = M.build_node({"a": 1})
        n["header"]["caused_by"] = "INYECTADO"  # altera header, self_hash NO recomputado
        report = M.verify_node(n)
        self.assertFalse(report["ok"])
        self.assertFalse(report["seal_ok"])


class TestFHolo4Continuidad(unittest.TestCase):
    """F_HOLO-4: la continuidad de cadena se verifica de verdad (nivel 2).
    Verdad externa: un eslabon con prev_hash roto = cadena rota detectable."""

    def test_cadena_valida_pasa(self):
        chain = _chain({"a": 0}, {"b": 1}, {"c": 2})
        self.assertTrue(M.verify_chain(chain)["ok"])

    def test_prev_hash_roto_detectado(self):
        chain = _chain({"a": 0}, {"b": 1}, {"c": 2})
        chain[2]["header"]["prev_hash"] = "f" * 64  # rompe el enlace
        chain[2]["self_hash"] = M.canonical_digest(chain[2]["header"])  # bloque coherente pero...
        report = M.verify_chain(chain)
        self.assertFalse(report["ok"])
        self.assertTrue(any(f["index"] == 2 for f in report["continuity_failures"]))

    def test_primer_nodo_debe_apuntar_a_genesis(self):
        chain = _chain({"a": 0})
        chain[0]["header"]["prev_hash"] = "1" * 64
        chain[0]["self_hash"] = M.canonical_digest(chain[0]["header"])
        report = M.verify_chain(chain)
        self.assertFalse(report["ok"])


class TestFHolo5NaNInf(unittest.TestCase):
    """F_HOLO-5 (D-HOLO-4): NaN/Infinity rechazados. Verdad externa: RFC 8259 no
    admite NaN/Infinity; permitirlos rompe la canonicidad cross-runtime."""

    def test_nan_rechazado(self):
        with self.assertRaises(M.Mn3m051n3Error):
            M.canonical_digest({"x": float("nan")})

    def test_inf_rechazado(self):
        with self.assertRaises(M.Mn3m051n3Error):
            M.canonical_digest({"x": math.inf})

    def test_claves_no_string_rechazadas(self):
        with self.assertRaises(M.Mn3m051n3Error):
            M.canonical_digest({1: "a"})


class TestFHolo6AuditorRobusto(unittest.TestCase):
    """F_HOLO-6 (D-HOLO-6): JSON invalido = fallo forense LIMPIO, no excepcion.
    Verdad externa: un auditor que peta ante una linea corrupta no es auditor."""

    def test_linea_corrupta_no_lanza(self):
        n0, n1 = _chain({"a": 0}, {"b": 1})
        lines = [M.to_jsonl_line(n0), "{esto no es json valido", M.to_jsonl_line(n1)]
        report = M.verify_chain(lines)  # no debe lanzar
        self.assertFalse(report["ok"])
        self.assertEqual(len(report["parse_failures"]), 1)
        self.assertEqual(report["parse_failures"][0]["index"], 1)

    def test_jsonl_roundtrip_valido(self):
        chain = _chain({"a": 0}, {"b": 1})
        lines = [M.to_jsonl_line(x) for x in chain]
        self.assertTrue(M.verify_chain(lines)["ok"])


class TestFHolo7NavegacionNoSellada(unittest.TestCase):
    """F_HOLO-7 (D-HOLO-3, anti falso-verde): la navegacion es lente MUTABLE por
    diseño y NO esta sellada. Verdad externa: mutarla no rompe el sello — y eso se
    DECLARA, no se vende como garantia. 'Sobrevive' porque nadie la protege."""

    def test_mutar_navegacion_no_rompe_self_hash(self):
        n = M.build_node({"a": 1}, navigation={"confidence": 0.5})
        n["navigation"]["confidence"] = 0.99
        n["navigation"]["inyectado"] = "lo que sea"
        self.assertTrue(M.verify_node(n)["ok"])  # por DISEÑO, no por garantia

    def test_la_mutabilidad_esta_declarada(self):
        n = M.build_node({"a": 1})
        self.assertIn("navigation", n["header"]["sealed_fields"]["unsealed_mutable"])


class TestFHolo9LifecycleNoTamperEvidente(unittest.TestCase):
    """F_HOLO-9 (architect): el tombstone es auditable pero NO tamper-evidente.
    Verdad externa: `lifecycle` vive fuera del sello, asi que un adversario
    revierte payload_state pruned→full y self_hash NO lo delata. El test FIJA la
    limitacion como invariante honesto (no la oculta)."""

    def test_revertir_estado_de_poda_no_rompe_self_hash(self):
        n = M.build_node({"a": 1}, node_id="HN-LC", created_at="2026-06-15T00:00:00.000000Z")
        pruned = M.prune_payload(n, reason="r")
        self.assertEqual(M.verify_node(pruned)["payload_state"], "pruned")
        # adversario reescribe el ciclo de vida; el sello del header no cambia
        pruned["lifecycle"]["payload_state"] = "full"
        pruned["lifecycle"]["pruned_at"] = None
        report = M.verify_node(pruned)
        self.assertEqual(report["seal_ok"], True)  # self_hash intacto: lifecycle no sellado
        # honestidad: el verificador NO puede afirmar que la poda ocurrio realmente


class TestFHolo10AuditorRobustoDict(unittest.TestCase):
    """F_HOLO-10 (architect): el auditor no debe tumbarse ante un nodo dict
    malformado (no solo ante lineas str). Verdad externa: NaN/no-canonicalizable
    en el payload de un dict no debe lanzar excepcion, debe reportarse limpio."""

    def test_verify_node_con_nan_no_lanza(self):
        import math as _m
        n = M.build_node({"a": 1})
        n["payload"] = {"x": _m.nan}  # inyectado, no canonicalizable
        report = M.verify_node(n)  # no debe lanzar
        self.assertFalse(report["ok"])
        self.assertFalse(report["payload_ok"])

    def test_verify_chain_con_dict_nan_no_lanza(self):
        import math as _m
        n0, n1 = _chain({"a": 0}, {"b": 1})
        n1["payload"] = {"x": _m.inf}  # dict malformado en la cadena
        report = M.verify_chain([n0, n1])  # no debe lanzar
        self.assertFalse(report["ok"])
        self.assertTrue(any(f["index"] == 1 for f in report["block_failures"]))


class TestFHolo8TimestampReal(unittest.TestCase):
    """Anti-regresion v2: created_at es timestamp REAL, no constante hardcodeada.
    Verdad externa: firmar un placeholder temporal sella una mentira."""

    def test_created_at_formato_iso_utc(self):
        n = M.build_node({"a": 1})
        ts = n["header"]["created_at"]
        self.assertTrue(ts.endswith("Z"))
        from datetime import datetime
        datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S.%fZ")  # lanza si no es ISO real


class TestPiiIngestaConectada(unittest.TestCase):
    """F_HOLO-5 (PII): el guard esta REALMENTE conectado al punto de sellado.

    Verdad externa: ingesta responsable = rechazar PII basica ANTES de sellar.
    Estos falsadores pasan por build_node REAL; si el guard no estuviera conectado,
    el nodo se construiria y estos tests FALLARIAN (no son tests del guard aislado).
    """

    def test_payload_limpio_se_construye_y_verifica(self):
        n = M.build_node({"nota": "texto sin datos personales", "n": 42})
        self.assertTrue(M.verify_node(n)["ok"])

    def test_email_rechazado(self):
        with self.assertRaises(ValueError):
            M.build_node({"contacto": "juan.perez@example.com"})

    def test_tarjeta_rechazada(self):
        with self.assertRaises(ValueError):
            M.build_node({"pago": "4111 1111 1111 1111"})

    def test_pii_anidada_en_dict_rechazada(self):
        with self.assertRaises(ValueError):
            M.build_node({"usuario": {"perfil": {"mail": "a@b.com"}}})

    def test_pii_anidada_en_lista_rechazada(self):
        with self.assertRaises(ValueError):
            M.build_node({"emails": ["ok-nada", "otro@dominio.org"]})

    def test_error_es_pii_rejected_y_no_filtra_pii_cruda(self):
        with self.assertRaises(M.PiiRejectedError) as ctx:
            M.build_node({"contacto": "juan.perez@example.com"})
        msg = str(ctx.exception)
        self.assertNotIn("juan.perez@example.com", msg)  # PII cruda NO se re-emite
        self.assertIn("redactadas", msg.lower())

    def test_payload_rechazado_no_entra_en_el_ledger(self):
        """El nodo con PII no debe llegar al ledger: build_node lanza antes de sellar."""
        n0 = M.build_node({"a": 0}, node_id="HN-L0", created_at="2026-06-15T00:00:00.000000Z")
        ledger = [n0]
        try:
            ledger.append(M.build_node({"mail": "x@y.com"}, prev_hash=n0["self_hash"]))
        except M.PiiRejectedError:
            pass
        self.assertEqual(len(ledger), 1)  # nada se anexo
        self.assertTrue(M.verify_chain(ledger)["ok"])  # cadena intacta

    def test_verify_chain_sigue_pasando_con_payloads_limpios(self):
        chain = _chain({"a": 0}, {"b": 1}, {"c": 2})  # _chain usa build_node real
        self.assertTrue(M.verify_chain(chain)["ok"])

    def test_opt_out_explicito_permite_construir(self):
        """scan_pii=False es opt-out auditable, no bypass silencioso: documentado."""
        n = M.build_node({"contacto": "a@b.com"}, scan_pii=False)
        self.assertTrue(M.verify_node(n)["ok"])

    def test_pii_se_escanea_ANTES_de_sellar(self):
        """Orden forense: el escaneo PII precede a la canonicalizacion/sellado.
        Verdad externa: un payload con PII (email) Y no-canonicalizable (NaN) debe
        fallar por PII (PiiRejectedError), no por canonicalizacion (Mn3m051n3Error);
        si el sello corriera primero, ganaria el error de canonicalizacion."""
        with self.assertRaises(M.PiiRejectedError):
            M.build_node({"mail": "a@b.com", "x": float("nan")})


class TestSchemaVersionSync(unittest.TestCase):
    """Sync controlado v0.3: el bump de etiqueta debe estar ANCLADO (anti falso-verde).
    Verdad externa: la decision chief declaro SCHEMA_VERSION='0.3' y el header sellado
    lo lleva. Si alguien revierte la etiqueta a '0.2' sin querer, este falsador lo
    delata. NO asume cambio de forma: solo fija la etiqueta declarada."""

    def test_schema_version_es_0_3(self):
        self.assertEqual(M.SCHEMA_VERSION, "0.3")

    def test_header_sella_schema_version_0_3(self):
        n = M.build_node({"a": 1})
        self.assertEqual(n["header"]["schema_version"], "0.3")


if __name__ == "__main__":
    unittest.main(verbosity=2)
