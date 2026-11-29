"""
Generador de snapshot (snapshot generator) del laboratorio Æth3RÍA.

Corre el laboratorio determinista y emite un único JSON con todo el estado
epistémico vivo: axiomas, Regla #0, teorema antipodal, inversión Π (Ω-META-2),
vector de métricas (Ω-META-1), mural de sellos, glosario y estado de fundación BR0.

Este JSON es la fuente de datos del frontend de Preview (react-vite estático).
El lab es determinista, así que el preview NO necesita Python en runtime.

Uso:
    python scripts/generar_snapshot.py [ruta_salida.json]

Castellano primero; términos técnicos en inglés entre paréntesis.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import numpy as np

from lab_aetheria import __version__
from lab_aetheria.ambito import Ambito
from lab_aetheria.axiomas import (
    AXIOMAS,
    REGLA_0,
    REGLA_0_LAB_AETHERIA,
    verificar_axiomas,
)
from lab_aetheria.casos_uso.teorema_antipodal import (
    ejecutar_con_firma_reducida,
    ejecutar_teorema_antipodal,
)
from lab_aetheria.fundacion import fundar_lab, verificar_lab
from lab_aetheria.glosario import GLOSARIO
from lab_aetheria.meta_protocolos import (
    mapear_uso_a_vector,
    omega_meta_1,
    omega_meta_2,
)
from lab_aetheria.sellado import Sello

M_OFF = np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]], dtype=np.int64)

BASES = (2, 3, 5, 7, 11, 13, 17)


def _construir_teorema() -> dict:
    resultados = {}
    for p in BASES:
        r = ejecutar_teorema_antipodal(p=p, M=M_OFF, N=3, exportar_estados=True)
        c, cmp = r["crudo"], r["comparacion"]
        resultados[p] = {
            "base": p,
            "n_clases_total": c["n_clases_total"],
            "distribucion_tamanos": {str(k): v for k, v in c["distribucion_tamanos"].items()},
            "singleton_es_origen": c["singleton_es_origen"],
            "n_pares": c["n_pares"],
            "pares_antipodales": c["pares_antipodales"],
            "esperado": cmp["esperado_formula_p3_mas_1_entre_2"],
            "H_a_confirmada": cmp["H_a_confirmada"],
            "delta": cmp["delta_vs_H_a"],
            "tiempo_s": round(r["tiempo_s"], 3),
            "formula_aplicable": cmp["formula_aplicable"],
            "n_estados": p ** 3,
            "n_clases_antipodales": p ** 3 if p == 2 else (p ** 3 + 1) // 2,
            "estados": sorted(c["estados"]),
        }

    r_enriq = ejecutar_teorema_antipodal(p=13, M=M_OFF, N=3)["crudo"]
    r_red = ejecutar_con_firma_reducida(p=13, M=M_OFF, N=3, n_camaras=1)
    inv = omega_meta_2(r_enriq["distribucion_tamanos"], r_red["distribucion_tamanos"])

    return {
        "formula": "|Atlas(F_p^N, M_off, firma enriquecida 4 cámaras)| = (p^N + 1) / 2",
        "operador": "M_off = [[0,1,1],[1,0,1],[1,1,0]]",
        "dimension": 3,
        "bases": [resultados[p] for p in BASES],
        "inversion": {
            "base": 13,
            "clases_enriquecida": r_enriq["n_clases_total"],
            "clases_reducida": r_red["n_clases_total"],
            "dist_enriquecida": {str(k): v for k, v in r_enriq["distribucion_tamanos"].items()},
            "dist_reducida": {str(k): v for k, v in r_red["distribucion_tamanos"].items()},
            "riqueza_directa": inv["riqueza_directa"],
            "riqueza_inversa": inv["riqueza_inversa"],
            "interpretacion": inv["interpretacion"],
            "leccion": inv["leccion"],
        },
    }


def _construir_metricas() -> dict:
    # Datos de demostración completos, NO mediciones de un corpus validado.
    vector = mapear_uso_a_vector(
        {
            "n_bases_probadas": len(BASES),
            "n_demociones": 2,
            "n_laterales": 0,  # Cero explícito del escenario de demostración.
            "reproducible": True,
            "tiempo_segundos": 1.0,
            "n_verificaciones": 2,
            "tiene_falsadores": True,
            "transferible": True,
            "sorpresa": 0.0,
            "cobertura_ambito": 1.0,
        }
    )
    r = omega_meta_1("Π", vector)
    v = r["vector"]
    grupos = {
        "Primarias": ["R1", "R2", "R3", "R4", "R5"],
        "Secundarias": ["S1", "S2", "S3"],
        "Codificación": ["P1", "P2", "P3", "P4"],
        "Adicionales": ["M1", "M2", "M3"],
        "Especiales": ["ISP", "T1", "F"],
    }
    etiquetas = {
        "R1": "robustez", "R2": "poder de democión", "R3": "laterales",
        "R4": "cambio de objeto", "R5": "reproducibilidad",
        "S1": "efic. computacional", "S2": "efic. cognitiva", "S3": "conserv. semántica",
        "P1": "confianza semántica", "P2": "agilidad de pivotaje",
        "P3": "instrumentación", "P4": "vectorización",
        "M1": "solidez retroactiva", "M2": "cobertura de ámbito", "M3": "coherencia",
        "ISP": "índice de sorpresa", "T1": "transferibilidad", "F": "falsabilidad",
    }
    d = v.to_dict()
    return {
        "protocolo": "Π",
        "media": round(v.media(), 3),
        "minimo": round(v.minimo(), 3),
        "clasificacion": r["clasificacion"],
        "grupos": [
            {
                "nombre": nombre,
                "items": [
                    {"clave": k, "etiqueta": etiquetas[k], "valor": round(d[k], 2)}
                    for k in claves
                ],
            }
            for nombre, claves in grupos.items()
        ],
    }


def _construir_sellos(teorema: dict) -> list:
    bases_info = teorema["bases"]
    bases_ok = [b for b in bases_info if b["H_a_confirmada"]]
    bases_falla = [
        b for b in bases_info
        if b["formula_aplicable"] and not b["H_a_confirmada"]
    ]

    sellos = []

    ambito = Ambito(operadores=["M_off"], bases=[b["base"] for b in bases_ok],
                    dimension=3, resolucion="firma enriquecida 4 cámaras")
    verificaciones_antipodal = [
        f"B{b['base']}: {b['n_clases_total']} = ({b['base']}³+1)/2 ✓" for b in bases_ok
    ]
    s_firme = Sello(
        id="S-Antipodal-01",
        enunciado="|Atlas(F_p^N, M_off, firma enriquecida 4 cámaras)| = (p^N+1)/2 "
                  "(régimen: primos con colapso no degenerado)",
        ambito=ambito,
        seed="antipodal-deterministico",
        tiene_falsador_preregistrado=True,
        falsador_descripcion="conteo de clases ≠ (p^N+1)/2 dentro del régimen verificado",
        verificaciones=verificaciones_antipodal,
        persist=False,
    )
    s_firme.promover()
    s_firme.promover()

    s_prov = Sello(
        id="S-Inv-01",
        enunciado="La inversión Π en B13 produce 221 clases con riqueza estructural mayor",
        ambito=Ambito(operadores=["M_off"], bases=[13], dimension=3,
                      resolucion="firma reducida 1 cámara"),
        seed="inversion-B13-1camara",
        verificaciones=["B13 firma 1 cámara: 221 clases ✓"],
        persist=False,
    )
    s_prov.promover()

    s_lapiz = Sello(
        id="S-Univ-01",
        enunciado="El teorema antipodal se generaliza a M_lower, M_skew, M_cyc",
        ambito=Ambito(operadores=["M_lower", "M_skew", "M_cyc"], bases=[11, 13], dimension=3),
        persist=False,
    )

    s_demo = Sello(
        id="S-Old-01",
        enunciado="Las clases del Atlas son equivalentes en traza bajo firma básica",
        ambito=Ambito(operadores=["M_off"], bases=[11], dimension=3),
        tiene_falsador_preregistrado=True,
        falsador_descripcion="solo coinciden en traza, no en distribución completa",
        persist=False,
    )
    s_demo.demotar("Γ-7β: solo coincidían en traza, no en distribución completa")

    seals_extra = []
    if bases_falla:
        rango_falla = ", ".join(f"B{b['base']}" for b in bases_falla)
        detalle_falla = "; ".join(
            f"B{b['base']}: {b['n_clases_total']} clases vs {b['esperado']} esperadas"
            for b in bases_falla
        )
        s_regimen = Sello(
            id="S-Regimen-01",
            enunciado=f"El teorema antipodal (p^N+1)/2 NO se sostiene en {rango_falla}: "
                      "el colapso degenera y la estructura de pares desaparece",
            ambito=Ambito(operadores=["M_off"], bases=[b["base"] for b in bases_falla],
                          dimension=3, resolucion="firma enriquecida 4 cámaras"),
            seed="antipodal-regimen-frontera-deterministico",
            tiene_falsador_preregistrado=True,
            falsador_descripcion="conteo de clases = (p^N+1)/2 en una base del régimen degenerado",
            verificaciones=[detalle_falla],
            persist=False,
        )
        s_regimen.promover()
        seals_extra.append(s_regimen)

    for s in (s_firme, s_prov, s_lapiz, s_demo, *seals_extra):
        sellos.append(
            {
                "id": s.id,
                "enunciado": s.enunciado,
                "nivel": s.nivel.value,
                "nivel_clave": s.nivel.name,
                "seed": s.seed,
                "tiene_falsador": s.tiene_falsador_preregistrado,
                "falsador_disparado": s.falsador_disparado,
                "falsador_descripcion": s.falsador_descripcion,
                "revisable_bajo": s.revisable_bajo,
                "ambito": {
                    "operadores": s.ambito.operadores,
                    "bases": s.ambito.bases,
                    "dimension": s.ambito.dimension,
                    "resolucion": s.ambito.resolucion,
                },
                "verificaciones": s.verificaciones,
                "historial": s.historial,
            }
        )
    return sellos


def _construir_protocolos() -> list:
    return [
        {"simbolo": "Π", "nombre": "Prueba de No-Colapso",
         "ingles": "Non-Collapse Test",
         "descripcion": "Varía la resolución de la firma (N≥2 niveles). Si el resultado "
                        "sobrevive → invariante; si cambia → era proyección de una resolución."},
        {"simbolo": "Σ", "nombre": "Cementerio de Hipótesis",
         "ingles": "Hypothesis Cemetery",
         "descripcion": "Archiva hipótesis falsadas junto a su falsador. Permite rescate "
                        "bajo firma nueva mediante solapamiento léxico real."},
        {"simbolo": "Λ", "nombre": "Localización de Régimen",
         "ingles": "Regime Localization",
         "descripcion": "Acota una afirmación a su régimen válido con cotas numéricas reales "
                        "(observa, valida y delimita dónde la afirmación se sostiene)."},
        {"simbolo": "Ξ", "nombre": "Cambio de Objeto",
         "ingles": "Object Change",
         "descripcion": "Cuando la pregunta central cambia, emite un acta de sucesión formal "
                        "que abre un proyecto sucesor sin borrar el anterior."},
        {"simbolo": "Ω-META-1", "nombre": "Vector de Métricas",
         "ingles": "Metrics Vector",
         "descripcion": "Mapea el uso de un protocolo a 18 métricas ∈[0,1] y lo clasifica A/B/C/D."},
        {"simbolo": "Ω-META-2", "nombre": "Inversión de Π",
         "ingles": "Π Inversion",
         "descripcion": "Compara riqueza estructural (entropía de Shannon + nº de tamaños) "
                        "entre firma directa e invertida. Detecta SHARPIZA."},
        {"simbolo": "Ω-META-3", "nombre": "Generatividad",
         "ingles": "Generativity",
         "descripcion": "Mide si un protocolo sugiere protocolos derivados."},
        {"simbolo": "Ω-META-4", "nombre": "Recuperabilidad",
         "ingles": "Recoverability",
         "descripcion": "¿Se recorrería el mismo camino con los datos hoy disponibles?"},
        {"simbolo": "Ω-META-5", "nombre": "Compresión",
         "ingles": "Compression",
         "descripcion": "Audita qué conservó, perdió o agregó un informe respecto al corpus."},
    ]


def _construir_fundacion() -> dict:
    archivos = fundar_lab()
    estado = verificar_lab()
    return {
        "fundado": estado["fundado"],
        "archivos": sorted(archivos.keys()) if isinstance(archivos, dict) else list(archivos),
        "faltantes": estado.get("faltantes", []),
        "descripcion": "Protocolo de Autocontención (BR0 §5): sin memoria previa, el "
                       "laboratorio funda los 5 archivos mínimos en lugar de improvisarlos.",
    }


def construir_snapshot() -> dict:
    import datetime

    teorema = _construir_teorema()
    return {
        "version": __version__,
        "generado": datetime.datetime.now().isoformat(timespec="seconds"),
        "identidad": {
            "nombre": "Æth3RÍA",
            "subtitulo": "Laboratorio de Investigación Epistemológica",
            "subtitulo_en": "Epistemological Research Lab",
            "principio": "Conservar posibilidades hasta que los datos obliguen a colapsarlas (F.3).",
        },
        "regla_0": {
            "general": REGLA_0,
            "lab": REGLA_0_LAB_AETHERIA,
        },
        "axiomas": {
            "verificados": verificar_axiomas(),
            "textos": {
                "F1": {"titulo": "Régimen", "ingles": "Regime", "texto": AXIOMAS["F1"]},
                "F2": {"titulo": "Ablación", "ingles": "Ablation", "texto": AXIOMAS["F2"]},
                "F3": {"titulo": "Conservación", "ingles": "Conservation", "texto": AXIOMAS["F3"]},
                "F4": {"titulo": "Fundación", "ingles": "Foundation", "texto": AXIOMAS["F4"]},
            },
        },
        "teorema": teorema,
        "metricas": _construir_metricas(),
        "sellos": _construir_sellos(teorema),
        "protocolos": _construir_protocolos(),
        "fundacion": _construir_fundacion(),
        "glosario": [
            {"castellano": c, "ingles": d["ingles"], "justificacion": d["justificacion"]}
            for c, d in GLOSARIO.items()
        ],
        "frases_muro": [
            "Las demociones no son pérdidas. Son datos sobre el espacio.",
            "Las inversiones no son ataques. Son datos sobre el protocolo.",
            "Los detours no son ineficiencias. Son cartografía epistémica.",
        ],
    }


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("salida", nargs="?", default="snapshot.json")
    parser.add_argument("--solo-atlas", action="store_true",
                        help="Actualiza solo el atlas; conserva sellos y demás secciones.")
    args = parser.parse_args()
    salida = args.salida
    ruta = Path(salida)
    if args.solo_atlas:
        # No refundar el laboratorio ni regenerar/promover sellos históricos.
        snapshot = json.loads(ruta.read_text(encoding="utf-8"))
        snapshot["teorema"] = _construir_teorema()
    else:
        snapshot = construir_snapshot()
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Snapshot escrito en {ruta} ({ruta.stat().st_size} bytes)")
    print(f"  versión={snapshot['version']} | "
          f"sellos={len(snapshot['sellos'])} | "
          f"glosario={len(snapshot['glosario'])} términos | "
          f"protocolos={len(snapshot['protocolos'])}")


if __name__ == "__main__":
    main()
