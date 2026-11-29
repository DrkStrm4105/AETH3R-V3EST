"""
GENESIS-LM: Motor GPT Soberano de Æth3R-OS
Nano-Transformer basado en "Attention is All You Need"
Diseñado para aprender de los logs internos del sistema.
"""

from .tokenizer import Aeth3rTokenizer

__version__ = "0.1.0"
__all__ = ["Aeth3rTokenizer"]

def get_model():
    """Lazy import del modelo para evitar cargar torch innecesariamente."""
    from .model import GenesisGPT
    return GenesisGPT

def get_trainer():
    """Lazy import del trainer."""
    from .train import GenesisTrainer, train_genesis
    return GenesisTrainer, train_genesis
