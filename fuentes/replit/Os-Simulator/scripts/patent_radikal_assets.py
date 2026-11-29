"""
PROCESO DE PATENTE Y VINCULACION DE VALOR — A_∅ + NodePacket P2
================================================================

Llama a los endpoints HTTP reales de QuantumMarket L4 + Hermes para:

  1. REGISTRO: registrar patente para cada (asset, office) en cobertura
     internacional (IPI Suiza + EPO + USPTO + WIPO).
  2. VINCULACION DE VALOR: emitir recomendacion Hermes por cada asset
     con score derivado del valor proyectado por QM (final_cost = 1/V_norm,
     horizon = development_stage * 100).
  3. REPORTE: imprime catalogo final con offices registradas, valor de
     mercado/proyectado y resumen agregado.

Pre-requisito: workflow `Start application` corriendo (puerto 5000).
Idempotente: si una patente ya esta registrada, el endpoint devuelve
error_kind='conflict' y el script lo reporta sin abortar el resto.
"""
import json
import sys
import urllib.error
import urllib.request

BASE_URL = "http://localhost:5000"

ASSETS = ["RADIKAL_ALGEBRA_AVOID", "NODEPACKET_P2_PROJECTION"]

# Cobertura internacional: las 4 oficinas mas estrategicas para
# matematica fundamental. Se podrian añadir OEPM/JPO/CNIPA pero estas
# 4 ya cubren ~95% del valor patentable global y minimizan coste anual.
OFFICES = ["IPI", "EPO", "USPTO", "WIPO"]


def _post(path: str, body: dict) -> tuple:
    url = f"{BASE_URL}{path}"
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        url, data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            payload = json.loads(e.read().decode("utf-8"))
        except Exception:
            payload = {"raw_error": str(e)}
        return e.code, payload
    except Exception as e:
        return 0, {"transport_error": str(e)}


def _get(path: str) -> tuple:
    url = f"{BASE_URL}{path}"
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        return 0, {"error": str(e)}


def _print_h(label: str, char: str = "="):
    print()
    print(char * 72)
    print(label)
    print(char * 72)


def step_check_assets_visible():
    _print_h("PASO 0 — Verificacion: assets nuevos en catalogo")
    status, body = _get("/api/quantum-market/catalog")
    if status != 200 or not body.get("success"):
        print(f"FAIL: catalogo no responde (status={status}): {body}")
        sys.exit(1)
    catalog_ids = {a["id"] for a in body.get("assets", [])}
    for asset_id in ASSETS:
        present = asset_id in catalog_ids
        marker = "OK " if present else "X  "
        print(f"  [{marker}] {asset_id}")
        if not present:
            print(f"      ERROR: asset no encontrado en catalogo. "
                  f"¿Reiniciaste el workflow Start application?")
            sys.exit(2)
    print(f"  Total assets en catalogo: {body['total_assets']}")
    print(f"  Valor portfolio: ${body['total_portfolio_value_usd']:,.0f} USD")


def step_register_patents():
    _print_h("PASO 1 — REGISTRO: patentes por (asset × oficina)")
    results = []
    failures = 0
    for asset_id in ASSETS:
        for office in OFFICES:
            status, body = _post(
                "/api/quantum-market/register-patent",
                {"asset_id": asset_id, "office": office},
            )
            if status == 200 and body.get("success"):
                reg = body["registration"]
                marker = "OK "
                detail = (f"app#{reg['application_number']} "
                          f"fee={reg['registration_fee']:.0f} {reg['currency']}")
            elif body.get("error_kind") == "conflict":
                marker = "EX "  # ya existia (idempotente, NO es fallo)
                detail = body.get("error", "ya registrada")
            else:
                marker = "X  "
                detail = body.get("error", str(body))[:60]
                failures += 1
            print(f"  [{marker}] {asset_id:30s} → {office:6s} | {detail}")
            results.append((asset_id, office, status, body))
    return results, failures


