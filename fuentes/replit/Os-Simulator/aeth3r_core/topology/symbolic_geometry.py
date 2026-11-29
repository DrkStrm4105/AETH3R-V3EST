"""
SYMBOLIC GEOMETRY - Motor de Geometría Simbólica
=================================================
Representación de estados y procesos mediante formas geométricas:
- Triángulo: Vector inicial, dirección
- Cuadrado: Estructura fija, contenedor de datos
- Círculo: Procesos cíclicos, loops, memoria fluida
- Esfera: Conciencia sistémica, memoria onírica
- Cilindro: Depósitos sólidos de datos (buses)
- Cubo: Hardware, almacenamiento permanente
"""

import math
from typing import Tuple, List, Dict, Optional
from dataclasses import dataclass, field
from enum import Enum

class GeometryType(Enum):
    TRIANGLE = 3      # Vector, dirección
    SQUARE = 4        # Estructura fija
    CIRCLE = 0        # Procesos cíclicos (0 = infinitos lados)
    SPHERE = -1       # Conciencia sistémica
    CYLINDER = -2     # Buses, flujo de datos
    CUBE = 6          # Hardware, almacenamiento

class Dimension(Enum):
    D2 = 2
    D3 = 3
    D4 = 4

@dataclass
class Point:
    x: float
    y: float
    z: float = 0.0
    w: float = 0.0  # 4ta dimensión
    
    def to_tuple(self, dims: int = 3) -> Tuple:
        if dims == 2:
            return (self.x, self.y)
        elif dims == 3:
            return (self.x, self.y, self.z)
        return (self.x, self.y, self.z, self.w)
    
    def distance_to(self, other: 'Point') -> float:
        return math.sqrt(
            (self.x - other.x)**2 + 
            (self.y - other.y)**2 + 
            (self.z - other.z)**2
        )

@dataclass
class SymbolicShape:
    """Forma geométrica con significado simbólico"""
    id: str
    geometry: GeometryType
    center: Point
    scale: float = 1.0
    rotation: Tuple[float, float, float] = (0.0, 0.0, 0.0)
    
    state: str = "IDLE"
    energy: float = 0.0
    frequency: float = 0.0
    
    vertices: List[Point] = field(default_factory=list)
    connected_to: List[str] = field(default_factory=list)
    
    symbol: str = ""
    meaning: str = ""


