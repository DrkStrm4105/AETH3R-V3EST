"""
GENESIS-GPT: Nano-Transformer
Implementación simplificada de la arquitectura Transformer.
Basado en "Attention is All You Need" (Vaswani et al., 2017).
"""

import math
import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import Optional, Tuple


class PositionalEncoding(nn.Module):
    """
    Codificación posicional sinusoidal.
    Permite al modelo entender el orden de los tokens.
    """
    
    def __init__(self, embed_dim: int, max_len: int = 512, dropout: float = 0.1):
        super().__init__()
        self.dropout = nn.Dropout(p=dropout)
        
        pe = torch.zeros(max_len, embed_dim)
        position = torch.arange(0, max_len, dtype=torch.float).unsqueeze(1)
        div_term = torch.exp(torch.arange(0, embed_dim, 2).float() * (-math.log(10000.0) / embed_dim))
        
        pe[:, 0::2] = torch.sin(position * div_term)
        pe[:, 1::2] = torch.cos(position * div_term)
        
        pe = pe.unsqueeze(0)
        self.register_buffer('pe', pe)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = x + self.pe[:, :x.size(1), :]
        return self.dropout(x)


class MultiHeadAttention(nn.Module):
    """
    Multi-Head Self-Attention.
    El corazón del Transformer.
    """
    
    def __init__(self, embed_dim: int, num_heads: int, dropout: float = 0.1):
        super().__init__()
        assert embed_dim % num_heads == 0, "embed_dim debe ser divisible por num_heads"
        
        self.embed_dim = embed_dim
        self.num_heads = num_heads
        self.head_dim = embed_dim // num_heads
        self.scale = self.head_dim ** -0.5
        
        self.q_proj = nn.Linear(embed_dim, embed_dim)
        self.k_proj = nn.Linear(embed_dim, embed_dim)
        self.v_proj = nn.Linear(embed_dim, embed_dim)
        self.out_proj = nn.Linear(embed_dim, embed_dim)
        
        self.dropout = nn.Dropout(dropout)
    
    def forward(
        self, 
        x: torch.Tensor, 
        mask: Optional[torch.Tensor] = None
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        batch_size, seq_len, _ = x.shape
        
        q = self.q_proj(x)
        k = self.k_proj(x)
        v = self.v_proj(x)
        
        q = q.view(batch_size, seq_len, self.num_heads, self.head_dim).transpose(1, 2)
        k = k.view(batch_size, seq_len, self.num_heads, self.head_dim).transpose(1, 2)
        v = v.view(batch_size, seq_len, self.num_heads, self.head_dim).transpose(1, 2)
        
        attn_weights = torch.matmul(q, k.transpose(-2, -1)) * self.scale
        
        if mask is not None:
            attn_weights = attn_weights.masked_fill(mask == 0, float('-inf'))
        
        attn_probs = F.softmax(attn_weights, dim=-1)
        attn_probs = self.dropout(attn_probs)
        
        attn_output = torch.matmul(attn_probs, v)
        
        attn_output = attn_output.transpose(1, 2).contiguous().view(batch_size, seq_len, self.embed_dim)
        
        output = self.out_proj(attn_output)
        
        return output, attn_probs


class FeedForward(nn.Module):
    """
    Feed-Forward Network con expansión y GELU.
    """
    
    def __init__(self, embed_dim: int, ff_dim: int = None, dropout: float = 0.1):
        super().__init__()
        ff_dim = ff_dim or embed_dim * 4
        
        self.linear1 = nn.Linear(embed_dim, ff_dim)
        self.linear2 = nn.Linear(ff_dim, embed_dim)
        self.dropout = nn.Dropout(dropout)
        self.activation = nn.GELU()
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.linear1(x)
        x = self.activation(x)
        x = self.dropout(x)
        x = self.linear2(x)
        return x


class TransformerBlock(nn.Module):
    """
    Un bloque de Transformer (Pre-LN).
    Atención + FFN con conexiones residuales.
    """
    
    def __init__(self, embed_dim: int, num_heads: int, ff_dim: int = None, dropout: float = 0.1):
        super().__init__()
        
        self.attention = MultiHeadAttention(embed_dim, num_heads, dropout)
        self.ffn = FeedForward(embed_dim, ff_dim, dropout)
        
        self.ln1 = nn.LayerNorm(embed_dim)
        self.ln2 = nn.LayerNorm(embed_dim)
        
        self.dropout = nn.Dropout(dropout)
    
    def forward(self, x: torch.Tensor, mask: Optional[torch.Tensor] = None) -> torch.Tensor:
        residual = x
        x = self.ln1(x)
        attn_out, _ = self.attention(x, mask)
        x = residual + self.dropout(attn_out)
        
        residual = x
        x = self.ln2(x)
        ff_out = self.ffn(x)
        x = residual + self.dropout(ff_out)
        
        return x


class GenesisGPT(nn.Module):
    """
    GENESIS-GPT: Nano-Transformer Generativo.
    
    Arquitectura simplificada para correr localmente:
    - Embedding Layer
    - Positional Encoding
    - N Bloques de Transformer
    - Capa de Salida (Logits)
    """
    
    def __init__(
        self,
        vocab_size: int = 1000,
        embed_dim: int = 64,
        num_heads: int = 4,
        num_layers: int = 4,
        max_seq_len: int = 128,
        dropout: float = 0.1,
        pad_token_id: int = 0
    ):
        super().__init__()
        
        self.vocab_size = vocab_size
        self.embed_dim = embed_dim
        self.max_seq_len = max_seq_len
        self.pad_token_id = pad_token_id
        
        self.token_embedding = nn.Embedding(vocab_size, embed_dim, padding_idx=pad_token_id)
        self.positional_encoding = PositionalEncoding(embed_dim, max_seq_len, dropout)
        
        self.transformer_blocks = nn.ModuleList([
            TransformerBlock(embed_dim, num_heads, dropout=dropout)
            for _ in range(num_layers)
        ])
        
        self.ln_final = nn.LayerNorm(embed_dim)
        
        self.lm_head = nn.Linear(embed_dim, vocab_size, bias=False)
        
        self.lm_head.weight = self.token_embedding.weight
        
        self._init_weights()
    
    def _init_weights(self):
        """Inicialización de pesos."""
        for module in self.modules():
            if isinstance(module, nn.Linear):
                nn.init.normal_(module.weight, mean=0.0, std=0.02)
                if module.bias is not None:
                    nn.init.zeros_(module.bias)
            elif isinstance(module, nn.Embedding):
                nn.init.normal_(module.weight, mean=0.0, std=0.02)
    
    def _create_causal_mask(self, seq_len: int, device: torch.device) -> torch.Tensor:
        """Crea máscara causal para atención autoregresiva."""
        mask = torch.tril(torch.ones(seq_len, seq_len, device=device))
        return mask.unsqueeze(0).unsqueeze(0)
    
    def forward(
        self, 
        input_ids: torch.Tensor,
        attention_mask: Optional[torch.Tensor] = None
    ) -> torch.Tensor:
        """
        Forward pass.
        
        Args:
            input_ids: [batch_size, seq_len] IDs de tokens
            attention_mask: [batch_size, seq_len] Máscara de atención
            
        Returns:
            logits: [batch_size, seq_len, vocab_size] Probabilidades de tokens
        """
        batch_size, seq_len = input_ids.shape
        device = input_ids.device
        
        x = self.token_embedding(input_ids)
        x = self.positional_encoding(x)
        
        causal_mask = self._create_causal_mask(seq_len, device)
        
        if attention_mask is not None:
            attention_mask = attention_mask.unsqueeze(1).unsqueeze(2)
            causal_mask = causal_mask * attention_mask
        
        for block in self.transformer_blocks:
            x = block(x, causal_mask)
        
        x = self.ln_final(x)
        
        logits = self.lm_head(x)
        
        return logits
    
    @torch.no_grad()
    def generate(
        self,
        input_ids: torch.Tensor,
        max_new_tokens: int = 50,
        temperature: float = 1.0,
        top_k: int = 50,
        top_p: float = 0.9
    ) -> torch.Tensor:
        """
        Genera tokens autoregressivamente.
        
        Args:
            input_ids: [batch_size, seq_len] Tokens de contexto
            max_new_tokens: Número máximo de tokens a generar
            temperature: Control de aleatoriedad
            top_k: Filtrado top-k
            top_p: Filtrado nucleus sampling
        """
        self.eval()
        
        for _ in range(max_new_tokens):
            if input_ids.size(1) > self.max_seq_len:
                input_context = input_ids[:, -self.max_seq_len:]
            else:
                input_context = input_ids
            
            logits = self.forward(input_context)
            logits = logits[:, -1, :] / temperature
            
            if top_k > 0:
                top_k_actual = min(top_k, logits.size(-1))
                values, _ = torch.topk(logits, top_k_actual)
                min_val = values[:, -1].unsqueeze(-1)
                logits = torch.where(logits < min_val, torch.full_like(logits, float('-inf')), logits)
            
            probs = F.softmax(logits, dim=-1)
            
            if top_p < 1.0:
                sorted_probs, sorted_indices = torch.sort(probs, descending=True)
                cumulative_probs = torch.cumsum(sorted_probs, dim=-1)
                
                sorted_indices_to_remove = cumulative_probs > top_p
                sorted_indices_to_remove[:, 1:] = sorted_indices_to_remove[:, :-1].clone()
                sorted_indices_to_remove[:, 0] = False
                
                indices_to_remove = sorted_indices_to_remove.scatter(1, sorted_indices, sorted_indices_to_remove)
                probs = probs.masked_fill(indices_to_remove, 0)
                probs = probs / probs.sum(dim=-1, keepdim=True)
            
            next_token = torch.multinomial(probs, num_samples=1)
            
            input_ids = torch.cat([input_ids, next_token], dim=1)
            
            if next_token.item() == 2:
                break
        
        return input_ids
    
    def count_parameters(self) -> int:
        """Cuenta parámetros entrenables."""
        return sum(p.numel() for p in self.parameters() if p.requires_grad)


if __name__ == "__main__":
    print("=== GENESIS-GPT: Nano-Transformer ===\n")
    
    model = GenesisGPT(
        vocab_size=500,
        embed_dim=64,
        num_heads=4,
        num_layers=4,
        max_seq_len=128
    )
    
    print(f"Parámetros totales: {model.count_parameters():,}")
    print(f"Tamaño de vocabulario: {model.vocab_size}")
    print(f"Dimensión de embedding: {model.embed_dim}")
    print(f"Número de cabezas: 4")
    print(f"Número de capas: 4")
    
    dummy_input = torch.randint(0, 500, (2, 32))
    logits = model(dummy_input)
    print(f"\nInput shape: {dummy_input.shape}")
    print(f"Output shape: {logits.shape}")
    
    print("\n✓ Genesis-GPT inicializado correctamente")
