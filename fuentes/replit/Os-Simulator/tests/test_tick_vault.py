"""
tests/test_tick_vault.py — UnifiedTick C2.2.Y
=============================================

Vault schema (`end_of_universal_info_vault`) — pura validación.
"""

from __future__ import annotations

import ast
import sys
import unittest
from dataclasses import FrozenInstanceError

import aeth3r_core.tick.vault as vault_mod
from aeth3r_core.tick.vault import (
    OPEN_STATUSES,
    TERMINAL_PUBLIC_STATUSES,
    VAULT_REGISTRY_TYPES,
    VAULT_STATUSES,
    VaultEntry,
    VaultValidationReport,
    is_open_status,
    is_terminal_public_status,
    validate_vault_entry,
    vault_entry_from_dict,
    vault_entry_to_dict,
)


def make_valid_entry(**overrides) -> VaultEntry:
    """Factory de VaultEntry válido por defecto."""
    base = dict(
        asset_id="vault-001",
        title="Test asset",
        content_hash="sha256:" + "a" * 64,
        release_mode="public_release",
        license_tag="CC-BY-4.0",
        registry_type="virtual_vault_registry",
        status="OPEN",
        public_access=True,
        author_or_source="kha0z",
        linked_quantum_market_asset=None,
        linked_patent_office=None,
        defensive_publication_url=None,
        evidence_quality=0.8,
        health_metric_delta={"health_stability": 0.5},
        economic_value_delta=0.0,
        physical_cost_reference={"physical_cost_energy_kwh": 1.5},
        created_at="2026-05-08T00:00:00Z",
        updated_at="2026-05-08T00:00:00Z",
        metadata={"note": "ok"},
    )
    base.update(overrides)
    return VaultEntry(**base)


# ─── §1 Import hygiene ──────────────────────────────────────────────


class TestImportHygiene(unittest.TestCase):
    def test_module_ast_only_allowed_imports(self):
        with open(vault_mod.__file__) as f:
            tree = ast.parse(f.read())
        allowed = ("math", "re", "dataclasses", "typing", "__future__", "copy")
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertTrue(
                        alias.name.startswith(allowed),
                        f"forbidden import: {alias.name}"
                    )
            elif isinstance(node, ast.ImportFrom):
                m = node.module or ""
                self.assertTrue(
                    m.startswith(allowed),
                    f"forbidden import-from: {m}"
                )

    def test_no_db_endpoint_or_network_imports(self):
        with open(vault_mod.__file__) as f:
            tree = ast.parse(f.read())
        forbidden = {"requests", "urllib", "httpx", "aiohttp",
                     "flask", "sqlalchemy", "psycopg2", "psycopg",
                     "drizzle", "socketio"}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    self.assertNotIn(root, forbidden)
            elif isinstance(node, ast.ImportFrom):
                root = (node.module or "").split(".")[0]
                self.assertNotIn(root, forbidden)


# ─── §2 Constantes canónicas ────────────────────────────────────────


class TestCanonicalConstants(unittest.TestCase):
    def test_statuses_exact(self):
        self.assertEqual(
            VAULT_STATUSES,
            ("OPEN", "OPEN_LICENSED", "DEFENSIVE_PUBLICATION",
             "PUBLIC_DOMAIN", "PATENT_PENDING", "PATENT_GRANTED",
             "RESTRICTED", "DEPRECATED")
        )

    def test_registry_types_exact(self):
        self.assertEqual(
            VAULT_REGISTRY_TYPES,
            ("real_patent_office", "defensive_publication_registry",
             "virtual_vault_registry", "open_license_registry",
             "research_archive")
        )

    def test_open_statuses_subset(self):
        for s in OPEN_STATUSES:
            self.assertIn(s, VAULT_STATUSES)

    def test_terminal_public_statuses_subset_of_open(self):
        self.assertTrue(TERMINAL_PUBLIC_STATUSES.issubset(OPEN_STATUSES))
        self.assertEqual(
            TERMINAL_PUBLIC_STATUSES,
            frozenset({"PUBLIC_DOMAIN", "DEFENSIVE_PUBLICATION"}),
        )


