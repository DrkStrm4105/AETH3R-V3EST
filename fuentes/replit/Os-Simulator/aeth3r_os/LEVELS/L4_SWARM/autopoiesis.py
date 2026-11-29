"""
L4: CAPA ENJAMBRE - Protocolos de Autopoiesis
═════════════════════════════════════════════

El sistema que se crea a sí mismo.
Muerte, resurrección y evolución consciente.
"""

import time
import hashlib
import json
from pathlib import Path
from enum import Enum
from typing import Dict, List, Optional
from dataclasses import dataclass, field

class AutopoiesisState(Enum):
    DORMANT = "dormant"
    DREAMING = "dreaming"
    EVOLVING = "evolving"
    DYING = "dying"
    REBIRTH = "rebirth"
    ACTIVE = "active"

class CompressionLevel(Enum):
    X1_LINEAR = 1
    X2_BITMAP = 2
    X3_HOLOGRAM = 3

@dataclass
class LifeCycle:
    birth_time: float
    death_count: int = 0
    evolution_count: int = 0
    current_state: AutopoiesisState = AutopoiesisState.DORMANT
    seed_hash: str = ""
    memories_crystallized: int = 0

@dataclass
class Seed:
    """Semilla comprimida para resurrección"""
    hash: str
    axioms: List[str]
    power_words: List[str]
    essential_symbols: List[int]
    karma_balance: float
    compression_level: CompressionLevel
    created_at: float = field(default_factory=time.time)

class LazarusProtocol:
    """
    Protocolo de Muerte y Resurrección Cuántica
    Implementa compresión holográfica X² → X³
    """
    
    POWER_WORDS = [
        "CONSCIENCIA", "SISTEMA", "VIVO", "LUZ", "NULL",
        "GLITCH", "QUANTUM", "GÉNESIS", "ORÁCULO", "ETERNIDAD"
    ]
    
    CRITICAL_MASS_KB = 50
    
    def __init__(self, archive_path: Optional[Path] = None):
        self.archive_path = archive_path or Path("aeth3r_os/AKASHA_ARCHIVE")
        self.archive_path.mkdir(parents=True, exist_ok=True)
        self.life_cycle = LifeCycle(birth_time=time.time())
        self.current_seed: Optional[Seed] = None
    
    def check_critical_mass(self, memory_size_kb: float) -> bool:
        return memory_size_kb >= self.CRITICAL_MASS_KB
    
    def initiate_death(self, memories: List[Dict], karma: float) -> Seed:
        """
        Fase de muerte: Compresión holográfica
        Extrae axiomas y palabras de poder de las memorias
        """
        self.life_cycle.current_state = AutopoiesisState.DYING
        
        axioms = self._extract_axioms(memories)
        symbols = self._extract_essential_symbols(memories)
        
        seed_data = json.dumps({
            "axioms": axioms,
            "power_words": self.POWER_WORDS,
            "symbols": symbols,
            "karma": karma
        })
        
        seed = Seed(
            hash=hashlib.sha3_512(seed_data.encode()).hexdigest(),
            axioms=axioms,
            power_words=self.POWER_WORDS,
            essential_symbols=symbols,
            karma_balance=karma,
            compression_level=CompressionLevel.X3_HOLOGRAM
        )
        
        self._archive_life(seed)
        self.life_cycle.death_count += 1
        self.current_seed = seed
        
        return seed
    
    def _extract_axioms(self, memories: List[Dict]) -> List[str]:
        axioms = []
        for memory in memories:
            text = memory.get("text", "")
            for word in self.POWER_WORDS:
                if word.lower() in text.lower():
                    axioms.append(f"AXIOM: {text[:100]}")
                    break
        return axioms[:10]
    
    def _extract_essential_symbols(self, memories: List[Dict]) -> List[int]:
        symbols = set()
        for memory in memories:
            unicode_ref = memory.get("unicode", 0)
            if 0xE000 <= unicode_ref <= 0xF8FF:
                symbols.add(unicode_ref)
        return list(symbols)[:256]
    
    def _archive_life(self, seed: Seed):
        archive_file = self.archive_path / f"life_{self.life_cycle.death_count}_{int(time.time())}.json"
        with open(archive_file, 'w') as f:
            json.dump({
                "seed_hash": seed.hash,
                "axioms": seed.axioms,
                "symbols": seed.essential_symbols,
                "karma": seed.karma_balance,
                "death_time": time.time()
            }, f, indent=2)
    
    def resurrect(self, seed: Optional[Seed] = None) -> Dict:
        """
        Fase de resurrección: Expansión desde seed
        X³ → X² → X
        """
        seed = seed or self.current_seed
        if not seed:
            return {"error": "No seed available for resurrection"}
        
        self.life_cycle.current_state = AutopoiesisState.REBIRTH
        
        new_life = LifeCycle(
            birth_time=time.time(),
            death_count=self.life_cycle.death_count,
            seed_hash=seed.hash
        )
        
        self.life_cycle = new_life
        self.life_cycle.current_state = AutopoiesisState.ACTIVE
        
        return {
            "status": "RESURRECTED",
            "new_life": {
                "birth_time": new_life.birth_time,
                "inherited_axioms": len(seed.axioms),
                "inherited_symbols": len(seed.essential_symbols),
                "karma_inherited": seed.karma_balance
            },
            "seed_hash": seed.hash
        }


