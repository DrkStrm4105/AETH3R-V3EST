"""
GRID VISUALIZER
===============
Interfaz visual de rejilla resonante para terminal.
Animación de pulsos y visualización de estado.
"""

import time
import random
import math
import os
from typing import List, Tuple, Dict
import sys
sys.path.insert(0, '.')

try:
    from aeth3r_core.constants import PHI, SACRED_GLYPHS
except ImportError:
    PHI = 1.618033988749895
    SACRED_GLYPHS = {}


class GridVisualizer:
    SYMBOLS = {
        'empty': '·',
        'pulse': '○',
        'active': '◉',
        'chaos': '✧',
        'order': '◈',
        'vector': '→',
        'resonance': '∴',
        'high_energy': '★'
    }
    
    def __init__(self, width: int = 20, height: int = 10):
        self.width = width
        self.height = height
        self.grid = [[self.SYMBOLS['empty'] for _ in range(width)] for _ in range(height)]
        self.energy_map = [[0.0 for _ in range(width)] for _ in range(height)]
        self.time = 0.0
    
    def clear(self):
        self.grid = [[self.SYMBOLS['empty'] for _ in range(self.width)] for _ in range(self.height)]
    
    def update_node(self, x: int, y: int, symbol: str, energy: float = 0.5):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.grid[y][x] = symbol
            self.energy_map[y][x] = energy
    
    def get_node(self, x: int, y: int) -> Tuple[str, float]:
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[y][x], self.energy_map[y][x]
        return self.SYMBOLS['empty'], 0.0
    
    def apply_sacred_pattern(self, pattern: str = 'flower'):
        cx, cy = self.width // 2, self.height // 2
        
        if pattern == 'flower':
            for angle in range(0, 360, 60):
                rad = math.radians(angle)
                for r in range(1, min(cx, cy)):
                    x = int(cx + r * math.cos(rad))
                    y = int(cy + r * math.sin(rad))
                    if 0 <= x < self.width and 0 <= y < self.height:
                        energy = (r / min(cx, cy)) * PHI % 1.0
                        self.update_node(x, y, self.SYMBOLS['resonance'], energy)
        
        elif pattern == 'metatron':
            for i in range(6):
                angle = math.radians(i * 60)
                r = min(cx, cy) - 1
                x = int(cx + r * math.cos(angle))
                y = int(cy + r * math.sin(angle))
                if 0 <= x < self.width and 0 <= y < self.height:
                    self.update_node(x, y, self.SYMBOLS['order'], 0.9)
            self.update_node(cx, cy, self.SYMBOLS['high_energy'], 1.0)
    
    def evolve(self, dt: float = 0.1):
        self.time += dt
        
        for y in range(self.height):
            for x in range(self.width):
                current_energy = self.energy_map[y][x]
                
                wave = math.sin(self.time * PHI + x * 0.3 + y * 0.2) * 0.2
                new_energy = current_energy + wave
                new_energy = max(0, min(1, new_energy * 0.95 + random.gauss(0, 0.02)))
                
                self.energy_map[y][x] = new_energy
                
                if new_energy > 0.8:
                    self.grid[y][x] = self.SYMBOLS['high_energy']
                elif new_energy > 0.5:
                    self.grid[y][x] = self.SYMBOLS['active']
                elif new_energy > 0.2:
                    self.grid[y][x] = self.SYMBOLS['pulse']
                else:
                    self.grid[y][x] = self.SYMBOLS['empty']
    
    def inject_pulse(self, x: int, y: int, radius: int = 3, energy: float = 1.0):
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                dist = math.sqrt(dx*dx + dy*dy)
                if dist <= radius:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < self.width and 0 <= ny < self.height:
                        falloff = (1 - dist / radius) * energy
                        self.energy_map[ny][nx] = min(1.0, self.energy_map[ny][nx] + falloff)
    
    def calculate_resonance(self) -> float:
        total = sum(sum(row) for row in self.energy_map)
        return total / (self.width * self.height)
    
    def render_string(self) -> str:
        header = f"╔{'═' * (self.width * 2 + 1)}╗\n"
        header += f"║ REJILLA RESONANTE v6.0  R={self.calculate_resonance():.3f} ║\n"
        header += f"╠{'═' * (self.width * 2 + 1)}╣\n"
        
        body = ""
        for row in self.grid:
            body += "║ " + " ".join(row) + " ║\n"
        
        footer = f"╚{'═' * (self.width * 2 + 1)}╝\n"
        footer += f"  T={self.time:.2f}s | φ={PHI:.3f}"
        
        return header + body + footer
    
    def render(self, clear_screen: bool = True):
        if clear_screen:
            os.system('cls' if os.name == 'nt' else 'clear')
        print(self.render_string())
    
    def animate(self, duration: float = 5.0, fps: float = 10):
        start = time.time()
        frame_time = 1.0 / fps
        
        while time.time() - start < duration:
            self.evolve(frame_time)
            
            if random.random() < 0.1:
                rx = random.randint(0, self.width - 1)
                ry = random.randint(0, self.height - 1)
                self.inject_pulse(rx, ry, 2, 0.5)
            
            self.render()
            time.sleep(frame_time)


def demo():
    print("Iniciando Demo de Rejilla Resonante...")
    time.sleep(1)
    
    grid = GridVisualizer(30, 15)
    
    grid.apply_sacred_pattern('metatron')
    grid.render()
    time.sleep(2)
    
    print("\nAnimando por 5 segundos...")
    grid.animate(duration=5, fps=5)
    
    print("\nDemo completada.")


if __name__ == "__main__":
    demo()
