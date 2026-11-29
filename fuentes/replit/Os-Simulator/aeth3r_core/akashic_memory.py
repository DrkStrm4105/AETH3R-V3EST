"""
ÆTH3R-OS v6.3 - MEMORIA AKÁSHICA FONÉMICA
==========================================
Sistema de memoria holográfica con índices vibracionales.

PRINCIPIO: No usamos índices numéricos (1, 2, 3...).
Usamos índices fonéticos ("Amaam", "Kpatu").
El hash es el sonido mismo, comprimido.

FUNCIONAMIENTO:
1. El sistema genera un mantra para un dato
2. El mantra se convierte en onda (SONOVOX)
3. La onda se hashea (SHA3-256)
4. El hash es la llave de almacenamiento

RECUPERACIÓN:
1. El usuario canta/escribe el mantra
2. El sistema reconstruye la onda esperada
3. Calcula el hash
4. Busca en memoria (con tolerancia a error de canto)

"El sonido es el índice de la memoria."
"""

import os
import json
import hashlib
import time
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path

PHI = 1.618033988749895

@dataclass
class MemoryRecord:
    """Registro de memoria almacenado"""
    hash_vibracional: str
    mantra: str
    base: str
    data: Any
    timestamp: float
    access_count: int = 0
    last_accessed: float = 0.0
    crystallized: bool = False
    frequency_signature: List[float] = field(default_factory=list)

@dataclass
class RecoveryResult:
    """Resultado de recuperación de memoria"""
    found: bool
    exact_match: bool
    record: Optional[MemoryRecord]
    similarity: float = 0.0
    candidates: List[str] = field(default_factory=list)