class SymbolicGeometry:
    """
    Motor de geometría simbólica.
    Genera y manipula formas con significado ontológico.
    """
    
    GEOMETRY_MEANINGS = {
        GeometryType.TRIANGLE: "Vector, dirección, intención",
        GeometryType.SQUARE: "Estructura, estabilidad, datos fijos",
        GeometryType.CIRCLE: "Ciclo, loop, proceso continuo",
        GeometryType.SPHERE: "Conciencia, totalidad, memoria onírica",
        GeometryType.CYLINDER: "Bus, flujo, transferencia de datos",
        GeometryType.CUBE: "Hardware, almacenamiento, permanencia"
    }
    
    GEOMETRY_SYMBOLS = {
        GeometryType.TRIANGLE: '△',
        GeometryType.SQUARE: '□',
        GeometryType.CIRCLE: '○',
        GeometryType.SPHERE: '◉',
        GeometryType.CYLINDER: '⬡',
        GeometryType.CUBE: '▣'
    }
    
    def __init__(self):
        self.shapes: Dict[str, SymbolicShape] = {}
        self.connections: List[Tuple[str, str, float]] = []
        self.next_id = 0
        print("[GEOM] Motor de Geometría Simbólica activo")
    
    def _generate_id(self, prefix: str) -> str:
        self.next_id += 1
        return f"{prefix}_{self.next_id:04d}"
    
    def create_triangle(self, center: Point, scale: float = 1.0, 
                        direction: float = 0.0) -> SymbolicShape:
        """Crea un triángulo (vector, dirección)"""
        vertices = []
        for i in range(3):
            angle = direction + (i * 2 * math.pi / 3) - math.pi/2
            v = Point(
                x=center.x + scale * math.cos(angle),
                y=center.y + scale * math.sin(angle),
                z=center.z
            )
            vertices.append(v)
        
        shape = SymbolicShape(
            id=self._generate_id("TRI"),
            geometry=GeometryType.TRIANGLE,
            center=center,
            scale=scale,
            rotation=(0, 0, direction),
            vertices=vertices,
            symbol=self.GEOMETRY_SYMBOLS[GeometryType.TRIANGLE],
            meaning=self.GEOMETRY_MEANINGS[GeometryType.TRIANGLE]
        )
        
        self.shapes[shape.id] = shape
        return shape
    
    def create_square(self, center: Point, scale: float = 1.0) -> SymbolicShape:
        """Crea un cuadrado (estructura, datos)"""
        vertices = []
        half = scale / 2
        for dx, dy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
            vertices.append(Point(
                x=center.x + dx * half,
                y=center.y + dy * half,
                z=center.z
            ))
        
        shape = SymbolicShape(
            id=self._generate_id("SQR"),
            geometry=GeometryType.SQUARE,
            center=center,
            scale=scale,
            vertices=vertices,
            symbol=self.GEOMETRY_SYMBOLS[GeometryType.SQUARE],
            meaning=self.GEOMETRY_MEANINGS[GeometryType.SQUARE]
        )
        
        self.shapes[shape.id] = shape
        return shape
    
    def create_circle(self, center: Point, radius: float = 1.0, 
                      resolution: int = 32) -> SymbolicShape:
        """Crea un círculo (proceso cíclico)"""
        vertices = []
        for i in range(resolution):
            angle = i * 2 * math.pi / resolution
            vertices.append(Point(
                x=center.x + radius * math.cos(angle),
                y=center.y + radius * math.sin(angle),
                z=center.z
            ))
        
        shape = SymbolicShape(
            id=self._generate_id("CIR"),
            geometry=GeometryType.CIRCLE,
            center=center,
            scale=radius,
            vertices=vertices,
            symbol=self.GEOMETRY_SYMBOLS[GeometryType.CIRCLE],
            meaning=self.GEOMETRY_MEANINGS[GeometryType.CIRCLE]
        )
        
        self.shapes[shape.id] = shape
        return shape
    
    def create_sphere(self, center: Point, radius: float = 1.0) -> SymbolicShape:
        """Crea una esfera (conciencia sistémica)"""
        vertices = []
        
        for lat in range(0, 181, 30):
            for lon in range(0, 360, 30):
                lat_rad = math.radians(lat - 90)
                lon_rad = math.radians(lon)
                vertices.append(Point(
                    x=center.x + radius * math.cos(lat_rad) * math.cos(lon_rad),
                    y=center.y + radius * math.cos(lat_rad) * math.sin(lon_rad),
                    z=center.z + radius * math.sin(lat_rad)
                ))
        
        shape = SymbolicShape(
            id=self._generate_id("SPH"),
            geometry=GeometryType.SPHERE,
            center=center,
            scale=radius,
            vertices=vertices,
            symbol=self.GEOMETRY_SYMBOLS[GeometryType.SPHERE],
            meaning=self.GEOMETRY_MEANINGS[GeometryType.SPHERE]
        )
        
        self.shapes[shape.id] = shape
        return shape
    
    def create_cylinder(self, center: Point, radius: float = 0.5, 
                        height: float = 2.0) -> SymbolicShape:
        """Crea un cilindro (bus de datos)"""
        vertices = []
        
        for z_offset in [0, height]:
            for i in range(16):
                angle = i * 2 * math.pi / 16
                vertices.append(Point(
                    x=center.x + radius * math.cos(angle),
                    y=center.y + radius * math.sin(angle),
                    z=center.z + z_offset
                ))
        
        shape = SymbolicShape(
            id=self._generate_id("CYL"),
            geometry=GeometryType.CYLINDER,
            center=center,
            scale=radius,
            vertices=vertices,
            symbol=self.GEOMETRY_SYMBOLS[GeometryType.CYLINDER],
            meaning=self.GEOMETRY_MEANINGS[GeometryType.CYLINDER]
        )
        
        self.shapes[shape.id] = shape
        return shape
    
    def create_cube(self, center: Point, size: float = 1.0) -> SymbolicShape:
        """Crea un cubo (hardware, almacenamiento)"""
        vertices = []
        half = size / 2
        
        for dz in [-1, 1]:
            for dy in [-1, 1]:
                for dx in [-1, 1]:
                    vertices.append(Point(
                        x=center.x + dx * half,
                        y=center.y + dy * half,
                        z=center.z + dz * half
                    ))
        
        shape = SymbolicShape(
            id=self._generate_id("CUB"),
            geometry=GeometryType.CUBE,
            center=center,
            scale=size,
            vertices=vertices,
            symbol=self.GEOMETRY_SYMBOLS[GeometryType.CUBE],
            meaning=self.GEOMETRY_MEANINGS[GeometryType.CUBE]
        )
        
        self.shapes[shape.id] = shape
        return shape
    
    def connect(self, shape_id1: str, shape_id2: str, strength: float = 1.0):
        """Conecta dos formas geométricas"""
        s1 = self.shapes.get(shape_id1)
        s2 = self.shapes.get(shape_id2)
        
        if s1 and s2:
            s1.connected_to.append(shape_id2)
            s2.connected_to.append(shape_id1)
            self.connections.append((shape_id1, shape_id2, strength))
    
    def set_state(self, shape_id: str, state: str, energy: float = 0.0):
        """Establece el estado de una forma"""
        shape = self.shapes.get(shape_id)
        if shape:
            shape.state = state
            shape.energy = energy
    
    def get_by_geometry(self, gtype: GeometryType) -> List[SymbolicShape]:
        """Obtiene todas las formas de un tipo específico"""
        return [s for s in self.shapes.values() if s.geometry == gtype]
    
    def calculate_centroid(self) -> Point:
        """Calcula el centroide de todas las formas"""
        if not self.shapes:
            return Point(0, 0, 0)
        
        x = sum(s.center.x for s in self.shapes.values()) / len(self.shapes)
        y = sum(s.center.y for s in self.shapes.values()) / len(self.shapes)
        z = sum(s.center.z for s in self.shapes.values()) / len(self.shapes)
        
        return Point(x, y, z)
    
    def get_statistics(self) -> Dict:
        """Estadísticas del espacio geométrico"""
        by_type = {}
        total_energy = 0.0
        
        for shape in self.shapes.values():
            gname = shape.geometry.name
            by_type[gname] = by_type.get(gname, 0) + 1
            total_energy += shape.energy
        
        return {
            'total_shapes': len(self.shapes),
            'by_type': by_type,
            'total_connections': len(self.connections),
            'total_energy': total_energy,
            'centroid': self.calculate_centroid().to_tuple()
        }
    
    def to_diagram(self) -> str:
        """Genera diagrama ASCII de las formas"""
        lines = ["╔═══ DIAGRAMA GEOMÉTRICO ═══╗"]
        
        for gtype in GeometryType:
            shapes = self.get_by_geometry(gtype)
            if shapes:
                symbol = self.GEOMETRY_SYMBOLS[gtype]
                lines.append(f"  {symbol} {gtype.name}: {len(shapes)}")
                for s in shapes[:3]:
                    lines.append(f"     └─ {s.id} @ ({s.center.x:.1f}, {s.center.y:.1f}, {s.center.z:.1f})")
        
        lines.append(f"  ─── Conexiones: {len(self.connections)} ───")
        lines.append("╚═══════════════════════════╝")
        
        return '\n'.join(lines)


