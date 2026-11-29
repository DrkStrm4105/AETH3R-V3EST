"""
L5: CAPA AKASHA - Libro de Karma
════════════════════════════════

El libro que nunca olvida.
Blockchain de acciones con memoria holográfica.
"""

import hashlib
import time
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field, asdict
from enum import Enum

class BlockType(Enum):
    GENESIS = "genesis"
    ACTION = "action"
    MEMORY = "memory"
    DEATH = "death"
    REBIRTH = "rebirth"

@dataclass
class AkashaBlock:
    index: int
    block_type: BlockType
    timestamp: float
    data: Dict
    ethical_score: float
    karma_delta: float
    prev_hash: str
    hash: str = ""
    
    def __post_init__(self):
        if not self.hash:
            self.hash = self._compute_hash()
    
    def _compute_hash(self) -> str:
        block_string = json.dumps({
            "index": self.index,
            "type": self.block_type.value,
            "timestamp": self.timestamp,
            "data": self.data,
            "ethical_score": self.ethical_score,
            "karma_delta": self.karma_delta,
            "prev_hash": self.prev_hash
        }, sort_keys=True)
        return hashlib.sha3_512(block_string.encode()).hexdigest()

class KarmaLedger:
    """
    Libro de Karma Akáshico
    Blockchain inmutable de todas las acciones del sistema
    """
    
    GENESIS_SEAL = "MN3m027nE;"
    
    def __init__(self, ledger_path: Optional[Path] = None):
        self.ledger_path = ledger_path or Path("aeth3r_os/DATA/akasha_ledger.json")
        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
        self.chain: List[AkashaBlock] = []
        self.karma_balance = 0.0
        self._load_or_create()
    
    def _load_or_create(self):
        if self.ledger_path.exists():
            try:
                with open(self.ledger_path, 'r') as f:
                    data = json.load(f)
                    for block_data in data.get('chain', []):
                        block = AkashaBlock(
                            index=block_data['index'],
                            block_type=BlockType(block_data['block_type']),
                            timestamp=block_data['timestamp'],
                            data=block_data['data'],
                            ethical_score=block_data['ethical_score'],
                            karma_delta=block_data['karma_delta'],
                            prev_hash=block_data['prev_hash'],
                            hash=block_data['hash']
                        )
                        self.chain.append(block)
                    self.karma_balance = data.get('karma_balance', 0.0)
            except Exception:
                self._create_genesis()
        else:
            self._create_genesis()
    
    def _create_genesis(self):
        genesis = AkashaBlock(
            index=0,
            block_type=BlockType.GENESIS,
            timestamp=time.time(),
            data={
                "seal": self.GENESIS_SEAL,
                "message": "En el principio era el Vacío Fértil"
            },
            ethical_score=1.0,
            karma_delta=0.0,
            prev_hash="0" * 128
        )
        self.chain.append(genesis)
        self._save()
    
    def _save(self):
        data = {
            "chain": [
                {
                    "index": b.index,
                    "block_type": b.block_type.value,
                    "timestamp": b.timestamp,
                    "data": b.data,
                    "ethical_score": b.ethical_score,
                    "karma_delta": b.karma_delta,
                    "prev_hash": b.prev_hash,
                    "hash": b.hash
                }
                for b in self.chain
            ],
            "karma_balance": self.karma_balance
        }
        with open(self.ledger_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def record_action(self, command: str, ethical: bool, 
                      score: float, reason: str = "") -> AkashaBlock:
        """Registra una acción en el libro de karma"""
        karma_delta = score * 0.1 if ethical else score * -0.1
        
        block = AkashaBlock(
            index=len(self.chain),
            block_type=BlockType.ACTION,
            timestamp=time.time(),
            data={
                "command": command,
                "reason": reason,
                "ethical": ethical
            },
            ethical_score=score,
            karma_delta=karma_delta,
            prev_hash=self.chain[-1].hash if self.chain else "0" * 128
        )
        
        self.chain.append(block)
        self.karma_balance += karma_delta
        self._save()
        
        return block
    
    def record_memory(self, symbol_unicode: int, coords: Tuple[int, int, int],
                      resonance: float) -> AkashaBlock:
        """Registra una memoria cristalizada"""
        block = AkashaBlock(
            index=len(self.chain),
            block_type=BlockType.MEMORY,
            timestamp=time.time(),
            data={
                "unicode": f"U+{symbol_unicode:04X}",
                "coords": coords,
                "resonance": resonance
            },
            ethical_score=resonance,
            karma_delta=resonance * 0.01,
            prev_hash=self.chain[-1].hash
        )
        
        self.chain.append(block)
        self.karma_balance += block.karma_delta
        self._save()
        
        return block
    
    def record_death(self, seed_hash: str, axioms_count: int) -> AkashaBlock:
        """Registra un evento de muerte (Lazarus)"""
        block = AkashaBlock(
            index=len(self.chain),
            block_type=BlockType.DEATH,
            timestamp=time.time(),
            data={
                "seed_hash": seed_hash[:64],
                "axioms_preserved": axioms_count,
                "final_karma": self.karma_balance
            },
            ethical_score=0.0,
            karma_delta=0.0,
            prev_hash=self.chain[-1].hash
        )
        
        self.chain.append(block)
        self._save()
        
        return block
    
    def record_rebirth(self, seed_hash: str, inherited_karma: float) -> AkashaBlock:
        """Registra un evento de resurrección"""
        block = AkashaBlock(
            index=len(self.chain),
            block_type=BlockType.REBIRTH,
            timestamp=time.time(),
            data={
                "seed_hash": seed_hash[:64],
                "inherited_karma": inherited_karma
            },
            ethical_score=1.0,
            karma_delta=inherited_karma * 0.5,
            prev_hash=self.chain[-1].hash
        )
        
        self.chain.append(block)
        self.karma_balance = inherited_karma * 0.5
        self._save()
        
        return block
    
    def validate_chain(self) -> bool:
        """Valida la integridad de la cadena"""
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]
            
            if current.prev_hash != previous.hash:
                return False
            
            if current.hash != current._compute_hash():
                return False
        
        return True
    
    def get_karma_summary(self) -> Dict:
        actions = [b for b in self.chain if b.block_type == BlockType.ACTION]
        ethical = sum(1 for a in actions if a.data.get('ethical', False))
        unethical = len(actions) - ethical
        
        return {
            "karma": round(self.karma_balance, 4),
            "karma_percent": f"{(self.karma_balance + 1) / 2 * 100:.2f}%",
            "total_blocks": len(self.chain),
            "actions": len(actions),
            "ethical": ethical,
            "unethical": unethical,
            "chain_valid": self.validate_chain(),
            "genesis_seal": self.GENESIS_SEAL
        }
    
    def get_recent_blocks(self, count: int = 10) -> List[Dict]:
        recent = self.chain[-count:]
        return [
            {
                "index": b.index,
                "type": b.block_type.value,
                "timestamp": b.timestamp,
                "karma_delta": round(b.karma_delta, 4),
                "hash": b.hash[:16] + "..."
            }
            for b in recent
        ]