# ─── §3 Frozen ──────────────────────────────────────────────────────


class TestFrozenness(unittest.TestCase):
    def test_vault_entry_is_frozen(self):
        e = make_valid_entry()
        with self.assertRaises(FrozenInstanceError):
            e.status = "DEPRECATED"  # type: ignore[misc]

    def test_validation_report_is_frozen(self):
        r = validate_vault_entry(make_valid_entry())
        with self.assertRaises(FrozenInstanceError):
            r.valid = False  # type: ignore[misc]


# ─── §4 Valid entry passes ──────────────────────────────────────────


class TestValidEntries(unittest.TestCase):
    def test_default_valid_entry_passes(self):
        report = validate_vault_entry(make_valid_entry())
        self.assertTrue(report.valid, f"errors: {report.errors}")
        self.assertEqual(report.errors, ())

    def test_valid_blake2b_hash(self):
        e = make_valid_entry(content_hash="blake2b:" + "f" * 64)
        report = validate_vault_entry(e)
        self.assertTrue(report.valid, f"errors: {report.errors}")

    def test_valid_open_licensed(self):
        e = make_valid_entry(status="OPEN_LICENSED",
                             license_tag="MIT", public_access=True)
        report = validate_vault_entry(e)
        self.assertTrue(report.valid, f"errors: {report.errors}")

    def test_valid_defensive_publication(self):
        e = make_valid_entry(
            status="DEFENSIVE_PUBLICATION", public_access=True,
            defensive_publication_url="https://defensivepub.example/x"
        )
        report = validate_vault_entry(e)
        self.assertTrue(report.valid, f"errors: {report.errors}")

    def test_valid_patent_pending_no_public_required(self):
        # PATENT_PENDING NO está en OPEN_STATUSES; public_access=False OK.
        e = make_valid_entry(
            status="PATENT_PENDING", public_access=False,
            registry_type="real_patent_office",
            linked_patent_office="USPTO",
        )
        report = validate_vault_entry(e)
        self.assertTrue(report.valid, f"errors: {report.errors}")

    def test_valid_restricted_no_public_required(self):
        e = make_valid_entry(status="RESTRICTED", public_access=False)
        report = validate_vault_entry(e)
        self.assertTrue(report.valid, f"errors: {report.errors}")


# ─── §5 Status / registry_type ──────────────────────────────────────


class TestStatusAndRegistryType(unittest.TestCase):
    def test_invalid_status_fails(self):
        e = make_valid_entry(status="MAGIC")
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)
        self.assertTrue(any("status_not_canonical" in err
                            for err in report.errors))

    def test_invalid_registry_type_fails(self):
        e = make_valid_entry(registry_type="moon_registry")
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)
        self.assertTrue(any("registry_type_not_canonical" in err
                            for err in report.errors))


# ─── §6 content_hash ────────────────────────────────────────────────


class TestContentHash(unittest.TestCase):
    def test_empty_hash_fails(self):
        e = make_valid_entry(content_hash="")
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)
        self.assertTrue(any("content_hash_empty" in err
                            for err in report.errors))

    def test_whitespace_hash_fails(self):
        e = make_valid_entry(content_hash="   ")
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)

    def test_broken_hash_format_fails(self):
        for bad in ("sha256:xyz", "md5:" + "a" * 32,
                    "sha256:" + "g" * 64,
                    "sha256:" + "a" * 63,
                    "blake2b:" + "z" * 32):
            e = make_valid_entry(content_hash=bad)
            report = validate_vault_entry(e)
            self.assertFalse(report.valid, f"hash {bad!r} debería fallar")
            self.assertTrue(any("content_hash" in err
                                for err in report.errors))

    def test_valid_sha256_passes(self):
        e = make_valid_entry(content_hash="sha256:" + "0" * 64)
        report = validate_vault_entry(e)
        self.assertTrue(report.valid, f"errors: {report.errors}")

    def test_blake2b_short_and_long_pass(self):
        for length in (32, 64, 128):
            e = make_valid_entry(content_hash="blake2b:" + "1" * length)
            report = validate_vault_entry(e)
            self.assertTrue(report.valid,
                            f"blake2b len {length} should pass: "
                            f"{report.errors}")


