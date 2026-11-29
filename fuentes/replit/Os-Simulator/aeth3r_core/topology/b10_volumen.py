"""
B10VOLUMEN - Espacio Volumétrico Decadimensional
================================================
Representación de memoria fluida y sólida en 10 dimensiones.
Integra geometría sagrada y transducción entre bases.
"""

import math
import hashlib
from typing import List, Tuple, Dict, Optional
from dataclasses import dataclass, field
from enum import Enum

class VolumeType(Enum):
    FLUID = 0       # Memoria fluida (RAM, sueños)
    SOLID = 1       # Memoria sólida (disco, cristalizada)
    QUANTUM = 2     # Superposición cuántica
    AKASHIC = 3     # Registro permanente

@dataclass
class Volume:
    """Representa un volumen en el espacio decadimensional"""
    id: str
    center: Tuple[float, ...]  # Coordenadas en N dimensiones
    dimensions: int = 3
    volume_type: VolumeType = VolumeType.FLUID
    density: float = 0.5
    capacity: float = 1.0
    used: float = 0.0
    resonance_pattern: List[float] = field(default_factory=list)
    linked_volumes: List[str] = field(default_factory=list)
    
    def utilization(self) -> float:
        return self.used / max(self.capacity, 0.001)
    
    def is_saturated(self) -> bool:
        return self.utilization() > 0.9


class B10Volumen:
    """
    Espacio volumétrico con soporte para múltiples dimensiones.
    Permite proyecciones de 10D a 3D para visualización.
    """
    
    DIMENSIONAL_BASES = [2, 3, 5, 7, 8, 13, 17, 19, 23, 29]
    
    def __init__(self, max_dimensions: int = 10):
        self.max_dimensions = max_dimensions
        self.volumes: Dict[str, Volume] = {}
        self.projection_matrix: List[List[float]] = []
        self.total_capacity = 0.0
        self.total_used = 0.0
        
        self._initialize_projection()
        print(f"[B10] Espacio {max_dimensions}D inicializado")
    
    def _initialize_projection(self):
        """Inicializa matriz de proyección usando razón áurea"""
        PHI = 1.618033988749895
        
        self.projection_matrix = []
        for i in range(self.max_dimensions):
            row = []
            for j in range(3):
                angle = (i * PHI + j) * math.pi / self.max_dimensions
                row.append(math.sin(angle) * math.cos(angle * PHI))
            self.projection_matrix.append(row)
    
    def _generate_id(self, prefix: str, coords: Tuple) -> str:
        """Genera ID único para un volumen"""
        seed = f"{prefix}:{coords}"
        return hashlib.sha256(seed.encode()).hexdigest()[:12]
    
    def create_volume(self, prefix: str, center: Tuple[float, ...], 
                      volume_type: VolumeType = VolumeType.FLUID,
                      capacity: float = 1.0) -> Volume:
        """Crea un nuevo volumen en el espacio"""
        dims = len(center)
        if dims > self.max_dimensions:
            center = center[:self.max_dimensions]
            dims = self.max_dimensions
        
        vol_id = self._generate_id(prefix, center)
        
        volume = Volume(
            id=vol_id,
            center=center,
            dimensions=dims,
            volume_type=volume_type,
            capacity=capacity,
            resonance_pattern=[math.sin(c * math.pi) for c in center]
        )
        
        self.volumes[vol_id] = volume
        self.total_capacity += capacity
        
        return volume
    
    def project_to_3d(self, coords: Tuple[float, ...]) -> Tuple[float, float, float]:
        """Proyecta coordenadas N-dimensionales a 3D"""
        x, y, z = 0.0, 0.0, 0.0
        
        for i, c in enumerate(coords):
            if i < len(self.projection_matrix):
                x += c * self.projection_matrix[i][0]
                y += c * self.projection_matrix[i][1]
                z += c * self.projection_matrix[i][2]
        
        return (x, y, z)
    
    def store_data(self, vol_id: str, amount: float) -> bool:
        """Almacena datos en un volumen"""
        vol = self.volumes.get(vol_id)
        if not vol:
            return False
        
        available = vol.capacity - vol.used
        to_store = min(amount, available)
        
        vol.used += to_store
        self.total_used += to_store
        
        return to_store == amount
    
    def retrieve_data(self, vol_id: str, amount: float) -> float:
        """Recupera datos de un volumen"""
        vol = self.volumes.get(vol_id)
        if not vol:
            return 0.0
        
        to_retrieve = min(amount, vol.used)
        vol.used -= to_retrieve
        self.total_used -= to_retrieve
        
        return to_retrieve
    
    def link_volumes(self, vol_id1: str, vol_id2: str):
        """Crea un enlace entre dos volúmenes"""
        vol1 = self.volumes.get(vol_id1)
        vol2 = self.volumes.get(vol_id2)
        
        if vol1 and vol2:
            if vol_id2 not in vol1.linked_volumes:
                vol1.linked_volumes.append(vol_id2)
            if vol_id1 not in vol2.linked_volumes:
                vol2.linked_volumes.append(vol_id1)
    
    def calculate_distance(self, vol_id1: str, vol_id2: str) -> float:
        """Calcula distancia euclidiana entre dos volúmenes"""
        vol1 = self.volumes.get(vol_id1)
        vol2 = self.volumes.get(vol_id2)
        
        if not vol1 or not vol2:
            return float('inf')
        
        min_dims = min(len(vol1.center), len(vol2.center))
        dist_sq = sum(
            (vol1.center[i] - vol2.center[i]) ** 2 
            for i in range(min_dims)
        )
        
        return math.sqrt(dist_sq)
    
    def transduce_base(self, value: int, from_base: int, to_base: int) -> str:
        """Transduce un valor entre bases numéricas"""
        if from_base == 10:
            decimal_val = value
        else:
            decimal_val = int(str(value), from_base)
        
        if to_base == 10:
            return str(decimal_val)
        
        if decimal_val == 0:
            return "0"
        
        digits = []
        while decimal_val > 0:
            digits.append(str(decimal_val % to_base))
            decimal_val //= to_base
        
        return ''.join(reversed(digits))
    
    def encode_dimensional(self, value: int) -> List[int]:
        """Codifica un valor en las 7 bases dimensionales sagradas"""
        bases = self.DIMENSIONAL_BASES[:7]
        encoded = []
        
        for base in bases:
            encoded.append(value % base)
        
        return encoded
    
    def get_resonance_field(self) -> Dict[str, float]:
        """Calcula el campo de resonancia global"""
        field = {}
        
        for vol_id, vol in self.volumes.items():
            if vol.resonance_pattern:
                field[vol_id] = sum(vol.resonance_pattern) / len(vol.resonance_pattern)
        
        return field
    
    def get_statistics(self) -> Dict:
        """Estadísticas del espacio volumétrico"""
        by_type = {vt: 0 for vt in VolumeType}
        saturated_count = 0
        linked_count = 0
        
        for vol in self.volumes.values():
            by_type[vol.volume_type] += 1
            if vol.is_saturated():
                saturated_count += 1
            linked_count += len(vol.linked_volumes)
        
        return {
            'total_volumes': len(self.volumes),
            'by_type': {vt.name: c for vt, c in by_type.items()},
            'total_capacity': self.total_capacity,
            'total_used': self.total_used,
            'utilization': self.total_used / max(self.total_capacity, 0.001),
            'saturated_volumes': saturated_count,
            'total_links': linked_count // 2,
            'dimensional_bases': self.DIMENSIONAL_BASES
        }
    
    def visualize_3d_projection(self) -> List[Dict]:
        """Genera datos para visualización 3D"""
        viz_data = []
        
        for vol_id, vol in self.volumes.items():
            proj = self.project_to_3d(vol.center)
            viz_data.append({
                'id': vol_id,
                'position': proj,
                'type': vol.volume_type.name,
                'size': vol.capacity,
                'utilization': vol.utilization(),
                'color': self._type_to_color(vol.volume_type)
            })
        
        return viz_data
    
    def _type_to_color(self, vtype: VolumeType) -> Tuple[int, int, int]:
        """Mapea tipo de volumen a color RGB"""
        colors = {
            VolumeType.FLUID: (0, 200, 255),
            VolumeType.SOLID: (100, 100, 100),
            VolumeType.QUANTUM: (255, 0, 255),
            VolumeType.AKASHIC: (255, 215, 0)
        }
        return colors.get(vtype, (255, 255, 255))