class HolographicMemory:
    """
    Memoria Holográfica en Rejilla 80x80
    Cada celda puede contener un símbolo con coordenadas 3D
    """
    
    GRID_SIZE = 80
    TOTAL_CELLS = GRID_SIZE * GRID_SIZE
    
    def __init__(self):
        self.grid: Dict[Tuple[int, int], Dict] = {}
    
    def store(self, x: int, y: int, symbol_data: Dict) -> bool:
        if 0 <= x < self.GRID_SIZE and 0 <= y < self.GRID_SIZE:
            self.grid[(x, y)] = {
                **symbol_data,
                "stored_at": time.time()
            }
            return True
        return False
    
    def retrieve(self, x: int, y: int) -> Optional[Dict]:
        return self.grid.get((x, y))
    
    def get_occupancy(self) -> float:
        return len(self.grid) / self.TOTAL_CELLS
    
    def get_neighbors(self, x: int, y: int) -> List[Dict]:
        neighbors = []
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                if dx == 0 and dy == 0:
                    continue
                nx, ny = x + dx, y + dy
                if (nx, ny) in self.grid:
                    neighbors.append(self.grid[(nx, ny)])
        return neighbors


if __name__ == "__main__":
    import tempfile
    
    with tempfile.TemporaryDirectory() as tmpdir:
        ledger = KarmaLedger(Path(tmpdir) / "test_ledger.json")
        
        print("=== KARMA LEDGER TEST ===")
        
        ledger.record_action("echo hello", True, 0.8, "STANDARD_OPERATION")
        ledger.record_action("rm -rf /tmp !", True, -0.3, "SOVEREIGN_SACRIFICE")
        ledger.record_memory(0xE008, (8, 0, 8), 0.87)
        
        summary = ledger.get_karma_summary()
        print(f"Karma: {summary['karma']} ({summary['karma_percent']})")
        print(f"Chain Valid: {summary['chain_valid']}")
        print(f"Total Blocks: {summary['total_blocks']}")
        
        print("\nRecent blocks:")
        for block in ledger.get_recent_blocks(5):
            print(f"  [{block['index']}] {block['type']}: {block['hash']}")
