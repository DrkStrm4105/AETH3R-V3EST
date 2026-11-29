"""
TEST_ID: Γ-7β-demo

REGLA #0:
   Resultados exploratorios de un laboratorio epistemológico. El conteo del atlas
   es un hecho aritmético verificado; las clasificaciones de métricas son heurísticas
   (lápiz tenue) sin base empírica externa. NOT A PRODUCTION SYSTEM.

PREGUNTA:
   ¿Reproduce el módulo los resultados verificados del teorema antipodal,
   incluyendo la inversión Π (Ω-META-2) y el sello formalizado bajo la API v0.2?

HIPÓTESIS:
   H_a: |Atlas(F_p^3, M_off, firma enriquecida 4 cámaras)| = (p^3+1)/2

FALSADORES:
   F1: n_clases_total ≠ (p^3+1)/2 en B11 o B13
   F2: inversion_pi B13 ≠ 221 clases con firma reducida
   F3: el sello no promociona correctamente bajo la API v0.2 (seed + falsador)

ÁMBITO:
   Operadores: M_off = [[0,1,1],[1,0,1],[1,1,0]]
   Bases: 11, 13
   Dimensión: N=3
   Resolución: firma enriquecida 4 cámaras lineales
   Fuera de ámbito: M_lower, M_skew, M_cyc, N≠3, p≥17 (lento)
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import numpy as np

from lab_aetheria.ambito import Ambito
from lab_aetheria.casos_uso.teorema_antipodal import (
    ejecutar_con_firma_reducida,
    ejecutar_teorema_antipodal,
)
from lab_aetheria.fundacion import fundar_lab, verificar_lab
from lab_aetheria.meta_protocolos import (
    mapear_uso_a_vector,
    omega_meta_1,
    omega_meta_2,
    omega_meta_5,
)
from lab_aetheria.plantillas import generar_encabezado
from lab_aetheria.sellado import NivelSellado, Sello, persistir_sello_inicial

SEP = "─" * 75


def main() -> None:
    print("=" * 75)
    print("LABORATORIO Æth3RÍA v0.2 — Demostración del Teorema Antipodal")
    print("=" * 75)

    M_off = np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]], dtype=np.int64)

    # ─── 0. Fundación del lab (Protocolo de Autocontención, BR0 §5) ─────────
    print(f"\n{SEP}\n0. FUNDACIÓN DEL LABORATORIO (axioma F.4)\n{SEP}")
    archivos = fundar_lab()
    estado = verificar_lab()
    print(f"  Archivos mínimos: {len(archivos)}")
    print(f"  Lab fundado correctamente: {estado['fundado']}")

    # ─── 1. Encabezado declarado ───────────────────────────────────────────
    print(f"\n{SEP}\n1. ENCABEZADO DECLARADO (declared header)\n{SEP}")
    ambito_demo = Ambito(
        operadores=["M_off"],
        bases=[11, 13],
        dimension=3,
        resolucion="firma enriquecida 4 cámaras lineales",
        observador="origen (0,0,0) como singleton verificado",
        protocolo_descubrimiento="Γ-7β",
        fuera_de_ambito=[
            "M_lower, M_skew, M_cyc no testeados",
            "N ≠ 3 no testeado",
            "p ≥ 17 pendiente (coste cuadrático)",
        ],
    )
    print(generar_encabezado(
        test_id="Γ-7β",
        pregunta="¿Es |Atlas(F_p^3, M_off, firma 4 cámaras)| = (p^3+1)/2?",
        hipotesis=["H_a: clases = (p^3+1)/2 = 1 singleton + (p^3-1)/2 pares antipodales"],
        falsadores=[
            "conteo de clases ≠ (p^N+1)/2 en cualquier base",
            "singleton ≠ (0,0,0)",
            "tamaños distintos de 1 y 2",
        ],
        ambito=ambito_demo,
        riesgos=[
            "error off-by-one en la aritmética módulo p",
            "firma básica confundida con firma enriquecida",
        ],
    ))

    # ─── 2. Teorema en B11 y B13 ──────────────────────────────────────────
    print(f"{SEP}\n2. TEOREMA ANTIPODAL en B11, B13\n{SEP}")
    resultados: dict = {}
    for p in [11, 13]:
        r = ejecutar_teorema_antipodal(p=p, M=M_off, N=3)
        resultados[p] = r
        c, cmp = r["crudo"], r["comparacion"]
        print(f"\n  B{p}: clases={c['n_clases_total']}, "
              f"singleton origen? {c['singleton_es_origen']}, "
              f"tamaños={c['distribucion_tamanos']}")
        print(f"       esperado (p³+1)/2={cmp['esperado_formula_p3_mas_1_entre_2']}, "
              f"H_a {'✓' if cmp['H_a_confirmada'] else '✗'} | {r['tiempo_s']:.2f}s")

    # ─── 3. Ω-META-2: inversión de Π (riqueza estructural) ────────────────
    print(f"\n{SEP}\n3. Ω-META-2: INVERSIÓN DE Π en B13 (riqueza estructural)\n{SEP}")
    r_enriq = resultados[13]["crudo"]
    r_red = ejecutar_con_firma_reducida(p=13, M=M_off, N=3, n_camaras=1)
    print(f"  Firma enriquecida (4 cám): {r_enriq['n_clases_total']} clases, "
          f"tamaños {r_enriq['distribucion_tamanos']}")
    print(f"  Firma reducida   (1 cám): {r_red['n_clases_total']} clases, "
          f"tamaños {r_red['distribucion_tamanos']}")

    inv = omega_meta_2(r_enriq["distribucion_tamanos"], r_red["distribucion_tamanos"])
    print(f"\n  Riqueza directa : {inv['riqueza_directa']}")
    print(f"  Riqueza inversa : {inv['riqueza_inversa']}")
    print(f"  Interpretación  : {inv['interpretacion']}")
    print(f"  Lección         : {inv['leccion']}")

    # ─── 4. Ω-META-1: vector de métricas (mapeo exploratorio) ─────────────
    print(f"\n{SEP}\n4. Ω-META-1: VECTOR DE MÉTRICAS PARA Π\n{SEP}")
    vector = mapear_uso_a_vector({
        "n_bases_probadas": 2,
        "n_demociones": 2,
        "n_laterales": 0,  # Escenario exploratorio, no medición calibrada.
        "reproducible": True,
        "tiempo_segundos": sum(resultados[p]["tiempo_s"] for p in [11, 13]),
        "n_verificaciones": 2,
        "tiene_falsadores": True,
        "transferible": True,
        "sorpresa": 0.0,
        "cobertura_ambito": 1.0,
    })
    r_omega1 = omega_meta_1("Π", vector)
    r_omega1["vector"].imprimir()

    # ─── 5. Sello formalizado (API v0.2: seed + falsador) ─────────────────
    print(f"\n{SEP}\n5. SELLO FORMALIZADO (seed + falsador preregistrado)\n{SEP}")
    sello = Sello(
        id="S-Antipodal-01",
        enunciado="|Atlas(F_p^N, M_off, firma enriquecida 4 cámaras)| = (p^N+1)/2",
        ambito=ambito_demo,
        seed="antipodal-B11-B13-deterministico",
        tiene_falsador_preregistrado=True,
        falsador_descripcion="conteo de clases ≠ (p^N+1)/2 en cualquier base",
        verificaciones=["B11: 666 = (11³+1)/2 ✓", "B13: 1099 = (13³+1)/2 ✓"],
    )
    persistir_sello_inicial(sello)
    print(f"  {sello.id}: nivel inicial = {sello.nivel.value}")

    ok1 = sello.promover()
    print(f"  Promoción lápiz → provisional (requiere seed): "
          f"{'✓' if ok1 else '✗'} → {sello.nivel.value} (revisable bajo {sello.revisable_bajo})")
    ok2 = sello.promover()
    print(f"  Promoción provisional → firme (falsador no disparado): "
          f"{'✓' if ok2 else '✗'} → {sello.nivel.value} (revisable bajo {sello.revisable_bajo})")

    # ─── 6. Ω-META-5: auditoría de compresión del corpus ──────────────────
    print(f"\n{SEP}\n6. Ω-META-5: AUDITORÍA DE COMPRESIÓN\n{SEP}")
    corpus = [
        "B11: 666 clases",
        "B13: 1099 clases",
        "inversión B13: 221 clases",
        "singleton = origen",
        "tamaños enriquecidos ∈ {1,2}",
    ]
    informe = ["B11: 666 clases", "B13: 1099 clases", "inversión B13: 221 clases"]
    audit = omega_meta_5(corpus, informe)
    print(f"  Conservadas  : {audit['conservadas']}")
    print(f"  Desaparecidas: {audit['desaparecidas']}")
    print(f"  Agregadas    : {audit['agregadas']}")
    print(f"  Veredicto    : {audit['veredicto']}")

    # ─── Cierre ───────────────────────────────────────────────────────────
    print("\n" + "=" * 75)
    print("CIERRE")
    print("=" * 75)
    print(f"""
  B11: {resultados[11]['crudo']['n_clases_total']} clases ✓
  B13: {resultados[13]['crudo']['n_clases_total']} clases ✓
  B13 firma reducida: {r_red['n_clases_total']} clases ({inv['interpretacion'].split(' ')[0]})
  Métricas Ω-META-1: {r_omega1['clasificacion']}
  Sello {sello.id}: {sello.nivel.value}

  Tres frases para el muro:
    "Las demociones no son pérdidas. Son datos sobre el espacio."
    "Las inversiones no son ataques. Son datos sobre el protocolo."
    "Los detours no son ineficiencias. Son cartografía epistémica."
""")


if __name__ == "__main__":
    main()
