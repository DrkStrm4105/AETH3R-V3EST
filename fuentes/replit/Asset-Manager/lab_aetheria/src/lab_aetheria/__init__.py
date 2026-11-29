"""
Laboratorio Æth3RÍA — módulo principal.

Principio rector: conservar posibilidades hasta que los datos obliguen a colapsarlas (F.3).
Implementación del protocolo de fundación BR0.
"""

from lab_aetheria.ambito import Ambito
from lab_aetheria.sellado import Sello, NivelSellado
from lab_aetheria.metricas import VectorMetricas

__all__ = ["Ambito", "Sello", "NivelSellado", "VectorMetricas"]
__version__ = "0.2.0"