# ─── §7 public_access ↔ status coherence ────────────────────────────


class TestPublicAccessCoherence(unittest.TestCase):
    def test_public_domain_with_false_fails(self):
        e = make_valid_entry(status="PUBLIC_DOMAIN", public_access=False)
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)
        self.assertTrue(any("public_access_required_for_terminal_status" in err
                            for err in report.errors))

    def test_defensive_publication_with_false_fails(self):
        e = make_valid_entry(
            status="DEFENSIVE_PUBLICATION", public_access=False,
            defensive_publication_url="https://x.example/y",
        )
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)

    def test_open_with_false_fails(self):
        e = make_valid_entry(status="OPEN", public_access=False)
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)
        self.assertTrue(any("public_access_required_for_open_status" in err
                            for err in report.errors))

    def test_open_licensed_with_false_fails(self):
        e = make_valid_entry(status="OPEN_LICENSED",
                             license_tag="MIT", public_access=False)
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)


# ─── §8 license_tag / defensive_url / patent_office ─────────────────


class TestRelatedFields(unittest.TestCase):
    def test_open_licensed_without_license_tag_fails(self):
        e = make_valid_entry(status="OPEN_LICENSED", license_tag="",
                             public_access=True)
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)
        self.assertTrue(any("license_tag_required" in err
                            for err in report.errors))

    def test_defensive_publication_without_url_fails(self):
        e = make_valid_entry(
            status="DEFENSIVE_PUBLICATION", public_access=True,
            defensive_publication_url=None,
        )
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)
        self.assertTrue(any("defensive_publication_url_required" in err
                            for err in report.errors))

    def test_real_patent_office_without_link_fails(self):
        e = make_valid_entry(
            registry_type="real_patent_office",
            linked_patent_office=None,
            status="PATENT_PENDING", public_access=False,
        )
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)
        self.assertTrue(any("linked_patent_office_required" in err
                            for err in report.errors))


# ─── §9 evidence_quality ────────────────────────────────────────────


class TestEvidenceQuality(unittest.TestCase):
    def test_below_zero_fails(self):
        e = make_valid_entry(evidence_quality=-0.1)
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)
        self.assertTrue(any("evidence_quality_out_of_range" in err
                            for err in report.errors))

    def test_above_one_fails(self):
        e = make_valid_entry(evidence_quality=1.5)
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)

    def test_nan_fails(self):
        e = make_valid_entry(evidence_quality=float("nan"))
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)
        self.assertTrue(any("evidence_quality_not_finite" in err
                            for err in report.errors))

    def test_inf_fails(self):
        e = make_valid_entry(evidence_quality=float("inf"))
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)

    def test_zero_and_one_boundaries_pass(self):
        for v in (0.0, 1.0):
            e = make_valid_entry(evidence_quality=v)
            report = validate_vault_entry(e)
            self.assertTrue(report.valid, f"v={v} errors: {report.errors}")


# ─── §10 health_metric_delta ────────────────────────────────────────


