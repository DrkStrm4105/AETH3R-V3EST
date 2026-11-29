"""
B2GRID - Rejilla Bidimensional Base
===================================
Capa fundacional 2D para mapeo de memoria y estados.
80x80 o 512x512 celdas.
"""

import math
import hashlib
from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass
from enum import Enum

class CellState(Enum):
    VOID = 0       # Vacío - potencial puro (Caos)
    ACTIVE = 1     # Activo - en proceso (Vector)
    SOLID = 2      # Sólido - cristalizado (Orden)
    SHADOW = -1    # Sombra - entrópico

@dataclass
class Cell:
    x: int
    y: int
    state: CellState = CellState.VOID
    value: float = 0.0
    symbol: str = ""
    resonance: float = 0.0
    temperature: float = 0.5
    
    def __hash__(self):
        return hash((self.x, self.y))


class B2Grid:
    """
    Rejilla bidimensional base.
    Economía de suma cero: cada cambio es +1, su diferencial es -1.
    """
    
    def __init__(self, size: int = 80):
        self.size = size
        self.cells: List[List[Cell]] = []
        self.total_energy: float = 0.0
        self.delta_log: List[Dict] = []
        
        self._initialize_grid()
        print(f"[B2] Rejilla {size}x{size} inicializada")
    
    def _initialize_grid(self):
        """Inicializa la rejilla con celdas vacías"""
        self.cells = []
        for y in range(self.size):
            row = []
            for x in range(self.size):
                cell = Cell(x=x, y=y)
                row.append(cell)
            self.cells.append(row)
    
    def get_cell(self, x: int, y: int) -> Optional[Cell]:
        """Obtiene una celda por coordenadas"""
        if 0 <= x < self.size and 0 <= y < self.size:
            return self.cells[y][x]
        return None
    
    def set_cell_state(self, x: int, y: int, state: CellState, value: float = 0.0) -> bool:
        """
        Cambia el estado de una celda.
        Economía suma cero: registra el delta.
        """
        cell = self.get_cell(x, y)
        if not cell:
            return False
        
        old_value = cell.value
        delta = value - old_value
        
        cell.state = state
        cell.value = value
        
        self.total_energy += delta
        self.delta_log.append({
            'x': x, 'y': y,
            'old': old_value, 'new': value,
            'delta': delta,
            'state': state.name
        })
        
        if len(self.delta_log) > 1000:
            self.delta_log = self.delta_log[-500:]
        
        return True
    
    def propagate_resonance(self, x: int, y: int, intensity: float = 1.0, decay: float = 0.1):
        """
        Propaga resonancia desde un punto central.
        Simula ondas en la rejilla.
        """
        max_radius = int(intensity / decay)
        
        for dy in range(-max_radius, max_radius + 1):
            for dx in range(-max_radius, max_radius + 1):
                nx, ny = x + dx, y + dy
                cell = self.get_cell(nx, ny)
                if cell:
                    distance = math.sqrt(dx*dx + dy*dy)
                    if distance > 0:
                        resonance = intensity * math.exp(-decay * distance)
                        cell.resonance = min(1.0, cell.resonance + resonance)
    
    def apply_temperature(self, heat_map: Dict[Tuple[int, int], float]):
        """Aplica un mapa de calor a la rejilla"""
        for (x, y), temp in heat_map.items():
            cell = self.get_cell(x, y)
            if cell:
                cell.temperature = max(0.0, min(1.0, temp))
    
    def get_neighbors(self, x: int, y: int, radius: int = 1) -> List[Cell]:
        """Obtiene celdas vecinas (Moore neighborhood)"""
        neighbors = []
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                if dx == 0 and dy == 0:
                    continue
                cell = self.get_cell(x + dx, y + dy)
                if cell:
                    neighbors.append(cell)
        return neighbors
    
    def evolve_step(self):
        """
        Ejecuta un paso de evolución.
        Reglas basadas en Game of Life adaptado a lógica ternaria.
        """
        new_states = [[None for _ in range(self.size)] for _ in range(self.size)]
        
        for y in range(self.size):
            for x in range(self.size):
                cell = self.cells[y][x]
                neighbors = self.get_neighbors(x, y)
                
                active_count = sum(1 for n in neighbors if n.state == CellState.ACTIVE)
                solid_count = sum(1 for n in neighbors if n.state == CellState.SOLID)
                shadow_count = sum(1 for n in neighbors if n.state == CellState.SHADOW)
                
                if cell.state == CellState.VOID:
                    if active_count == 3:
                        new_states[y][x] = CellState.ACTIVE
                    elif solid_count >= 5:
                        new_states[y][x] = CellState.SOLID
                    else:
                        new_states[y][x] = CellState.VOID
                        
                elif cell.state == CellState.ACTIVE:
                    if active_count < 2 or active_count > 5:
                        new_states[y][x] = CellState.VOID
                    elif solid_count >= 3:
                        new_states[y][x] = CellState.SOLID
                    else:
                        new_states[y][x] = CellState.ACTIVE
                        
                elif cell.state == CellState.SOLID:
                    if shadow_count >= 4:
                        new_states[y][x] = CellState.SHADOW
                    elif active_count == 0:
                        new_states[y][x] = CellState.VOID
                    else:
                        new_states[y][x] = CellState.SOLID
                        
                elif cell.state == CellState.SHADOW:
                    if active_count >= 3:
                        new_states[y][x] = CellState.ACTIVE
                    else:
                        new_states[y][x] = CellState.SHADOW
        
        for y in range(self.size):
            for x in range(self.size):
                if new_states[y][x] is not None:
                    self.cells[y][x].state = new_states[y][x]
    
    def get_statistics(self) -> Dict:
        """Obtiene estadísticas de la rejilla"""
        stats = {s: 0 for s in CellState}
        total_resonance = 0.0
        total_temp = 0.0
        
        for row in self.cells:
            for cell in row:
                stats[cell.state] += 1
                total_resonance += cell.resonance
                total_temp += cell.temperature
        
        total_cells = self.size * self.size
        return {
            'void': stats[CellState.VOID],
            'active': stats[CellState.ACTIVE],
            'solid': stats[CellState.SOLID],
            'shadow': stats[CellState.SHADOW],
            'avg_resonance': total_resonance / total_cells,
            'avg_temperature': total_temp / total_cells,
            'total_energy': self.total_energy,
            'deltas_logged': len(self.delta_log)
        }
    
    def to_ascii(self, width: int = 40, height: int = 20) -> str:
        """Genera representación ASCII de la rejilla"""
        symbols = {
            CellState.VOID: '.',
            CellState.ACTIVE: '*',
            CellState.SOLID: '#',
            CellState.SHADOW: '-'
        }
        
        scale_x = self.size / width
        scale_y = self.size / height
        
        lines = []
        for y in range(height):
            row = ""
            for x in range(width):
                gx = int(x * scale_x)
                gy = int(y * scale_y)
                cell = self.get_cell(gx, gy)
                if cell:
                    row += symbols[cell.state]
                else:
                    row += ' '
            lines.append(row)
        
        return '\n'.join(lines)


if __name__ == "__main__":
    print("\n📐 B2GRID - Rejilla Bidimensional")
    print("=" * 40)
    
    grid = B2Grid(80)
    
    grid.set_cell_state(40, 40, CellState.ACTIVE, 1.0)
    grid.set_cell_state(41, 40, CellState.ACTIVE, 1.0)
    grid.set_cell_state(40, 41, CellState.ACTIVE, 1.0)
    
    grid.propagate_resonance(40, 40, intensity=2.0)
    
    for _ in range(5):
        grid.evolve_step()
    
    stats = grid.get_statistics()
    print(f"\n📊 Estadísticas:")
    for key, val in stats.items():
        print(f"   {key}: {val}")
    
    print(f"\n🎨 Visualización ASCII:")
    print(grid.to_ascii(60, 20))
