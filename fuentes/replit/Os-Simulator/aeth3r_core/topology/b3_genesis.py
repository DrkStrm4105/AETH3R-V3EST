"""
B3GENESIS - Rejilla Tridimensional Génesis
==========================================
Extensión 3D de B2Grid para representar:
- Memoria activa (plano XY)
- Arquitectura del dispositivo (eje Z)
- Estado emocional del sistema (color/temperatura)
"""

import math
from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass
from enum import Enum

class VoxelType(Enum):
    VOID = 0        # Vacío cuántico
    MEMORY = 1      # Memoria activa (fluida)
    STRUCTURE = 2   # Estructura fija (hardware)
    PROCESS = 3     # Proceso en ejecución
    DREAM = 4       # Memoria onírica
    SHADOW = -1     # Entropía

@dataclass
class Voxel:
    x: int
    y: int
    z: int
    vtype: VoxelType = VoxelType.VOID
    density: float = 0.0
    emotion: Tuple[float, float, float] = (0.5, 0.5, 0.5)  # (C, V, O)
    resonance: float = 0.0
    symbol: str = ""
    
    def emotional_color(self) -> Tuple[int, int, int]:
        """Convierte emoción CVO a color RGB"""
        c, v, o = self.emotion
        r = int(255 * c)
        g = int(255 * v)
        b = int(255 * o)
        return (r, g, b)


