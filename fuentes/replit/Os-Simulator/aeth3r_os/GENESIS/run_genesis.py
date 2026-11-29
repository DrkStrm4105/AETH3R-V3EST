#!/usr/bin/env python3
"""
GENESIS-LM: Script de ejecución principal.
Configura el entorno y permite entrenar/generar texto.
"""

import os
import sys

LIB_PATH = "/nix/store/xvzz97yk73hw03v5dhhz3j47ggwf1yq1-gcc-13.2.0-lib/lib"
if os.path.exists(LIB_PATH):
    current_ld = os.environ.get('LD_LIBRARY_PATH', '')
    os.environ['LD_LIBRARY_PATH'] = f"{LIB_PATH}:{current_ld}"

from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from aeth3r_os.GENESIS.tokenizer import Aeth3rTokenizer
from aeth3r_os.GENESIS.model import GenesisGPT
from aeth3r_os.GENESIS.train import GenesisTrainer, train_genesis


def quick_test():
    """Test rápido del sistema."""
    print("=== GENESIS-LM: Test Rápido ===\n")
    
    import torch
    print(f"PyTorch: {torch.__version__}")
    print(f"Device: {'CUDA' if torch.cuda.is_available() else 'CPU'}")
    
    tokenizer = Aeth3rTokenizer(vocab_size=500)
    texts = [
        "sistema ternario estado Ø potencial",
        "orden -1 estructura cristal",
        "vector +1 energia movimiento",
        "Æth3R procesa memoria bicameral",
        "sublimacion fractal dimension",
        "caos origen reset silencio",
    ]
    tokenizer.build_vocab(texts)
    
    print(f"Vocabulario: {tokenizer.get_vocab_size()} tokens")
    print(f"Tokens especiales: Ø={tokenizer.token_to_id.get('Ø')}, +1={tokenizer.token_to_id.get('+1')}, -1={tokenizer.token_to_id.get('-1')}, Æ={tokenizer.token_to_id.get('Æ')}")
    
    model = GenesisGPT(
        vocab_size=tokenizer.get_vocab_size(),
        embed_dim=64,
        num_heads=4,
        num_layers=4
    )
    
    print(f"Parámetros: {model.count_parameters():,}")
    
    prompt = "sistema"
    input_ids = tokenizer.encode(prompt, add_special=True)
    input_tensor = torch.tensor([input_ids], dtype=torch.long)
    
    generated = model.generate(input_tensor, max_new_tokens=15, temperature=0.8)
    decoded = tokenizer.decode(generated[0].tolist())
    
    print(f"\nGeneración (sin entrenar):")
    print(f"  Prompt: '{prompt}'")
    print(f"  Output: '{decoded}'")
    
    print("\n✓ Genesis-LM funcionando correctamente")
    return True


def train_quick(epochs: int = 50):
    """Entrenamiento rápido."""
    print("=== GENESIS-LM: Entrenamiento ===\n")
    return train_genesis(epochs=epochs, batch_size=4)


def generate(prompt: str, max_tokens: int = 30) -> str:
    """Genera texto a partir de un prompt."""
    import torch
    from pathlib import Path
    
    MODELS_DIR = Path(__file__).parent / "checkpoints"
    tokenizer_path = MODELS_DIR / "tokenizer.json"
    model_path = MODELS_DIR / "genesis_latest.pt"
    
    tokenizer = Aeth3rTokenizer(vocab_size=500)
    if tokenizer_path.exists():
        tokenizer.load(str(tokenizer_path))
    else:
        tokenizer.build_vocab([prompt])
    
    model = GenesisGPT(
        vocab_size=tokenizer.get_vocab_size(),
        embed_dim=64,
        num_heads=4,
        num_layers=4
    )
    
    if model_path.exists():
        checkpoint = torch.load(model_path, map_location='cpu')
        model.load_state_dict(checkpoint['model_state_dict'])
        print("[GENESIS] Modelo cargado desde checkpoint")
    else:
        print("[GENESIS] Modelo sin entrenar (aleatorio)")
    
    model.eval()
    
    input_ids = tokenizer.encode(prompt, add_special=True)
    input_tensor = torch.tensor([input_ids], dtype=torch.long)
    
    generated = model.generate(input_tensor, max_new_tokens=max_tokens, temperature=0.7)
    decoded = tokenizer.decode(generated[0].tolist())
    
    return decoded


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Genesis-LM: Motor GPT Soberano")
    parser.add_argument("--test", action="store_true", help="Ejecutar test rápido")
    parser.add_argument("--train", type=int, default=0, help="Entrenar por N epochs")
    parser.add_argument("--generate", type=str, default="", help="Generar texto desde prompt")
    
    args = parser.parse_args()
    
    if args.test:
        quick_test()
    elif args.train > 0:
        train_quick(epochs=args.train)
    elif args.generate:
        result = generate(args.generate)
        print(f"Prompt: {args.generate}")
        print(f"Output: {result}")
    else:
        quick_test()