def step_link_value_hermes():
    _print_h("PASO 2 — VINCULACION DE VALOR: Hermes recommendation por asset")
    results = []
    failures = 0
    for asset_id in ASSETS:
        # Leer detalle del asset para usar metricas reales
        status, body = _get(f"/api/quantum-market/asset/{asset_id}")
        if status != 200 or not body.get("success"):
            print(f"  [X ] {asset_id}: no se pudo leer detalle: {body}")
            continue
        asset = body["asset"]
        projected = float(asset["projected_value_usd"])
        market = float(asset["market_value_usd"])
        dev = float(asset["development_stage"])

        # final_cost: cuanto MENOR es el coste, mas eficiente. Usamos
        # 1 / (valor_proyectado / 1e6) → assets caros (alto V) tienen
        # cost bajo (alta eficiencia). Bound a [0.001, 100].
        v_norm = max(projected / 1_000_000.0, 0.001)
        final_cost = max(0.001, min(100.0, 1.0 / v_norm))
        horizon = max(1, min(100, int(round(dev * 100))))

        rec_payload = {
            "source": f"qm_patent_{asset_id.lower()}",
            "final_cost": final_cost,
            "horizon": horizon,
            "state_dim": 4,  # A_∅ es 4-dim
            "payload": {
                "asset_id": asset_id,
                "asset_name": asset["name"],
                "category": asset["category"],
                "market_value_usd": market,
                "projected_value_usd": projected,
                "patent_status": asset["patent_status"],
                "registered_offices": asset["registered_offices"],
                "hash_signature_prefix": asset["hash_signature"][:16],
                "rationale": "QM patent registration → Hermes value link",
            },
        }
        status, body = _post("/api/hermes/recommendation", rec_payload)
        if status == 200 and body.get("success", body.get("node_id")):
            node_id = body.get("node_id", "?")
            print(f"  [OK] {asset_id}")
            print(f"       node_id   = {node_id}")
            print(f"       final_cost = {final_cost:.4f} (efficiency={1.0/(1.0+final_cost):.3f})")
            print(f"       horizon    = {horizon} (dev_stage={dev*100:.0f}%)")
            print(f"       projected  = ${projected:,.0f} USD")
        else:
            print(f"  [X ] {asset_id}: status={status} body={body}")
            failures += 1
        results.append((asset_id, status, body))
    return results, failures


def step_final_report():
    _print_h("PASO 3 — REPORTE FINAL")
    # Detalle por asset
    for asset_id in ASSETS:
        status, body = _get(f"/api/quantum-market/asset/{asset_id}")
        if status != 200 or not body.get("success"):
            print(f"  X  {asset_id}: no se pudo leer")
            continue
        a = body["asset"]
        print()
        print(f"  · {a['name']}  [{a['id']}]")
        print(f"      categoria       : {a['category']}")
        print(f"      patent_status   : {a['patent_status']}")
        print(f"      offices         : {', '.join(a['registered_offices']) or '(ninguna)'}")
        print(f"      market_value    : ${a['market_value_usd']:>14,.2f} USD")
        print(f"      projected_value : ${a['projected_value_usd']:>14,.2f} USD")
        print(f"      growth_potential: {a['growth_potential']}")
        print(f"      hash_signature  : {a['hash_signature']}")

    # Summary global
    _print_h("Resumen agregado del Quantum Market", char="-")
    status, body = _get("/api/quantum-market/summary")
    if status != 200 or not body.get("success"):
        print(f"  X resumen no disponible: {body}")
        return
    print(f"  Total assets               : {body['total_assets']}")
    print(f"  Portfolio value (current)  : ${body['total_portfolio_value_usd']:,.0f} USD")
    print(f"  Portfolio value (projected): ${body['total_projected_value_usd']:,.0f} USD")
    print(f"  Potencial de crecimiento   : {body['potential_growth']}")
    print(f"  Patentes totales           : {body['total_patent_registrations']}")
    print(f"  Oficinas disponibles       : {', '.join(body['patent_offices_available'])}")


def main():
    _print_h("PROCESO DE PATENTE + VINCULACION DE VALOR — A_∅ y P2", char="#")
    step_check_assets_visible()
    _, patent_failures = step_register_patents()
    _, hermes_failures = step_link_value_hermes()
    step_final_report()
    print()
    print("=" * 72)
    total_fail = patent_failures + hermes_failures
    if total_fail == 0:
        print("PROCESO COMPLETADO. Estado persistido en PostgreSQL via QM.")
        print("=" * 72)
        sys.exit(0)
    else:
        print(f"PROCESO COMPLETADO CON FALLOS: "
              f"patent={patent_failures} hermes={hermes_failures}")
        print("Revisa los logs del workflow Start application para detalle.")
        print("=" * 72)
        sys.exit(1)


if __name__ == "__main__":
    main()
