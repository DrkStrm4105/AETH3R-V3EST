"""
L5 AKASHA - AKASHIC CHAIN
=========================
Cadena de memoria histórica en tiempo real.
Registro inmutable de todas las acciones del sistema.
"""

import hashlib
import time
import json
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path
import sys
sys.path.insert(0, '.')


@dataclass
class AkashicBlock:
    index: int
    timestamp: float
    action: str
    data: Dict[str, Any]
    karma_delta: float
    previous_hash: str
    hash: str = ""
    
    def __post_init__(self):
        if not self.hash:
            self.hash = self.calculate_hash()
    
    def calculate_hash(self) -> str:
        content = f"{self.index}{self.timestamp}{self.action}{self.data}{self.previous_hash}"
        return hashlib.sha3_512(content.encode()).hexdigest()[:64]


class AkashicChain:
    def __init__(self, persist_path: str = "aeth3r_core/logs/akasha.json"):
        self.chain: List[AkashicBlock] = []
        self.persist_path = Path(persist_path)
        self.total_karma = 0.0
        
        self._load_chain()
        
        if not self.chain:
            genesis = AkashicBlock(
                index=0,
                timestamp=time.time(),
                action="GENESIS",
                data={"message": "In principio erat Verbum"},
                karma_delta=0.0,
                previous_hash="0" * 64
            )
            self.chain.append(genesis)
            self._save_chain()
        
        print(f"[L5] Cadena Akáshica Activa ({len(self.chain)} bloques)")
    
    def _load_chain(self):
        if self.persist_path.exists():
            try:
                with open(self.persist_path, 'r') as f:
                    data = json.load(f)
                    self.chain = [
                        AkashicBlock(**block) for block in data.get('chain', [])
                    ]
                    self.total_karma = data.get('total_karma', 0.0)
            except (json.JSONDecodeError, KeyError):
                self.chain = []
    
    def _save_chain(self):
        self.persist_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.persist_path, 'w') as f:
            json.dump({
                'chain': [asdict(block) for block in self.chain],
                'total_karma': self.total_karma
            }, f, indent=2)
    
    def record(self, action: str, data: Dict[str, Any], 
               karma_delta: float = 0.0) -> AkashicBlock:
        previous_block = self.chain[-1]
        
        block = AkashicBlock(
            index=len(self.chain),
            timestamp=time.time(),
            action=action,
            data=data,
            karma_delta=karma_delta,
            previous_hash=previous_block.hash
        )
        
        self.chain.append(block)
        self.total_karma += karma_delta
        
        if len(self.chain) % 10 == 0:
            self._save_chain()
        
        return block
    
    def get_block(self, index: int) -> Optional[AkashicBlock]:
        if 0 <= index < len(self.chain):
            return self.chain[index]
        return None
    
    def get_recent(self, count: int = 10) -> List[AkashicBlock]:
        return self.chain[-count:]
    
    def search(self, action_pattern: str) -> List[AkashicBlock]:
        return [
            block for block in self.chain
            if action_pattern.lower() in block.action.lower()
        ]
    
    def verify_integrity(self) -> bool:
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i-1]
            
            if current.previous_hash != previous.hash:
                return False
            
            if current.calculate_hash() != current.hash:
                return False
        
        return True
    
    def get_karma_history(self) -> List[Tuple[float, float]]:
        history = []
        cumulative = 0.0
        for block in self.chain:
            cumulative += block.karma_delta
            history.append((block.timestamp, cumulative))
        return history
    
    def get_status(self) -> Dict:
        return {
            "blocks": len(self.chain),
            "total_karma": self.total_karma,
            "integrity": self.verify_integrity(),
            "genesis_hash": self.chain[0].hash[:16] if self.chain else None,
            "latest_hash": self.chain[-1].hash[:16] if self.chain else None
        }


if __name__ == "__main__":
    chain = AkashicChain("aeth3r_core/logs/akasha_test.json")
    
    print("\nRegistrando acciones...")
    chain.record("USER_INPUT", {"text": "Hola sistema"}, 0.1)
    chain.record("GLYPH_CREATED", {"code_point": 0xE123}, 0.05)
    chain.record("ETHICS_EVAL", {"consent": "granted"}, 0.1)
    
    print(f"\nIntegridad: {'✓' if chain.verify_integrity() else '✗'}")
    print(f"Estado: {chain.get_status()}")
    
    print("\nÚltimos bloques:")
    for block in chain.get_recent(3):
        print(f"  [{block.index}] {block.action} (karma: {block.karma_delta:+.2f})")
