#!/usr/bin/env python3
"""
Regresión: garantiza que el ÚNICO punto de creación de nodos HERMES
type='recommendation' es el helper _register_recommendation_unified().

Si alguien introduce otro call site directo a hermes_engine.register_node(...)
con type 'recommendation' fuera del helper, este script falla con código !=0.

Uso:
    python scripts/check_hermes_unified.py

Recomendado: correr antes de hacer push o como parte de CI.
"""
from __future__ import annotations
import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP_PY = ROOT / "app.py"
HELPER_NAME = "_register_recommendation_unified"

# Patrón liberal: cualquier register_node(..., "recommendation", ...) o type="recommendation"
# Cubre estilo posicional y por keyword.
RECO_NODE_PATTERN = re.compile(
    r'register_node\s*\([^)]*?(?:["\']recommendation["\']|type\s*=\s*["\']recommendation["\'])',
    re.DOTALL,
)


def find_function_bounds(src: str, name: str) -> tuple[int, int] | None:
    """Devuelve (start_line, end_line) 1-indexado de la función `name` en src.

    Usa ast para no romper con firmas multilínea, decoradores, ni docstrings.
    """
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        print(f"WARN: no pude parsear app.py con ast: {e}", file=sys.stderr)
        return None
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name:
            start = node.lineno  # ya 1-indexado
            end = getattr(node, "end_lineno", None)
            if end is None:
                # Fallback antiguo: scan hasta el siguiente def/class al mismo nivel
                end = start + 200
            return (start, end)
    return None


def main() -> int:
    if not APP_PY.exists():
        print(f"FAIL: {APP_PY} no existe", file=sys.stderr)
        return 2

    src = APP_PY.read_text(encoding="utf-8")
    bounds = find_function_bounds(src, HELPER_NAME)
    if bounds is None:
        print(
            f"FAIL: helper {HELPER_NAME}() no encontrado en app.py — alguien lo borró o renombró.",
            file=sys.stderr,
        )
        return 1
    helper_start, helper_end = bounds

    matches: list[tuple[int, str]] = []
    for m in RECO_NODE_PATTERN.finditer(src):
        line_no = src.count("\n", 0, m.start()) + 1
        snippet = src[m.start(): m.end()].replace("\n", " ")[:140]
        matches.append((line_no, snippet))

    inside = [(ln, s) for (ln, s) in matches if helper_start <= ln <= helper_end]
    outside = [(ln, s) for (ln, s) in matches if not (helper_start <= ln <= helper_end)]

    print(f"[hermes_unified_check] helper {HELPER_NAME} ocupa líneas {helper_start}-{helper_end}")
    print(f"[hermes_unified_check] coincidencias totales: {len(matches)}")
    print(f"[hermes_unified_check] dentro del helper: {len(inside)}")
    print(f"[hermes_unified_check] fuera del helper: {len(outside)}")

    if len(inside) == 0:
        print(
            "FAIL: el helper unificado YA NO contiene la creación del nodo recommendation. "
            "Restaurá la lógica de register_node(..., 'recommendation', ...) dentro del helper.",
            file=sys.stderr,
        )
        return 1

    if len(inside) > 1:
        print(
            f"WARN: hay {len(inside)} creaciones DENTRO del helper. Esperado: 1. "
            "No es un error fatal (puede haber ramas), pero revisá que sean equivalentes:",
            file=sys.stderr,
        )
        for ln, sn in inside:
            print(f"  L{ln}: {sn}", file=sys.stderr)

    if outside:
        print(
            "FAIL: encontrados call-sites de register_node(..., 'recommendation', ...) "
            "FUERA del helper unificado. Esto rompe el cap+FIFO+rate-limit del sistema.",
            file=sys.stderr,
        )
        for ln, sn in outside:
            print(f"  L{ln}: {sn}", file=sys.stderr)
        print(
            f"\nAcción: mové la creación al helper {HELPER_NAME}() o llamalo desde "
            "tu nuevo call site en lugar de invocar register_node directamente.",
            file=sys.stderr,
        )
        return 1

    print("OK: única vía de creación de nodos 'recommendation' es el helper unificado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