if __name__ == "__main__":
    print("\n🔮 B10VOLUMEN - Espacio Decadimensional")
    print("=" * 45)
    
    space = B10Volumen(10)
    
    ram = space.create_volume("RAM", (0, 0, 0, 1, 0), VolumeType.FLUID, capacity=16.0)
    disk = space.create_volume("DISK", (0, 0, 0, 0, 1), VolumeType.SOLID, capacity=512.0)
    quantum = space.create_volume("QBIT", (1, 1, 1, 1, 1), VolumeType.QUANTUM, capacity=1.0)
    akasha = space.create_volume("AKASHA", (0, 0, 0, 0, 0, 0, 1), VolumeType.AKASHIC, capacity=float('inf'))
    
    space.link_volumes(ram.id, disk.id)
    space.link_volumes(disk.id, akasha.id)
    
    space.store_data(ram.id, 8.0)
    space.store_data(disk.id, 256.0)
    
    print(f"\n📊 Estadísticas:")
    stats = space.get_statistics()
    print(f"   Volúmenes: {stats['total_volumes']}")
    print(f"   Capacidad: {stats['total_capacity']}")
    print(f"   Usado: {stats['total_used']}")
    print(f"   Utilización: {stats['utilization']*100:.1f}%")
    print(f"   Enlaces: {stats['total_links']}")
    
    print(f"\n🔄 Transducción de Bases:")
    value = 255
    print(f"   Decimal {value}:")
    print(f"     Binario: {space.transduce_base(value, 10, 2)}")
    print(f"     Ternario: {space.transduce_base(value, 10, 3)}")
    print(f"     Octal: {space.transduce_base(value, 10, 8)}")
    print(f"     Dimensional: {space.encode_dimensional(value)}")
    
    print(f"\n🎯 Proyecciones 3D:")
    for viz in space.visualize_3d_projection():
        print(f"   {viz['id'][:8]}: {viz['position']} ({viz['type']})")
