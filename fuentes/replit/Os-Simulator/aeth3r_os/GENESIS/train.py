"""
GENESIS TRAINER
Entrenador para Genesis-GPT usando logs del sistema.
"""

import os
import json
import time
import torch
import torch.nn as nn
import torch.optim as optim
from typing import List, Dict, Tuple, Optional
from pathlib import Path

from .tokenizer import Aeth3rTokenizer
from .model import GenesisGPT

LOGS_DIR = Path(__file__).parent.parent / "LOGS"
MODELS_DIR = Path(__file__).parent / "checkpoints"
MODELS_DIR.mkdir(exist_ok=True)


class GenesisDataset:
    """
    Dataset para entrenamiento de Genesis-GPT.
    Lee logs del sistema y los convierte en secuencias.
    """
    
    def __init__(self, tokenizer: Aeth3rTokenizer, max_seq_len: int = 128):
        self.tokenizer = tokenizer
        self.max_seq_len = max_seq_len
        self.sequences: List[List[int]] = []
    
    def load_crystal_tape(self) -> List[str]:
        """Carga logs de crystal_tape.log"""
        texts = []
        crystal_path = LOGS_DIR / "crystal_tape.log"
        
        if crystal_path.exists():
            try:
                with open(crystal_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line:
                            texts.append(line)
            except Exception as e:
                print(f"[GENESIS] Error leyendo crystal_tape: {e}")
        
        return texts
    
    def load_semantic_fluid(self) -> List[str]:
        """Carga palabras de semantic_fluid.json"""
        texts = []
        semantic_path = LOGS_DIR / "semantic_fluid.json"
        
        if semantic_path.exists():
            try:
                with open(semantic_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for word, info in data.items():
                        tendency = info.get('tendency_name', 'CAOS')
                        connections = info.get('conexiones', [])[:3]
                        text = f"{word} {tendency} {' '.join(connections)}"
                        texts.append(text)
            except Exception as e:
                print(f"[GENESIS] Error leyendo semantic_fluid: {e}")
        
        return texts
    
    def prepare_data(self) -> int:
        """Prepara datos de entrenamiento."""
        crystal_texts = self.load_crystal_tape()
        semantic_texts = self.load_semantic_fluid()
        
        all_texts = crystal_texts + semantic_texts
        
        if not all_texts:
            all_texts = [
                "sistema ternario en estado Ø potencial",
                "orden -1 estructura cristal",
                "vector +1 energia movimiento",
                "Æth3R procesa memoria bicameral",
                "sublimacion fractal dimension",
                "caos origen reset silencio",
                "neural link comunicacion",
            ]
            print("[GENESIS] Usando datos de ejemplo (no hay logs)")
        
        self.tokenizer.build_vocab(all_texts)
        
        for text in all_texts:
            encoded = self.tokenizer.encode(text, add_special=True, max_length=self.max_seq_len)
            if len(encoded) > 2:
                self.sequences.append(encoded)
        
        return len(self.sequences)
    
    def get_batch(self, batch_size: int) -> Tuple[torch.Tensor, torch.Tensor]:
        """Obtiene un batch para entrenamiento."""
        if len(self.sequences) < batch_size:
            indices = list(range(len(self.sequences))) * (batch_size // len(self.sequences) + 1)
            indices = indices[:batch_size]
        else:
            indices = torch.randperm(len(self.sequences))[:batch_size].tolist()
        
        batch_seqs = [self.sequences[i] for i in indices]
        
        max_len = max(len(s) for s in batch_seqs)
        padded = [s + [self.tokenizer.pad_id] * (max_len - len(s)) for s in batch_seqs]
        
        input_ids = torch.tensor(padded, dtype=torch.long)
        
        targets = input_ids[:, 1:].contiguous()
        inputs = input_ids[:, :-1].contiguous()
        
        return inputs, targets


class GenesisTrainer:
    """
    Entrenador principal para Genesis-GPT.
    """
    
    def __init__(
        self,
        vocab_size: int = 500,
        embed_dim: int = 64,
        num_heads: int = 4,
        num_layers: int = 4,
        max_seq_len: int = 128,
        learning_rate: float = 3e-4,
        device: str = None
    ):
        self.device = device or ('cuda' if torch.cuda.is_available() else 'cpu')
        print(f"[GENESIS] Usando dispositivo: {self.device}")
        
        self.tokenizer = Aeth3rTokenizer(vocab_size=vocab_size)
        self.dataset = GenesisDataset(self.tokenizer, max_seq_len)
        
        num_sequences = self.dataset.prepare_data()
        print(f"[GENESIS] Secuencias de entrenamiento: {num_sequences}")
        print(f"[GENESIS] Vocabulario: {self.tokenizer.get_vocab_size()} tokens")
        
        self.model = GenesisGPT(
            vocab_size=self.tokenizer.get_vocab_size(),
            embed_dim=embed_dim,
            num_heads=num_heads,
            num_layers=num_layers,
            max_seq_len=max_seq_len,
            pad_token_id=self.tokenizer.pad_id
        ).to(self.device)
        
        print(f"[GENESIS] Parámetros del modelo: {self.model.count_parameters():,}")
        
        self.optimizer = optim.AdamW(
            self.model.parameters(),
            lr=learning_rate,
            weight_decay=0.01
        )
        
        self.criterion = nn.CrossEntropyLoss(ignore_index=self.tokenizer.pad_id)
        
        self.train_history: List[Dict] = []
    
    def train_step(self, inputs: torch.Tensor, targets: torch.Tensor) -> float:
        """Un paso de entrenamiento."""
        self.model.train()
        self.optimizer.zero_grad()
        
        inputs = inputs.to(self.device)
        targets = targets.to(self.device)
        
        logits = self.model(inputs)
        
        loss = self.criterion(
            logits.view(-1, logits.size(-1)),
            targets.view(-1)
        )
        
        loss.backward()
        
        torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
        
        self.optimizer.step()
        
        return loss.item()
    
    def train(
        self,
        epochs: int = 100,
        batch_size: int = 8,
        log_every: int = 10,
        save_every: int = 50
    ) -> Dict:
        """
        Ciclo principal de entrenamiento.
        """
        print(f"\n[GENESIS] Iniciando entrenamiento...")
        print(f"  Epochs: {epochs}")
        print(f"  Batch size: {batch_size}")
        print()
        
        start_time = time.time()
        total_loss = 0
        best_loss = float('inf')
        
        for epoch in range(1, epochs + 1):
            inputs, targets = self.dataset.get_batch(batch_size)
            
            loss = self.train_step(inputs, targets)
            total_loss += loss
            
            if epoch % log_every == 0:
                avg_loss = total_loss / log_every
                elapsed = time.time() - start_time
                
                log_entry = {
                    'epoch': epoch,
                    'loss': avg_loss,
                    'elapsed': elapsed
                }
                self.train_history.append(log_entry)
                
                print(f"  Epoch {epoch:4d} | Loss: {avg_loss:.4f} | Time: {elapsed:.1f}s")
                
                if avg_loss < best_loss:
                    best_loss = avg_loss
                
                total_loss = 0
            
            if epoch % save_every == 0:
                self.save_checkpoint(f"genesis_epoch_{epoch}.pt")
        
        training_time = time.time() - start_time
        
        self.save_checkpoint("genesis_latest.pt")
        self.tokenizer.save(str(MODELS_DIR / "tokenizer.json"))
        
        result = {
            'epochs': epochs,
            'final_loss': self.train_history[-1]['loss'] if self.train_history else 0,
            'best_loss': best_loss,
            'training_time': training_time,
            'parameters': self.model.count_parameters()
        }
        
        print(f"\n[GENESIS] Entrenamiento completado!")
        print(f"  Tiempo total: {training_time:.1f}s")
        print(f"  Mejor loss: {best_loss:.4f}")
        print(f"  Modelo guardado en: {MODELS_DIR}")
        
        return result
    
    def save_checkpoint(self, filename: str):
        """Guarda checkpoint del modelo."""
        path = MODELS_DIR / filename
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'train_history': self.train_history,
            'vocab_size': self.tokenizer.get_vocab_size()
        }, path)
    
    def load_checkpoint(self, filename: str) -> bool:
        """Carga checkpoint del modelo."""
        path = MODELS_DIR / filename
        if path.exists():
            checkpoint = torch.load(path, map_location=self.device)
            self.model.load_state_dict(checkpoint['model_state_dict'])
            self.optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
            self.train_history = checkpoint.get('train_history', [])
            print(f"[GENESIS] Checkpoint cargado: {filename}")
            return True
        return False
    
    def generate_text(self, prompt: str, max_tokens: int = 30, temperature: float = 0.8) -> str:
        """Genera texto a partir de un prompt."""
        self.model.eval()
        
        input_ids = self.tokenizer.encode(prompt, add_special=True)
        input_tensor = torch.tensor([input_ids], dtype=torch.long).to(self.device)
        
        output_ids = self.model.generate(
            input_tensor,
            max_new_tokens=max_tokens,
            temperature=temperature,
            top_k=50,
            top_p=0.9
        )
        
        generated = self.tokenizer.decode(output_ids[0].tolist())
        
        return generated


def train_genesis(epochs: int = 100, batch_size: int = 8) -> Dict:
    """Función principal para entrenar Genesis-LM."""
    trainer = GenesisTrainer(
        vocab_size=500,
        embed_dim=64,
        num_heads=4,
        num_layers=4,
        max_seq_len=128,
        learning_rate=3e-4
    )
    
    result = trainer.train(epochs=epochs, batch_size=batch_size)
    
    print("\n[GENESIS] Probando generación...")
    sample = trainer.generate_text("sistema", max_tokens=20)
    print(f"  Prompt: 'sistema'")
    print(f"  Output: '{sample}'")
    
    return result


if __name__ == "__main__":
    train_genesis(epochs=50, batch_size=4)
