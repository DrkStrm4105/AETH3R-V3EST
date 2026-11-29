"""Auditoría hostil acotada; no modifica sellos ni datos.

Ejecutar desde la raíz: python lab_aetheria/scripts/auditar_metodo_radikal.py
Autor: Replit Agent; expuesto al corpus; independencia NO acreditada.
Casos fijados antes de la primera ejecución. No son pruebas empíricas,
una implementación del plugin ni una calibración. Los modelos son testigos
de insuficiencia de condiciones, no reconstrucciones del código ausente.
"""

import hashlib
import json
from itertools import permutations
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lab_aetheria/src"))
from lab_aetheria.metricas import VectorMetricas

PLAN = [
    ("H1", "Pureza e inmutabilidad bastan para independencia del orden",
     "Dos permutaciones del mismo par producen veredictos distintos"),
    ("H2", "Transformaciones ejecutadas constituyen automáticamente un grupo",
     "Identidad y traslación +1 en Z3 no son cerradas bajo composición"),
    ("H3", "Un barrido finito acredita invariancia fuera de la muestra",
     "Observable constante en 0..9 cambia en 10"),
    ("H4", "Las dos condiciones de expiración del ejemplo coinciden",
     "Con fin=100, epsilon=2, t=101, dan decisiones distintas"),
    ("H5", "La proyección descrita distingue decisión cero de ausencia",
     "Dos historiales diferentes quedan en C=0 sin subtipo explícito para decisión cero"),
    ("H6", "Una clasificación absoluta identifica mejora comparativa",
     "Mismo vector final A con todas las métricas mejoradas o empeoradas"),
    ("H7", "Una ley condicional verdadera demuestra cobertura de su antecedente",
     "Implicación verdadera con cero antecedentes activados"),
]

# Interpretación añadida después de la primera ejecución; no altera los casos.
# PLAN es un registro local anterior a la corrida, no un preregistro externo.
LIMITES = {
    "H1": "No refuta la salvedad del método sobre dependencia del orden; refuta la garantía incondicional.",
    "H2": "Separa conjunto probado de grupo. No prueba que algún G concreto del autor sea inválido.",
    "H3": "Control que respalda la cautela del método; no es una refutación del método.",
    "H4": "Las expresiones difieren, pero una condición necesaria y una suficiente pueden coexistir. No acredita contradicción.",
    "H5": "Detecta una especificación incompleta del subtipo; no demuestra un bug en una implementación ausente.",
    "H6": "Ejecuta el clasificador local. No atribuye esa implementación al plugin ni calibra umbrales.",
    "H7": "Control positivo de vacuidad, que el método ya exige detectar.",
}


def run():
    results = []

    def record(ident, evidence, witness):
        if not witness:
            raise AssertionError(f"{ident}: el testigo esperado no se reprodujo")
        results.append({"id": ident, "testigo_reproducido": True,
                        "evidencia": evidence, "limite": LIMITES[ident]})

    # H1 refuta solo la lectura incondicional; el método ya incluye una salvedad.
    logs = list(permutations(("autorizar", "revocar")))
    projected = [log[-1] for log in logs]  # Función pura sobre tuplas inmutables.
    record("H1", {"logs": logs, "lecturas": projected},
           len(set(projected)) == 2)

    domain = range(3)
    transforms = [tuple(domain), tuple((x + 1) % 3 for x in domain)]
    composed = tuple((x + 2) % 3 for x in domain)
    record("H2", {"transformaciones": transforms, "composicion": composed},
           composed not in transforms)

    def observable(x):
        return int(x >= 10)

    equalities = [observable(x) == observable(0) for x in range(10)]
    record("H3", {"casos_cubiertos": 10, "fuera": [10, observable(10)]},
           all(equalities) and observable(10) != observable(0))

    end, epsilon, time = 100, 2, 101
    record("H4", {"t": time, "fin": end, "epsilon": epsilon,
                  "sin_tolerancia": time > end,
                  "con_tolerancia": time > end + epsilon},
           (time > end) != (time > end + epsilon))

    def underspecified_projection(log):
        # Modelo mínimo de C, no del subtipo que el texto deja sin completar.
        return next((value for kind, value in reversed(log)
                     if kind == "decidir"), 0)

    no_decision = (("solicitar", None),)
    explicit_zero = no_decision + (("decidir", 0),)
    record("H5", {"sin_decision": no_decision, "decision_cero": explicit_zero,
                  "lecturas": [underspecified_projection(no_decision),
                               underspecified_projection(explicit_zero)]},
           no_decision != explicit_zero
           and underspecified_projection(no_decision) == underspecified_projection(explicit_zero))

    names = VectorMetricas.__dataclass_fields__
    final = VectorMetricas(**dict.fromkeys(names, 0.8))
    relative = [(0.8 - baseline) / baseline for baseline in (0.5, 0.9)]
    record("H6", {"clasificacion_codigo_real": final.clasificar(),
                  "bases": [0.5, 0.9], "valor_final": 0.8,
                  "cambios_relativos": relative, "metricas": len(names)},
           final.clasificar().startswith("A") and relative[0] > 0 > relative[1])

    window = range(3)
    antecedents = sum(n >= 3 for n in window)
    implication = all(not (n >= 3) or n == 99 for n in window)
    record("H7", {"ventana": list(window), "antecedentes": antecedents,
                  "implicacion": implication},
           implication and antecedents == 0)

    archive = ROOT / "attached_assets/Formalizar_arquitecturas_radikal-v2_1791288029000.zip"
    with zipfile.ZipFile(archive) as z:
        sources = {name: hashlib.sha256(z.read(name)).hexdigest()
                   for name in z.namelist() if not name.endswith("/")}
    sources["script_auditoria"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    sources["metricas.py"] = hashlib.sha256(
        (ROOT / "lab_aetheria/src/lab_aetheria/metricas.py").read_bytes()).hexdigest()
    print(json.dumps({
        "autor": "Replit Agent", "exposicion": "previa",
        "independencia": "no acreditada", "modo": "lectura y ejecución local",
        "tipo": "testigos sintéticos + clasificación del código local",
        "naturaleza": "Comprobaciones de modelos finitos y software, no soporte empírico del mundo",
        "seed": "n/a — sin aleatoriedad",
        "contrato_M": {
            "X": "Los siete casos finitos declarados en el script, no el laboratorio completo",
            "Π": "Testigo reproducido y valores intermedios por identificador H1..H7",
            "F": "Python; enteros, tuplas y booleanos exactos; floats en H6",
            "G": "n/a — no se afirma invariancia; H2 prueba cierre de un candidato",
            "𝒯": "Casos explícitos en cada resultado; H1 agota las dos permutaciones; H7 cuenta antecedentes",
            "d": "Igualdad discreta salvo H6, que compara signo del cambio relativo",
            "ε": "0 para igualdad discreta; n/a para signos alejados de cero en H6",
            "A": "Cada H identifica una prueba distinta; no se agrega a una nota de calidad",
            "κ": "n/a — no se cierra trayectoria ni se construye cociente",
            "closure_status": "none",
        },
        "limite": "No prueba el historial externo ni ejecuta el plugin; no calibra ni promueve.",
        "integridad": "SHA-256 para identificar contenido, no acredita autoría ni cadena de custodia",
        "plan_previo": PLAN, "fuentes_sha256": sources, "resultados": results,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    run()
