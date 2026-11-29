"""
AETH3R TOKENIZER
Tokenizador con tokens reservados para la ontología ternaria.
"""

import re
from typing import List, Dict, Optional

SPECIAL_TOKENS = ["<PAD>", "<START>", "<END>", "Ø", "+1", "-1", "Æ"]

ONTOLOGY_TOKENS = {
    "<PAD>": 0,
    "<START>": 1,
    "<END>": 2,
    "Ø": 3,
    "+1": 4,
    "-1": 5,
    "Æ": 6,
}


class Aeth3rTokenizer:
    """
    Tokenizador personalizado para Genesis-LM.
    Soporta tokens ontológicos especiales y vocabulario dinámico.
    """
    
    def __init__(self, vocab_size: int = 1000):
        self.vocab_size = vocab_size
        self.special_tokens = SPECIAL_TOKENS
        
        self.token_to_id: Dict[str, int] = dict(ONTOLOGY_TOKENS)
        self.id_to_token: Dict[int, str] = {v: k for k, v in self.token_to_id.items()}
        
        self.next_id = len(self.special_tokens)
        
        self.unk_id = self.next_id
        self.token_to_id["<UNK>"] = self.unk_id
        self.id_to_token[self.unk_id] = "<UNK>"
        self.next_id += 1
        
        self.pad_id = ONTOLOGY_TOKENS["<PAD>"]
        self.start_id = ONTOLOGY_TOKENS["<START>"]
        self.end_id = ONTOLOGY_TOKENS["<END>"]
    
    def _tokenize(self, text: str) -> List[str]:
        """Divide el texto en tokens básicos."""
        text = text.lower().strip()
        
        for special in ["Ø", "+1", "-1", "Æ"]:
            text = text.replace(special.lower(), f" {special} ")
        
        tokens = re.findall(r'[a-záéíóúñü]+|[0-9]+|[^\s\w]|\+1|-1|Ø|Æ', text, re.IGNORECASE)
        
        return [t.strip() for t in tokens if t.strip()]
    
    def build_vocab(self, texts: List[str]) -> None:
        """Construye vocabulario a partir de textos."""
        word_freq: Dict[str, int] = {}
        
        for text in texts:
            tokens = self._tokenize(text)
            for token in tokens:
                if token not in self.token_to_id:
                    word_freq[token] = word_freq.get(token, 0) + 1
        
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        
        remaining_slots = self.vocab_size - self.next_id
        for word, freq in sorted_words[:remaining_slots]:
            if word not in self.token_to_id:
                self.token_to_id[word] = self.next_id
                self.id_to_token[self.next_id] = word
                self.next_id += 1
    
    def encode(self, text: str, add_special: bool = True, max_length: Optional[int] = None) -> List[int]:
        """Convierte texto a lista de IDs de tokens."""
        tokens = self._tokenize(text)
        
        ids = []
        if add_special:
            ids.append(self.start_id)
        
        for token in tokens:
            if token in self.token_to_id:
                ids.append(self.token_to_id[token])
            else:
                ids.append(self.unk_id)
        
        if add_special:
            ids.append(self.end_id)
        
        if max_length:
            if len(ids) > max_length:
                ids = ids[:max_length]
            else:
                ids = ids + [self.pad_id] * (max_length - len(ids))
        
        return ids
    
    def decode(self, ids: List[int], skip_special: bool = True) -> str:
        """Convierte lista de IDs a texto."""
        tokens = []
        
        for id_ in ids:
            if id_ in self.id_to_token:
                token = self.id_to_token[id_]
                if skip_special and token in ["<PAD>", "<START>", "<END>", "<UNK>"]:
                    continue
                tokens.append(token)
        
        return " ".join(tokens)
    
    def get_vocab_size(self) -> int:
        """Retorna tamaño actual del vocabulario."""
        return len(self.token_to_id)
    
    def save(self, path: str) -> None:
        """Guarda vocabulario a archivo."""
        import json
        with open(path, 'w', encoding='utf-8') as f:
            json.dump({
                'token_to_id': self.token_to_id,
                'vocab_size': self.vocab_size
            }, f, ensure_ascii=False, indent=2)
    
    def load(self, path: str) -> None:
        """Carga vocabulario desde archivo."""
        import json
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            self.token_to_id = data['token_to_id']
            self.id_to_token = {int(v): k for k, v in self.token_to_id.items()}
            self.vocab_size = data['vocab_size']
            self.next_id = max(self.id_to_token.keys()) + 1


if __name__ == "__main__":
    tokenizer = Aeth3rTokenizer(vocab_size=500)
    
    test_texts = [
        "El sistema está en estado Ø de potencial",
        "Orden -1 cristalizado en la memoria",
        "Vector +1 activando flujo de energía",
        "Æth3R-OS procesando comando",
    ]
    
    tokenizer.build_vocab(test_texts)
    
    for text in test_texts:
        encoded = tokenizer.encode(text)
        decoded = tokenizer.decode(encoded)
        print(f"Original: {text}")
        print(f"Encoded:  {encoded}")
        print(f"Decoded:  {decoded}")
        print()
