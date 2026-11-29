"""
AUTOPOIESIS - Sistema de Auto-Organización
==========================================
Flujos de autopoiesis: sueño, muerte, expansión.
El sistema se auto-genera y auto-mantiene.
"""

from .flow_controller import FlowController, SystemMode
from .lifecycle import LifecycleManager

__all__ = ['FlowController', 'SystemMode', 'LifecycleManager']
