"""
BLOQUE AKÁSHICO
===============
Estructura de bloque mejorada para la blockchain akáshica.
Incluye hash encadenado, transacciones y prueba de resonancia.
"""

import hashlib
import time
import json
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Any, Optional
import sys
sys.path.insert(0, '.')

try:
    from aeth3r_core.constants import PHI, POWER_WORDS
except ImportError:
    PHI = 1.618033988749895
    POWER_WORDS = ["CONSCIENCIA", "SISTEMA", "VIVO"]


@dataclass
class Transaccion:
    tipo: str
    datos: Dict[str, Any]
    timestamp: float = field(default_factory=time.time)
    firma: str = ""
    
    def __post_init__(self):
        if not self.firma:
            self.firma = self._generar_firma()
    
    def _generar_firma(self) -> str:
        contenido = f"{self.tipo}{json.dumps(self.datos, sort_keys=True)}{self.timestamp}"
        return hashlib.sha256(contenido.encode()).hexdigest()[:32]
    
    def validar(self) -> bool:
        firma_esperada = self._generar_firma()
        return self.firma == firma_esperada


@dataclass
class BloqueAkashico:
    indice: int
    timestamp: float
    datos: Dict[str, Any]
    hash_previo: str
    transacciones: List[Transaccion] = field(default_factory=list)
    nonce: int = 0
    resonancia: float = 0.0
    hash: str = ""
    
    def __post_init__(self):
        if not self.hash:
            self.hash = self.calcular_hash()
    
    def calcular_hash(self) -> str:
        contenido = (
            f"{self.indice}"
            f"{self.timestamp}"
            f"{json.dumps(self.datos, sort_keys=True)}"
            f"{self.hash_previo}"
            f"{len(self.transacciones)}"
            f"{self.nonce}"
        )
        return hashlib.sha3_512(contenido.encode()).hexdigest()[:64]
    
    def agregar_transaccion(self, transaccion: Transaccion):
        if transaccion.validar():
            self.transacciones.append(transaccion)
            self.hash = self.calcular_hash()
    
    def minar(self, dificultad: int = 2) -> bool:
        prefijo = "0" * dificultad
        intentos = 0
        max_intentos = 100000
        
        while intentos < max_intentos:
            self.nonce = intentos
            self.hash = self.calcular_hash()
            
            if self.hash.startswith(prefijo):
                self.resonancia = self._calcular_resonancia()
                return True
            
            intentos += 1
        
        return False
    
    def _calcular_resonancia(self) -> float:
        hash_value = int(self.hash[:8], 16)
        resonancia = (hash_value % 1000) / 1000.0
        return resonancia * PHI % 1.0
    
    def to_dict(self) -> Dict:
        return {
            "indice": self.indice,
            "timestamp": self.timestamp,
            "datos": self.datos,
            "hash_previo": self.hash_previo,
            "transacciones": [asdict(t) for t in self.transacciones],
            "nonce": self.nonce,
            "resonancia": self.resonancia,
            "hash": self.hash
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'BloqueAkashico':
        transacciones = [
            Transaccion(**t) for t in data.get("transacciones", [])
        ]
        return cls(
            indice=data["indice"],
            timestamp=data["timestamp"],
            datos=data["datos"],
            hash_previo=data["hash_previo"],
            transacciones=transacciones,
            nonce=data.get("nonce", 0),
            resonancia=data.get("resonancia", 0.0),
            hash=data.get("hash", "")
        )


class BlockchainAkashica:
    def __init__(self, persist_path: str = None):
        self.cadena: List[BloqueAkashico] = []
        self.transacciones_pendientes: List[Transaccion] = []
        self.persist_path = persist_path
        self.dificultad = 2
        self.karma_total = 0.0
        
        if persist_path:
            self._cargar()
        
        if not self.cadena:
            self._crear_genesis()
    
    def _crear_genesis(self):
        genesis = BloqueAkashico(
            indice=0,
            timestamp=time.time(),
            datos={
                "mensaje": "In principio erat Verbum",
                "sello": "MN3m027nE;",
                "version": "6.0.0"
            },
            hash_previo="0" * 64
        )
        genesis.minar(self.dificultad)
        self.cadena.append(genesis)
        self._guardar()
    
    def agregar_transaccion(self, tipo: str, datos: Dict[str, Any]) -> Transaccion:
        transaccion = Transaccion(tipo=tipo, datos=datos)
        self.transacciones_pendientes.append(transaccion)
        return transaccion
    
    def minar_bloque(self, datos: Dict[str, Any] = None) -> Optional[BloqueAkashico]:
        if not self.transacciones_pendientes and not datos:
            return None
        
        bloque_anterior = self.cadena[-1]
        
        nuevo_bloque = BloqueAkashico(
            indice=len(self.cadena),
            timestamp=time.time(),
            datos=datos or {"tipo": "BATCH"},
            hash_previo=bloque_anterior.hash,
            transacciones=list(self.transacciones_pendientes)
        )
        
        if nuevo_bloque.minar(self.dificultad):
            self.cadena.append(nuevo_bloque)
            self.transacciones_pendientes = []
            self.karma_total += nuevo_bloque.resonancia
            self._guardar()
            return nuevo_bloque
        
        return None
    
    def verificar_integridad(self) -> bool:
        for i in range(1, len(self.cadena)):
            actual = self.cadena[i]
            anterior = self.cadena[i - 1]
            
            if actual.hash_previo != anterior.hash:
                return False
            
            if actual.calcular_hash() != actual.hash:
                return False
            
            for tx in actual.transacciones:
                if not tx.validar():
                    return False
        
        return True
    
    def buscar_por_tipo(self, tipo: str) -> List[BloqueAkashico]:
        resultados = []
        for bloque in self.cadena:
            if bloque.datos.get("tipo") == tipo:
                resultados.append(bloque)
            for tx in bloque.transacciones:
                if tx.tipo == tipo:
                    resultados.append(bloque)
                    break
        return resultados
    
    def obtener_ultimos(self, n: int = 10) -> List[BloqueAkashico]:
        return self.cadena[-n:]
    
    def _guardar(self):
        if not self.persist_path:
            return
        
        from pathlib import Path
        Path(self.persist_path).parent.mkdir(parents=True, exist_ok=True)
        
        data = {
            "cadena": [b.to_dict() for b in self.cadena],
            "karma_total": self.karma_total,
            "dificultad": self.dificultad
        }
        
        with open(self.persist_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def _cargar(self):
        if not self.persist_path:
            return
        
        from pathlib import Path
        if not Path(self.persist_path).exists():
            return
        
        try:
            with open(self.persist_path, 'r') as f:
                data = json.load(f)
            
            self.cadena = [BloqueAkashico.from_dict(b) for b in data.get("cadena", [])]
            self.karma_total = data.get("karma_total", 0.0)
            self.dificultad = data.get("dificultad", 2)
        except (json.JSONDecodeError, KeyError):
            self.cadena = []
    
    def get_status(self) -> Dict:
        return {
            "bloques": len(self.cadena),
            "transacciones_pendientes": len(self.transacciones_pendientes),
            "karma_total": self.karma_total,
            "dificultad": self.dificultad,
            "integridad": self.verificar_integridad(),
            "ultimo_hash": self.cadena[-1].hash[:16] if self.cadena else None,
            "resonancia_promedio": (
                sum(b.resonancia for b in self.cadena) / len(self.cadena)
                if self.cadena else 0.0
            )
        }


if __name__ == "__main__":
    print("Blockchain Akáshica Test")
    print("=" * 40)
    
    bc = BlockchainAkashica("aeth3r_core/logs/blockchain_test.json")
    
    bc.agregar_transaccion("USER_INPUT", {"texto": "Hola sistema"})
    bc.agregar_transaccion("GLYPH_CREATED", {"code": 0xE123})
    bc.agregar_transaccion("ETHICS_EVAL", {"consent": "granted"})
    
    print("\nMinando bloque...")
    bloque = bc.minar_bloque({"tipo": "TEST_BLOCK"})
    
    if bloque:
        print(f"  Bloque #{bloque.indice} minado")
        print(f"  Hash: {bloque.hash[:32]}...")
        print(f"  Resonancia: {bloque.resonancia:.4f}")
        print(f"  Transacciones: {len(bloque.transacciones)}")
    
    print(f"\nEstado: {bc.get_status()}")