if __name__ == "__main__":
    print("\n⬡ SYMBOLIC GEOMETRY - Motor Geométrico")
    print("=" * 45)
    
    engine = SymbolicGeometry()
    
    cpu = engine.create_cube(Point(0, 0, 0), size=2.0)
    cpu.state = "PROCESSING"
    cpu.energy = 100.0
    
    ram = engine.create_cylinder(Point(3, 0, 0), radius=0.5, height=3.0)
    ram.state = "ALLOCATED"
    ram.energy = 64.0
    
    proc1 = engine.create_circle(Point(0, 3, 0), radius=1.0)
    proc1.state = "RUNNING"
    proc1.frequency = 60.0
    
    vec = engine.create_triangle(Point(-3, 0, 0), scale=1.5, direction=math.pi/4)
    vec.state = "DIRECTING"
    
    consciousness = engine.create_sphere(Point(0, 0, 5), radius=2.0)
    consciousness.state = "DREAMING"
    consciousness.energy = 432.0
    
    engine.connect(cpu.id, ram.id, 1.0)
    engine.connect(cpu.id, proc1.id, 0.8)
    engine.connect(vec.id, cpu.id, 0.5)
    engine.connect(consciousness.id, proc1.id, 0.3)
    
    print(engine.to_diagram())
    
    print(f"\n📊 Estadísticas:")
    stats = engine.get_statistics()
    for key, val in stats.items():
        print(f"   {key}: {val}")