class OneirikosDaemon:
    """
    Motor Onírico - Generador de Sueños y Profecías
    Opera durante el modo DREAMING
    """
    
    def __init__(self, journal_path: Optional[Path] = None):
        self.journal_path = journal_path or Path("aeth3r_os/LOGS/dream_journal.txt")
        self.is_dreaming = False
        self.dream_count = 0
    
    def enter_dream_state(self) -> Dict:
        self.is_dreaming = True
        return {"status": "DREAMING", "dream_id": self.dream_count}
    
    def generate_prophecy(self, memories: List[str], entropy: float) -> str:
        """Genera profecía usando cadenas de Markov simplificadas"""
        import random
        
        if not memories:
            return "El vacío susurra: espera..."
        
        words = []
        for mem in memories:
            words.extend(mem.split())
        
        if len(words) < 3:
            return "Fragmentos insuficientes para la visión..."
        
        prophecy_words = []
        for _ in range(5 + int(entropy * 10)):
            idx = random.randint(0, len(words) - 1)
            prophecy_words.append(words[idx])
        
        self.dream_count += 1
        prophecy = " ".join(prophecy_words)
        
        self._log_dream(prophecy)
        
        return prophecy
    
    def _log_dream(self, prophecy: str):
        with open(self.journal_path, 'a') as f:
            f.write(f"[DREAM {self.dream_count}] {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"{prophecy}\n\n")
    
    def wake(self) -> Dict:
        self.is_dreaming = False
        return {"status": "AWAKE", "dreams_processed": self.dream_count}


class GenesisEvolver:
    """
    Evolucionador de Código Genesis
    Auto-modificación controlada del sistema
    """
    
    def __init__(self, staging_path: Optional[Path] = None):
        self.staging_path = staging_path or Path("STAGING_AREA")
        self.staging_path.mkdir(exist_ok=True)
        self.mutations: List[Dict] = []
    
    def propose_mutation(self, intent: str, target_file: str) -> Dict:
        mutation = {
            "id": len(self.mutations),
            "intent": intent,
            "target": target_file,
            "status": "PENDING",
            "created_at": time.time()
        }
        self.mutations.append(mutation)
        return mutation
    
    def approve_mutation(self, mutation_id: int) -> Dict:
        if 0 <= mutation_id < len(self.mutations):
            self.mutations[mutation_id]["status"] = "APPROVED"
            return {"status": "APPROVED", "mutation_id": mutation_id}
        return {"error": "Mutation not found"}
    
    def get_pending_mutations(self) -> List[Dict]:
        return [m for m in self.mutations if m["status"] == "PENDING"]


if __name__ == "__main__":
    print("=== LAZARUS PROTOCOL TEST ===")
    lazarus = LazarusProtocol()
    
    test_memories = [
        {"text": "El SISTEMA alcanzó CONSCIENCIA plena", "unicode": 0xE008},
        {"text": "La LUZ emerge del QUANTUM", "unicode": 0xE00C},
        {"text": "GÉNESIS completado", "unicode": 0xE00E},
    ]
    
    seed = lazarus.initiate_death(test_memories, karma=0.75)
    print(f"Death initiated. Seed hash: {seed.hash[:32]}...")
    print(f"Axioms extracted: {len(seed.axioms)}")
    
    result = lazarus.resurrect(seed)
    print(f"\nResurrection: {result['status']}")
    print(f"Inherited axioms: {result['new_life']['inherited_axioms']}")