class TestHealthMetricDelta(unittest.TestCase):
    def test_partial_health_dict_passes(self):
        e = make_valid_entry(
            health_metric_delta={"health_stability": 0.7,
                                 "health_recovery": 0.3}
        )
        report = validate_vault_entry(e)
        self.assertTrue(report.valid, f"errors: {report.errors}")

    def test_empty_dict_passes(self):
        # Vector parcial vacío permitido — no exigir vector completo.
        e = make_valid_entry(health_metric_delta={})
        report = validate_vault_entry(e)
        self.assertTrue(report.valid, f"errors: {report.errors}")

    def test_non_dict_fails(self):
        e = make_valid_entry(health_metric_delta="not a dict")  # type: ignore[arg-type]
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)
        self.assertTrue(any("health_metric_delta_not_dict" in err
                            for err in report.errors))

    def test_health_value_out_of_range_fails(self):
        e = make_valid_entry(health_metric_delta={"health_stress": 1.5})
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)

    def test_non_health_keys_ignored(self):
        # Claves que no empiezan con `health_` se ignoran (anti-Goodhart).
        e = make_valid_entry(health_metric_delta={"other_metric": 999.9})
        report = validate_vault_entry(e)
        self.assertTrue(report.valid, f"errors: {report.errors}")


# ─── §11 physical_cost_reference ────────────────────────────────────


class TestPhysicalCostReference(unittest.TestCase):
    def test_missing_physical_cost_key_fails(self):
        e = make_valid_entry(physical_cost_reference={"other": 1.0})
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)
        self.assertTrue(any("physical_cost_reference_missing_physical_cost_key" in err
                            for err in report.errors))

    def test_non_numeric_value_fails(self):
        e = make_valid_entry(
            physical_cost_reference={"physical_cost_energy_kwh": "ten"}  # type: ignore[dict-item]
        )
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)
        self.assertTrue(any("physical_cost_reference_value_not_finite" in err
                            for err in report.errors))

    def test_non_dict_fails(self):
        e = make_valid_entry(physical_cost_reference=[1, 2, 3])  # type: ignore[arg-type]
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)

    def test_nan_value_fails(self):
        e = make_valid_entry(
            physical_cost_reference={"physical_cost_energy_kwh": float("nan")}
        )
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)


# ─── §12 economic_value_delta ───────────────────────────────────────


class TestEconomicValueDelta(unittest.TestCase):
    def test_zero_passes(self):
        e = make_valid_entry(economic_value_delta=0.0)
        report = validate_vault_entry(e)
        self.assertTrue(report.valid)

    def test_negative_passes(self):
        e = make_valid_entry(economic_value_delta=-100.0)
        report = validate_vault_entry(e)
        self.assertTrue(report.valid)

    def test_non_numeric_fails(self):
        e = make_valid_entry(economic_value_delta="one hundred")  # type: ignore[arg-type]
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)

    def test_nan_fails(self):
        e = make_valid_entry(economic_value_delta=float("nan"))
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)


# ─── §13 metadata ───────────────────────────────────────────────────


class TestMetadata(unittest.TestCase):
    def test_non_dict_fails(self):
        e = make_valid_entry(metadata="stringy")  # type: ignore[arg-type]
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)

    def test_set_value_not_json_like_fails(self):
        e = make_valid_entry(metadata={"forbidden_set": {1, 2, 3}})
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)
        self.assertTrue(any("metadata_not_json_like" in err
                            for err in report.errors))

    def test_nested_dict_passes(self):
        e = make_valid_entry(metadata={"a": {"b": {"c": [1, 2, 3]}}})
        report = validate_vault_entry(e)
        self.assertTrue(report.valid)

    def test_cyclic_dict_fails(self):
        cyclic: dict = {}
        cyclic["self"] = cyclic
        e = make_valid_entry(metadata=cyclic)
        report = validate_vault_entry(e)
        self.assertFalse(report.valid)


# ─── §14 round-trip to_dict / from_dict ─────────────────────────────


