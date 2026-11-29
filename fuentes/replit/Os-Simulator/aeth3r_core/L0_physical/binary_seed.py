"""
L0 PHYSICAL - BINARY SEED
=========================
Simulación de la semilla física y gestión de memoria binaria.
La sombra del mundo físico proyectada en el sistema simbólico.
"""

import random
import time
import hashlib
from typing import Dict, List, Optional
import sys
sys.path.insert(0, '.')

try:
    from aeth3r_core.constants import PHYSICAL_MEMORY_LIMIT_MB, PHI
except ImportError:
    PHYSICAL_MEMORY_LIMIT_MB = 512
    PHI = 1.618033988749895


class MemoryBlock:
    def __init__(self, block_id: str, size_bytes: int, data: bytes = None):
        self.block_id = block_id
        self.size_bytes = size_bytes
        self.data = data or bytes(size_bytes)
        self.created_at = time.time()
        self.access_count = 0
        self.entropy = random.random()
    
    def access(self) -> bytes:
        self.access_count += 1
        return self.data
    
    def write(self, data: bytes):
        self.data = data[:self.size_bytes]
        self.entropy = self._calculate_entropy()
    
    def _calculate_entropy(self) -> float:
        if not self.data:
            return 0.0
        byte_counts = [0] * 256
        for byte in self.data:
            byte_counts[byte] += 1
        entropy = 0.0
        length = len(self.data)
        for count in byte_counts:
            if count > 0:
                p = count / length
                entropy -= p * (p if p == 0 else (p * 3.321928))
        return min(1.0, entropy / 8.0)


class BinarySeed:
    def __init__(self, memory_limit_mb: int = None):
        self.memory_limit = (memory_limit_mb or PHYSICAL_MEMORY_LIMIT_MB) * 1024 * 1024
        self.allocated_blocks: Dict[str, MemoryBlock] = {}
        self.total_allocated = 0
        self.seed_hash = hashlib.sha256(str(time.time()).encode()).hexdigest()[:16]
        self._entropy_history: List[float] = []
        print(f"[L0] Semilla Binaria Inicializada")
        print(f"     Capacidad: {self.memory_limit // (1024*1024)}MB")
        print(f"     Seed Hash: {self.seed_hash}")
    
    def allocate(self, block_id: str, size_bytes: int) -> bool:
        if self.total_allocated + size_bytes > self.memory_limit:
            print(f"[L0] ERROR: Memoria insuficiente para bloque '{block_id}'")
            return False
        
        if block_id in self.allocated_blocks:
            print(f"[L0] WARN: Bloque '{block_id}' ya existe, sobrescribiendo")
            self.deallocate(block_id)
        
        block = MemoryBlock(block_id, size_bytes)
        self.allocated_blocks[block_id] = block
        self.total_allocated += size_bytes
        
        return True
    
    def deallocate(self, block_id: str) -> bool:
        if block_id not in self.allocated_blocks:
            return False
        
        block = self.allocated_blocks.pop(block_id)
        self.total_allocated -= block.size_bytes
        return True
    
    def read(self, block_id: str) -> Optional[bytes]:
        if block_id not in self.allocated_blocks:
            return None
        return self.allocated_blocks[block_id].access()
    
    def write(self, block_id: str, data: bytes) -> bool:
        if block_id not in self.allocated_blocks:
            return False
        self.allocated_blocks[block_id].write(data)
        return True
    
    def entropy_check(self) -> float:
        if not self.allocated_blocks:
            base_entropy = random.random() * 0.3
        else:
            total_entropy = sum(b.entropy for b in self.allocated_blocks.values())
            base_entropy = total_entropy / len(self.allocated_blocks)
        
        cosmic_noise = random.random() * 0.1
        entropy = base_entropy + cosmic_noise
        
        self._entropy_history.append(entropy)
        if len(self._entropy_history) > 100:
            self._entropy_history = self._entropy_history[-100:]
        
        return min(1.0, entropy)
    
    def get_entropy_trend(self) -> str:
        if len(self._entropy_history) < 2:
            return "STABLE"
        
        recent = self._entropy_history[-10:]
        older = self._entropy_history[-20:-10] if len(self._entropy_history) >= 20 else self._entropy_history[:10]
        
        avg_recent = sum(recent) / len(recent)
        avg_older = sum(older) / len(older) if older else avg_recent
        
        diff = avg_recent - avg_older
        if diff > 0.1:
            return "INCREASING"
        elif diff < -0.1:
            return "DECREASING"
        return "STABLE"
    
    def fibonacci_allocation(self, base_size: int = 1024, levels: int = 7) -> List[str]:
        allocated_ids = []
        fib = [1, 1]
        for _ in range(levels - 2):
            fib.append(fib[-1] + fib[-2])
        
        for i, f in enumerate(fib[:levels]):
            size = int(base_size * f * PHI)
            block_id = f"fib_block_{i}"
            if self.allocate(block_id, size):
                allocated_ids.append(block_id)
        
        return allocated_ids
    
    def get_status(self) -> Dict:
        return {
            "seed_hash": self.seed_hash,
            "memory_limit_mb": self.memory_limit // (1024 * 1024),
            "allocated_mb": self.total_allocated / (1024 * 1024),
            "free_mb": (self.memory_limit - self.total_allocated) / (1024 * 1024),
            "block_count": len(self.allocated_blocks),
            "entropy": self.entropy_check(),
            "entropy_trend": self.get_entropy_trend()
        }


if __name__ == "__main__":
    seed = BinarySeed()
    seed.allocate("test_block", 4096)
    seed.write("test_block", b"Hello from L0 Physical Layer")
    
    print(f"\nEstado: {seed.get_status()}")
    print(f"Entropía: {seed.entropy_check():.4f}")
    print(f"Tendencia: {seed.get_entropy_trend()}")
