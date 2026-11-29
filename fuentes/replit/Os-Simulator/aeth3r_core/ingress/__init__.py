"""Ingress adapters: traducen sobres externos a NodePacket canónico.

Módulo hoja: NO importa `server.*` a nivel de módulo (el bus se resuelve
lazy dentro de la función). Ver docs/G6GEM_ADAPTER_SPEC.md.
"""

from aeth3r_core.ingress.g6gem_adapter import adapt_g6gem

__all__ = ["adapt_g6gem"]