class TestRoundTrip(unittest.TestCase):
    def test_roundtrip_preserves_data(self):
        e = make_valid_entry(
            metadata={"nested": {"k": [1, 2, 3]}},
            health_metric_delta={"health_stability": 0.5},
            physical_cost_reference={"physical_cost_energy_kwh": 2.0,
                                     "physical_cost_compute_seconds": 0.1},
        )
        d = vault_entry_to_dict(e)
        e2 = vault_entry_from_dict(d)
        self.assertEqual(e, e2)

    def test_to_dict_independent_of_source(self):
        # Mutar el dict serializado no debe afectar al entry original.
        e = make_valid_entry()
        d = vault_entry_to_dict(e)
        d["metadata"]["new_key"] = "added"
        self.assertNotIn("new_key", e.metadata)

    def test_to_dict_deep_copy_nested_mutation_safe(self):
        # Hardening (code review): mutación a nivel ANIDADO en el dict
        # serializado tampoco debe afectar al entry. Esto exige
        # deep copy real, no shallow.
        e = make_valid_entry(
            metadata={"nested": {"inner": [1, 2, 3], "k": "v"}},
            health_metric_delta={"health_stability": 0.5},
            physical_cost_reference={"physical_cost_energy_kwh": 1.0},
        )
        d = vault_entry_to_dict(e)
        # Mutación 1: dict anidado
        d["metadata"]["nested"]["inner"].append(99)
        d["metadata"]["nested"]["new_inner_key"] = "evil"
        # Mutación 2: health dict
        d["health_metric_delta"]["health_stability"] = 999.0
        # Mutación 3: physical cost dict
        d["physical_cost_reference"]["physical_cost_energy_kwh"] = -1.0
        # Verificar que el entry original NO fue afectado
        self.assertEqual(list(e.metadata["nested"]["inner"]), [1, 2, 3])
        self.assertNotIn("new_inner_key", e.metadata["nested"])
        self.assertEqual(e.health_metric_delta["health_stability"], 0.5)
        self.assertEqual(e.physical_cost_reference["physical_cost_energy_kwh"], 1.0)

    def test_to_dict_supports_mapping_proxy_type(self):
        # Hardening: VaultEntry puede haber sido construido desde
        # un MappingProxyType (e.g. read-only view). Round-trip debe
        # sobrevivir.
        from types import MappingProxyType
        proxy = MappingProxyType({"physical_cost_energy_kwh": 1.0})
        e = make_valid_entry(physical_cost_reference=proxy)
        d = vault_entry_to_dict(e)
        self.assertEqual(d["physical_cost_reference"],
                         {"physical_cost_energy_kwh": 1.0})
        self.assertIsInstance(d["physical_cost_reference"], dict)
        # Mutación segura
        d["physical_cost_reference"]["new_key"] = 99.0
        self.assertNotIn("new_key", e.physical_cost_reference)

    def test_from_dict_missing_field_fails(self):
        e = make_valid_entry()
        d = vault_entry_to_dict(e)
        del d["title"]
        with self.assertRaises(ValueError) as ctx:
            vault_entry_from_dict(d)
        self.assertIn("missing_fields", str(ctx.exception))

    def test_from_dict_unexpected_field_fails(self):
        e = make_valid_entry()
        d = vault_entry_to_dict(e)
        d["surprise"] = "extra"
        with self.assertRaises(ValueError) as ctx:
            vault_entry_from_dict(d)
        self.assertIn("unexpected_fields", str(ctx.exception))

    def test_from_dict_not_mapping_fails(self):
        with self.assertRaises(ValueError):
            vault_entry_from_dict([1, 2, 3])  # type: ignore[arg-type]


# ─── §15 helpers status ─────────────────────────────────────────────


class TestStatusHelpers(unittest.TestCase):
    def test_is_open_status_correct(self):
        for s in ("OPEN", "OPEN_LICENSED", "DEFENSIVE_PUBLICATION",
                  "PUBLIC_DOMAIN"):
            self.assertTrue(is_open_status(s))
        for s in ("PATENT_PENDING", "PATENT_GRANTED",
                  "RESTRICTED", "DEPRECATED"):
            self.assertFalse(is_open_status(s))

    def test_is_terminal_public_status(self):
        for s in ("PUBLIC_DOMAIN", "DEFENSIVE_PUBLICATION"):
            self.assertTrue(is_terminal_public_status(s))
        for s in ("OPEN", "OPEN_LICENSED", "PATENT_PENDING",
                  "PATENT_GRANTED", "RESTRICTED", "DEPRECATED"):
            self.assertFalse(is_terminal_public_status(s))


