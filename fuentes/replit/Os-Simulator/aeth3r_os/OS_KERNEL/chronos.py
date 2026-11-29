import math
import time
from dataclasses import dataclass

@dataclass
class Gear:
    base: int
    name: str
    angle: float = 0.0
    spin: int = 1  # 1 (Horario/+), -1 (Anti/-), 0 (Neutro)

class ChronosEngine:
    """
    Motor de Relojería Dimensional.
    Base 2 (Binaria) es el eje maestro. Las demás bases son engranajes satélite.
    """
    
    BASES = {
        2:  {'name': 'RELOJ',   'shape': 'Lineal/Radial', 'spin': 1},
        3:  {'name': 'TRÍA',    'shape': 'Triángulo',     'spin': -1},
        5:  {'name': 'KÍNTIKA', 'shape': 'Pentágono',     'spin': 1},
        7:  {'name': 'SEPTIMA', 'shape': 'Heptágono',     'spin': -1},
        12: {'name': 'DODEKA',  'shape': 'Dodecágono',    'spin': 0}, # Neutro/Ciclos
        13: {'name': 'ESt3T',   'shape': 'Tridecágono',   'spin': 1}, # Místico
        17: {'name': ';.D',     'shape': 'Heptadecágono', 'spin': 1}  # Identidad
    }

    def __init__(self):
        self.start_time = time.time()
        self.tick_count = 0
        self.gears = {b: Gear(b, d['name'], 0.0, d['spin']) for b, d in self.BASES.items()}

    def tick(self, entropy_flux=0.0):
        """
        Avanza el tiempo. La entropía dilata o contrae el tiempo (Relatividad).
        """
        self.tick_count += 1
        
        # Dilatación temporal basada en entropía (Más caos = tiempo más lento/pesado)
        delta_t = 1.0 / (1.0 + abs(entropy_flux))
        
        # El Eje Maestro (Base 2) dicta el ritmo
        # Ciclo binario: 0 -> 1 -> 0 (Sístole/Diástole)
        pulse = self.tick_count % 2 
        
        # Rotar engranajes
        status = {}
        for base, gear in self.gears.items():
            # Velocidad angular = 360 / Base * Spin * Delta_T
            step = (360.0 / base) * gear.spin * delta_t
            gear.angle = (gear.angle + step) % 360
            
            # Calcular "Hora" en esta base (vértice actual)
            vertex_index = int((gear.angle / 360.0) * base)
            status[gear.name] = vertex_index
            
        return {
            'tick': self.tick_count,
            'pulse': pulse, # 0 o 1
            'gears': status,
            'dilation': delta_t
        }

    def get_geometry(self, base):
        """Devuelve los vértices del polígono actual rotado"""
        if base not in self.BASES: return []
        gear = self.gears[base]
        points = []
        for i in range(base):
            theta = math.radians(gear.angle + (i * 360 / base))
            points.append((math.cos(theta), math.sin(theta)))
        return points
    
    def get_status(self):
        """Obtener estado actual del sistema de relojería"""
        status = {}
        max_angle_base = 17
        max_angle = 0
        
        for base, gear in self.gears.items():
            vertex_index = int((gear.angle / 360.0) * base)
            status[gear.name] = vertex_index
            if gear.angle > max_angle:
                max_angle = gear.angle
                max_angle_base = base
        
        return {
            'tick': self.tick_count,
            'pulse': self.tick_count % 2,
            'current_base': max_angle_base,
            'gears': status,
            'uptime': time.time() - self.start_time
        }