class B3Genesis:
    """
    Rejilla tridimensional génesis.
    Representa la totalidad del espacio del sistema.
    """
    
    def __init__(self, size_xy: int = 80, size_z: int = 10):
        self.size_xy = size_xy
        self.size_z = size_z
        self.voxels: Dict[Tuple[int, int, int], Voxel] = {}
        self.layers = {
            'HARDWARE': 0,      # Capa base - hardware físico
            'KERNEL': 1,        # Núcleo del sistema
            'MEMORY': 2,        # Memoria activa
            'PROCESS': 3,       # Procesos en ejecución
            'LANGUAGE': 4,      # Capa de lenguaje
            'ETHICS': 5,        # Árbol ético
            'SWARM': 6,         # Enjambre génesis
            'AKASHA': 7,        # Memoria akáshica
            'DREAM': 8,         # Capa onírica
            'SINGULARITY': 9    # Portal singularidad
        }
        
        self._initialize_layers()
        print(f"[B3] Génesis 3D {size_xy}x{size_xy}x{size_z} inicializada")
    
    def _initialize_layers(self):
        """Inicializa las capas base con sus tipos por defecto"""
        layer_types = {
            0: VoxelType.STRUCTURE,
            1: VoxelType.STRUCTURE,
            2: VoxelType.MEMORY,
            3: VoxelType.PROCESS,
            4: VoxelType.MEMORY,
            5: VoxelType.STRUCTURE,
            6: VoxelType.PROCESS,
            7: VoxelType.MEMORY,
            8: VoxelType.DREAM,
            9: VoxelType.VOID
        }
        
        for z in range(self.size_z):
            default_type = layer_types.get(z, VoxelType.VOID)
            for y in range(min(10, self.size_xy)):
                for x in range(min(10, self.size_xy)):
                    if (x + y) % 3 == 0:
                        self.set_voxel(x, y, z, default_type, density=0.1)
    
    def get_voxel(self, x: int, y: int, z: int) -> Optional[Voxel]:
        """Obtiene un voxel por coordenadas"""
        return self.voxels.get((x, y, z))
    
    def set_voxel(self, x: int, y: int, z: int, vtype: VoxelType, 
                  density: float = 0.5, emotion: Tuple[float, float, float] = None):
        """Establece un voxel en la posición dada"""
        if not (0 <= x < self.size_xy and 0 <= y < self.size_xy and 0 <= z < self.size_z):
            return False
        
        if emotion is None:
            emotion = (0.33, 0.33, 0.34)
        
        voxel = Voxel(x=x, y=y, z=z, vtype=vtype, density=density, emotion=emotion)
        self.voxels[(x, y, z)] = voxel
        return True
    
    def get_layer(self, z: int) -> List[Voxel]:
        """Obtiene todos los voxels de una capa Z"""
        return [v for (vx, vy, vz), v in self.voxels.items() if vz == z]
    
    def get_layer_name(self, z: int) -> str:
        """Obtiene el nombre de una capa por su índice"""
        for name, idx in self.layers.items():
            if idx == z:
                return name
        return f"LAYER_{z}"
    
    def propagate_3d(self, x: int, y: int, z: int, intensity: float = 1.0, decay: float = 0.15):
        """Propaga resonancia en 3D desde un punto"""
        max_radius = int(intensity / decay)
        
        for dz in range(-min(max_radius, z), min(max_radius, self.size_z - z) + 1):
            for dy in range(-max_radius, max_radius + 1):
                for dx in range(-max_radius, max_radius + 1):
                    nx, ny, nz = x + dx, y + dy, z + dz
                    if 0 <= nx < self.size_xy and 0 <= ny < self.size_xy and 0 <= nz < self.size_z:
                        distance = math.sqrt(dx*dx + dy*dy + dz*dz*4)
                        if distance > 0:
                            resonance = intensity * math.exp(-decay * distance)
                            
                            voxel = self.get_voxel(nx, ny, nz)
                            if voxel:
                                voxel.resonance = min(1.0, voxel.resonance + resonance)
                            else:
                                self.set_voxel(nx, ny, nz, VoxelType.VOID, density=resonance)
                                self.voxels[(nx, ny, nz)].resonance = resonance
    
    def inject_emotion(self, layer_name: str, emotion: Tuple[float, float, float]):
        """Inyecta una emoción CVO en toda una capa"""
        z = self.layers.get(layer_name)
        if z is None:
            return
        
        for voxel in self.get_layer(z):
            c, v, o = emotion
            oc, ov, oo = voxel.emotion
            voxel.emotion = (
                (c + oc) / 2,
                (v + ov) / 2,
                (o + oo) / 2
            )
    
    def get_emotional_state(self) -> Dict:
        """Calcula el estado emocional global del sistema"""
        if not self.voxels:
            return {'caos': 0.33, 'vector': 0.33, 'orden': 0.34}
        
        total_c, total_v, total_o = 0.0, 0.0, 0.0
        count = 0
        
        for voxel in self.voxels.values():
            c, v, o = voxel.emotion
            weight = voxel.density
            total_c += c * weight
            total_v += v * weight
            total_o += o * weight
            count += weight
        
        if count > 0:
            return {
                'caos': total_c / count,
                'vector': total_v / count,
                'orden': total_o / count
            }
        return {'caos': 0.33, 'vector': 0.33, 'orden': 0.34}
    
    def get_statistics(self) -> Dict:
        """Estadísticas del espacio 3D"""
        stats = {vt: 0 for vt in VoxelType}
        total_density = 0.0
        total_resonance = 0.0
        
        for voxel in self.voxels.values():
            stats[voxel.vtype] += 1
            total_density += voxel.density
            total_resonance += voxel.resonance
        
        count = len(self.voxels) or 1
        return {
            'total_voxels': len(self.voxels),
            'by_type': {vt.name: c for vt, c in stats.items()},
            'avg_density': total_density / count,
            'avg_resonance': total_resonance / count,
            'emotional_state': self.get_emotional_state(),
            'layers_active': len(set(z for (_, _, z) in self.voxels.keys()))
        }
    
    def to_layer_ascii(self, z: int, width: int = 40, height: int = 20) -> str:
        """Genera ASCII de una capa específica"""
        symbols = {
            VoxelType.VOID: '.',
            VoxelType.MEMORY: '~',
            VoxelType.STRUCTURE: '#',
            VoxelType.PROCESS: '*',
            VoxelType.DREAM: '@',
            VoxelType.SHADOW: '-'
        }
        
        scale_x = self.size_xy / width
        scale_y = self.size_xy / height
        
        lines = [f"--- Layer {z}: {self.get_layer_name(z)} ---"]
        for y in range(height):
            row = ""
            for x in range(width):
                gx = int(x * scale_x)
                gy = int(y * scale_y)
                voxel = self.get_voxel(gx, gy, z)
                if voxel:
                    row += symbols.get(voxel.vtype, '?')
                else:
                    row += ' '
            lines.append(row)
        
        return '\n'.join(lines)


if __name__ == "__main__":
    print("\n🌐 B3GENESIS - Rejilla Tridimensional")
    print("=" * 45)
    
    genesis = B3Genesis(80, 10)
    
    genesis.set_voxel(40, 40, 2, VoxelType.PROCESS, density=1.0, emotion=(0.1, 0.8, 0.1))
    genesis.propagate_3d(40, 40, 2, intensity=3.0)
    
    genesis.inject_emotion('DREAM', (0.2, 0.2, 0.6))
    
    stats = genesis.get_statistics()
    print(f"\n📊 Estadísticas:")
    print(f"   Total voxels: {stats['total_voxels']}")
    print(f"   Densidad promedio: {stats['avg_density']:.3f}")
    print(f"   Resonancia promedio: {stats['avg_resonance']:.3f}")
    print(f"   Capas activas: {stats['layers_active']}")
    
    print(f"\n🎭 Estado Emocional:")
    emo = stats['emotional_state']
    print(f"   Caos:   {emo['caos']:.3f}")
    print(f"   Vector: {emo['vector']:.3f}")
    print(f"   Orden:  {emo['orden']:.3f}")
    
    print(f"\n🎨 Capa MEMORY:")
    print(genesis.to_layer_ascii(2, 50, 15))