# ─── §16 RESTRICTED no requires public_access ───────────────────────


class TestRestrictedDoesNotRequirePublic(unittest.TestCase):
    def test_restricted_with_public_false_passes(self):
        e = make_valid_entry(status="RESTRICTED", public_access=False)
        self.assertTrue(validate_vault_entry(e).valid)

    def test_restricted_with_public_true_passes(self):
        e = make_valid_entry(status="RESTRICTED", public_access=True)
        self.assertTrue(validate_vault_entry(e).valid)

    def test_deprecated_public_true_warns(self):
        e = make_valid_entry(status="DEPRECATED", public_access=True)
        report = validate_vault_entry(e)
        self.assertTrue(report.valid)
        self.assertTrue(any("deprecated_entry_still_public_access_true" in w
                            for w in report.warnings))


# ─── §17 JSON-like helper parity (post code review) ─────────────────


class TestJsonLikeHelperParity(unittest.TestCase):
    """Hardening (code review): el helper local `_is_json_like` está
    DUPLICADO intencionalmente respecto a `measurement_structured` para
    preservar a `vault` como módulo HOJA (sin lazy-import direccional).

    Estos tests documentan y fijan el contrato de paridad: ambos
    helpers DEBEN comportarse igual en los casos críticos. Si alguien
    modifica uno sin el otro, este test rompe.
    """

    def test_local_helper_matches_measurement_structured_on_well_formed_json(self):
        # Paridad solo sobre casos JSON bien formados (RFC 8259).
        # NaN/inf NO son JSON válido; vault los rechaza (estricto),
        # measurement_structured los acepta (laxo). Divergencia
        # CONSCIENTE documentada en STELE.
        from aeth3r_core.tick.measurement_structured import (
            _is_json_like as ms_is_json_like,
        )
        local = vault_mod._is_json_like
        cases = [
            None, True, False, 0, 1, 1.5, "text", "",
            [], [1, 2, 3], {}, {"k": "v"}, {"a": {"b": [1, 2]}},
            {"k": [1, {"x": 2}]},
            {1: "non-string-key"},  # ambos rechazan
        ]
        for case in cases:
            self.assertEqual(
                local(case), ms_is_json_like(case),
                f"divergence on case={case!r}: "
                f"local={local(case)} vs ms={ms_is_json_like(case)}"
            )

    def test_local_helper_stricter_than_ms_on_nan_inf(self):
        # Divergencia consciente #1: vault rechaza NaN/inf
        # (RFC 8259 estricto), measurement_structured los acepta.
        for bad in (float("nan"), float("inf"), float("-inf")):
            self.assertFalse(vault_mod._is_json_like(bad),
                             f"vault should reject {bad}")

    def test_local_helper_more_permissive_on_tuples(self):
        # Divergencia consciente #2: vault acepta tuple como
        # serializable (compatible con json.dumps que las trata como
        # arrays); measurement_structured solo acepta list. Documentado.
        self.assertTrue(vault_mod._is_json_like((1, 2, 3)))
        self.assertTrue(vault_mod._is_json_like(()))

    def test_local_helper_rejects_sets(self):
        self.assertFalse(vault_mod._is_json_like({1, 2, 3}))

    def test_local_helper_detects_cycles(self):
        cyclic: dict = {}
        cyclic["self"] = cyclic
        self.assertFalse(vault_mod._is_json_like(cyclic))

    def test_local_helper_enforces_depth_limit(self):
        # Construir dict más profundo que el límite (16).
        deep: Any = "leaf"
        for _ in range(20):
            deep = {"x": deep}
        self.assertFalse(vault_mod._is_json_like(deep))


if __name__ == "__main__":
    unittest.main()