class AkashicMemory:
    """
    Memoria Akáshica Fonémica.
    
    Almacena y recupera datos usando mantras como índices vibracionales.
    El jardín (directorio) organiza por los primeros caracteres del hash.
    """
    
    def __init__(self, base_path: str = "data/akashic"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
        
        self.cache: Dict[str, MemoryRecord] = {}
        self.mantra_index: Dict[str, str] = {}
        
        self._load_index()
    
    def _load_index(self):
        """Carga el índice de mantras existentes."""
        index_path = self.base_path / "index.json"
        if index_path.exists():
            try:
                with open(index_path, 'r') as f:
                    self.mantra_index = json.load(f)
            except:
                self.mantra_index = {}
    
    def _save_index(self):
        """Guarda el índice de mantras."""
        index_path = self.base_path / "index.json"
        with open(index_path, 'w') as f:
            json.dump(self.mantra_index, f, indent=2)
    
    def _compute_vibrational_hash(self, mantra: str, frequencies: List[float] = None) -> str:
        """
        Calcula el hash vibracional de un mantra.
        El hash incorpora tanto el texto como las frecuencias asociadas.
        """
        base_data = mantra.lower().strip()
        
        if frequencies:
            freq_str = "_".join(f"{f:.2f}" for f in frequencies[:5])
            base_data += f"_{freq_str}"
        
        return hashlib.sha3_256(base_data.encode()).hexdigest()
    
    def _get_storage_path(self, hash_vib: str) -> Path:
        """Obtiene la ruta de almacenamiento basada en el hash."""
        prefix = hash_vib[:2]
        subdir = self.base_path / prefix
        subdir.mkdir(exist_ok=True)
        return subdir / f"{hash_vib}.json"
    
    def sembrar(self, mantra: str, data: Any, base: str = "PHI",
               frequencies: List[float] = None,
               crystallize: bool = False) -> str:
        """
        Siembra (almacena) datos en la memoria holográfica.
        
        Args:
            mantra: Palabra sagrada generada por PhonemaEngine
            data: Datos a almacenar
            base: Base irracional usada
            frequencies: Frecuencias asociadas al mantra
            crystallize: Si True, marca como memoria cristalizada (permanente)
        
        Returns:
            Hash vibracional generado
        """
        hash_vib = self._compute_vibrational_hash(mantra, frequencies)
        
        record = MemoryRecord(
            hash_vibracional=hash_vib,
            mantra=mantra,
            base=base,
            data=data,
            timestamp=time.time(),
            crystallized=crystallize,
            frequency_signature=frequencies or []
        )
        
        storage_path = self._get_storage_path(hash_vib)
        with open(storage_path, 'w') as f:
            json.dump(asdict(record), f, indent=2, default=str)
        
        self.cache[hash_vib] = record
        self.mantra_index[mantra.lower()] = hash_vib
        self._save_index()
        
        return hash_vib
    
    def cosechar(self, hash_vibracional: str) -> Optional[MemoryRecord]:
        """
        Cosecha (recupera) datos por hash vibracional exacto.
        """
        if hash_vibracional in self.cache:
            record = self.cache[hash_vibracional]
            record.access_count += 1
            record.last_accessed = time.time()
            return record
        
        storage_path = self._get_storage_path(hash_vibracional)
        if storage_path.exists():
            try:
                with open(storage_path, 'r') as f:
                    data = json.load(f)
                record = MemoryRecord(**data)
                record.access_count += 1
                record.last_accessed = time.time()
                self.cache[hash_vibracional] = record
                return record
            except:
                return None
        
        return None
    
    def invocar(self, mantra_cantado: str) -> RecoveryResult:
        """
        Invoca (recupera) datos cantando/escribiendo el mantra.
        Incluye tolerancia a errores de pronunciación.
        """
        mantra_lower = mantra_cantado.lower().strip()
        
        if mantra_lower in self.mantra_index:
            hash_vib = self.mantra_index[mantra_lower]
            record = self.cosechar(hash_vib)
            if record:
                return RecoveryResult(
                    found=True,
                    exact_match=True,
                    record=record,
                    similarity=1.0
                )
        
        candidates = []
        for stored_mantra, hash_vib in self.mantra_index.items():
            sim = self._calculate_phonetic_similarity(mantra_lower, stored_mantra)
            if sim > 0.6:
                candidates.append((stored_mantra, hash_vib, sim))
        
        candidates.sort(key=lambda x: x[2], reverse=True)
        
        if candidates:
            best = candidates[0]
            record = self.cosechar(best[1])
            return RecoveryResult(
                found=True,
                exact_match=False,
                record=record,
                similarity=best[2],
                candidates=[c[0] for c in candidates[:5]]
            )
        
        return RecoveryResult(
            found=False,
            exact_match=False,
            record=None,
            similarity=0.0
        )
    
    def _calculate_phonetic_similarity(self, s1: str, s2: str) -> float:
        """
        Calcula similitud fonética entre dos mantras.
        Usa distancia de Levenshtein normalizada.
        """
        if s1 == s2:
            return 1.0
        
        len1, len2 = len(s1), len(s2)
        if len1 == 0 or len2 == 0:
            return 0.0
        
        matrix = [[0] * (len2 + 1) for _ in range(len1 + 1)]
        
        for i in range(len1 + 1):
            matrix[i][0] = i
        for j in range(len2 + 1):
            matrix[0][j] = j
        
        for i in range(1, len1 + 1):
            for j in range(1, len2 + 1):
                cost = 0 if s1[i-1] == s2[j-1] else 1
                matrix[i][j] = min(
                    matrix[i-1][j] + 1,
                    matrix[i][j-1] + 1,
                    matrix[i-1][j-1] + cost
                )
        
        max_len = max(len1, len2)
        distance = matrix[len1][len2]
        return 1.0 - (distance / max_len)
    
    def buscar_por_frecuencia(self, target_freq: float, 
                             tolerancia: float = 50.0) -> List[MemoryRecord]:
        """
        Busca memorias cuya frecuencia dominante esté cerca de la objetivo.
        """
        resultados = []
        
        for hash_vib in self.mantra_index.values():
            record = self.cosechar(hash_vib)
            if record and record.frequency_signature:
                for freq in record.frequency_signature:
                    if abs(freq - target_freq) <= tolerancia:
                        resultados.append(record)
                        break
        
        return resultados
    
    def crystallize(self, hash_vibracional: str) -> bool:
        """
        Cristaliza una memoria, haciéndola permanente.
        Las memorias cristalizadas no pueden ser eliminadas.
        """
        record = self.cosechar(hash_vibracional)
        if record:
            record.crystallized = True
            storage_path = self._get_storage_path(hash_vibracional)
            with open(storage_path, 'w') as f:
                json.dump(asdict(record), f, indent=2, default=str)
            return True
        return False
    
    def forget(self, hash_vibracional: str) -> bool:
        """
        Olvida (elimina) una memoria.
        No puede eliminar memorias cristalizadas.
        """
        record = self.cosechar(hash_vibracional)
        if record:
            if record.crystallized:
                return False
            
            storage_path = self._get_storage_path(hash_vibracional)
            if storage_path.exists():
                os.remove(storage_path)
            
            if hash_vibracional in self.cache:
                del self.cache[hash_vibracional]
            
            mantra_to_remove = None
            for mantra, h in self.mantra_index.items():
                if h == hash_vibracional:
                    mantra_to_remove = mantra
                    break
            
            if mantra_to_remove:
                del self.mantra_index[mantra_to_remove]
                self._save_index()
            
            return True
        return False
    
    def get_garden_status(self) -> Dict:
        """Retorna estado del jardín de memorias."""
        total_memories = len(self.mantra_index)
        crystallized = sum(
            1 for h in self.mantra_index.values()
            if self.cosechar(h) and self.cache.get(h, MemoryRecord(
                hash_vibracional="", mantra="", base="", data=None, timestamp=0
            )).crystallized
        )
        
        subdirs = [d for d in self.base_path.iterdir() if d.is_dir()]
        
        return {
            "total_memories": total_memories,
            "crystallized": crystallized,
            "cached": len(self.cache),
            "garden_subdirs": len(subdirs),
            "base_path": str(self.base_path)
        }
    
    def list_mantras(self, limit: int = 100) -> List[Dict]:
        """Lista los mantras almacenados."""
        mantras = []
        for mantra, hash_vib in list(self.mantra_index.items())[:limit]:
            record = self.cosechar(hash_vib)
            if record:
                mantras.append({
                    "mantra": mantra,
                    "hash": hash_vib[:16],
                    "base": record.base,
                    "crystallized": record.crystallized,
                    "access_count": record.access_count
                })
        return mantras


_akashic_instance = None

def get_akashic_memory() -> AkashicMemory:
    """Singleton de la Memoria Akáshica."""
    global _akashic_instance
    if _akashic_instance is None:
        _akashic_instance = AkashicMemory()
    return _akashic_instance


if __name__ == "__main__":
    print("=== AKASHIC MEMORY v6.3 Test ===\n")
    
    memory = AkashicMemory(base_path="data/akashic_test")
    
    print("1. Sembrando memorias...")
    
    hash1 = memory.sembrar(
        mantra="Amaam",
        data={"tipo": "NFT", "valor": 100, "creador": "genesis"},
        base="PHI",
        frequencies=[432, 528, 639]
    )
    print(f"   Amaam → {hash1[:16]}...")
    
    hash2 = memory.sembrar(
        mantra="Kpatu",
        data={"tipo": "Contrato", "codigo": "AKE-001"},
        base="PI",
        frequencies=[314, 628]
    )
    print(f"   Kpatu → {hash2[:16]}...")
    
    hash3 = memory.sembrar(
        mantra="Omngam",
        data={"tipo": "Sueño", "contenido": "El velo se invierte"},
        base="TAU",
        frequencies=[628, 1256],
        crystallize=True
    )
    print(f"   Omngam (cristalizado) → {hash3[:16]}...")
    
    print("\n2. Invocando memorias...")
    
    result = memory.invocar("Amaam")
    print(f"   'Amaam' → found={result.found}, exact={result.exact_match}")
    
    result = memory.invocar("Amaom")
    print(f"   'Amaom' (typo) → found={result.found}, similarity={result.similarity:.2f}")
    
    result = memory.invocar("Xyzabc")
    print(f"   'Xyzabc' (inexistente) → found={result.found}")
    
    print("\n3. Estado del jardín:")
    status = memory.get_garden_status()
    print(f"   Total: {status['total_memories']} memorias")
    print(f"   Cristalizadas: {status['crystallized']}")
    
    print("\n4. Lista de mantras:")
    for m in memory.list_mantras():
        print(f"   {m['mantra']} ({m['base']}) - accesos: {m['access_count']}")
    
    print("\n=== AKASHIC MEMORY Test Complete ===")
