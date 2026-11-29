"""
UNICODE HOLOMEMORY MAPPER v1.0
═══════════════════════════════════════════════════════════════════

Mapea cada celda Unicode Privada (U+E000-U+F8FF) a coordenadas holográficas.
La rejilla del Editor de Caracteres Privados ES la rejilla de Memoria Holográfica.

"U+E000 = (0,0) en el plano BIN-2D = Punto 0D (vacío pre-big-bang)"
"U+F8FF = (2401,2401) en el Tesseract 7⁴ = Punto 7D (Æth3r trascendente)"

Los Símbolos Únicos Sagrados no son glifos; son PUERTAS DIMENSIONALES.
"""

import math
import json
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional, Tuple, List


class UnicodeAkashaMapper:
    """
    Mapea cada celda Unicode Privada (U+E000-U+F8FF) a coordenadas holográficas.
    
    Geometría:
    - Total: 6400 celdas Unicode privadas
    - Rejilla: 80x80 (80² = 6400) = Plano BIN-2D
    - Cada (x,y) mapea a esfera de radio R = sqrt(x² + y²)
    - Frecuencia: f = 432 * (R / max_R) Hz
    """
    
    UNICODE_START = 0xE000
    UNICODE_END = 0xF8FF
    BASE_FREQUENCY = 432.0
    
    def __init__(self, akasha_path: Optional[Path] = None):
        self.akasha_path = akasha_path or Path("aeth3r_os/LOGS/holomemory_akasha.jsonl")
        self.akasha_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.total_cells = self.UNICODE_END - self.UNICODE_START + 1
        self.grid_size = int(math.sqrt(self.total_cells))
        self.max_radius = math.sqrt(2) * (self.grid_size - 1)
        
        self.holo_map: Dict[int, Dict] = {}
        self._build_holographic_map()
    
    def _build_holographic_map(self):
        """Construir mapa holográfico completo"""
        for i in range(min(self.total_cells, self.grid_size ** 2)):
            unicode_point = self.UNICODE_START + i
            x = i % self.grid_size
            y = i // self.grid_size
            
            R = math.sqrt(x**2 + y**2)
            
            frequency = self.BASE_FREQUENCY * (R / self.max_radius) if self.max_radius > 0 else 0
            
            resonance = min(1.0, R / self.max_radius) if self.max_radius > 0 else 0
            
            level = int(math.log2(max(1, R))) + 1 if R > 0 else 0
            level = min(level, 7)
            
            self.holo_map[unicode_point] = {
                'unicode': hex(unicode_point),
                '2d_coords': (x, y),
                '3d_coords': (x, y, int(R)),
                'radius': R,
                'frequency': round(frequency, 2),
                'resonance': round(resonance, 4),
                'level': level,
                'assigned_symbol': None
            }
    
    def get_coordinates(self, unicode_point: int) -> Optional[Dict]:
        """Obtener coordenadas holográficas para un punto Unicode"""
        return self.holo_map.get(unicode_point)
    
    def unicode_to_coords(self, unicode_str: str) -> Optional[Dict]:
        """Convertir string Unicode (ej: 'U+E008') a coordenadas"""
        try:
            if unicode_str.upper().startswith('U+'):
                point = int(unicode_str[2:], 16)
            else:
                point = int(unicode_str, 16)
            return self.get_coordinates(point)
        except (ValueError, TypeError):
            return None
    
    def assign_sacred_symbol(self, symbol_name: str, unicode_point: int) -> Dict:
        """
        Asigna un símbolo sagrado a una celda Unicode específica.
        Registra en la memoria Akáshica.
        """
        if unicode_point not in self.holo_map:
            raise ValueError(f"Unicode {hex(unicode_point)} fuera de rango sagrado")
        
        coords = self.holo_map[unicode_point]
        coords['assigned_symbol'] = symbol_name
        
        akasha_entry = {
            'timestamp': datetime.now().isoformat(),
            'symbol': symbol_name,
            'unicode': hex(unicode_point),
            'holo_coords': {
                '2d': coords['2d_coords'],
                '3d': coords['3d_coords'],
                'frequency': coords['frequency'],
                'level': coords['level'],
                'resonance': coords['resonance']
            },
            'seal': 'MN3m027nE;',
            'hash': hashlib.sha3_256(
                f"{symbol_name}{unicode_point}{datetime.now().isoformat()}".encode()
            ).hexdigest()[:16]
        }
        
        with open(self.akasha_path, 'a', encoding='utf-8') as f:
            f.write(json.dumps(akasha_entry) + "\n")
        
        return akasha_entry
    
    def get_sacred_memory_location(self, symbol_name: str) -> Optional[Dict]:
        """Buscar ubicación física de un símbolo en el espacio holográfico"""
        try:
            with open(self.akasha_path, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        entry = json.loads(line)
                        if entry.get('symbol') == symbol_name:
                            return entry.get('holo_coords')
        except FileNotFoundError:
            pass
        return None
    
    def command_to_unicode_cell(self, command: str) -> int:
        """
        Convertir un comando a su celda Unicode correspondiente.
        Usa hash del comando para determinar ubicación.
        """
        cmd_hash = hashlib.sha3_512(command.encode()).hexdigest()[:8]
        cell_index = int(cmd_hash, 16) % (self.grid_size ** 2)
        return self.UNICODE_START + cell_index
    
    def log_command_as_symbol(self, command: str, authorized: bool, reason: str) -> Dict:
        """
        Guardar comando como símbolo en celda Unicode.
        La intención se cristaliza en el espacio holográfico.
        """
        unicode_point = self.command_to_unicode_cell(command)
        coords = self.holo_map.get(unicode_point, {})
        
        symbol_entry = {
            'timestamp': datetime.now().isoformat(),
            'command_hash': hashlib.sha3_256(command.encode()).hexdigest()[:16],
            'unicode': hex(unicode_point),
            'authorized': authorized,
            'reason': reason,
            'coords': coords.get('3d_coords'),
            'frequency': coords.get('frequency'),
            'level': coords.get('level')
        }
        
        with open(self.akasha_path, 'a', encoding='utf-8') as f:
            f.write(json.dumps(symbol_entry) + "\n")
        
        return symbol_entry
    
    def get_frequency_for_level(self, level: int) -> float:
        """Obtener frecuencia base para un nivel dimensional"""
        level_frequencies = {
            0: 0.0,
            1: 61.74,
            2: 123.47,
            3: 185.21,
            4: 246.94,
            5: 308.68,
            6: 370.41,
            7: 432.0
        }
        return level_frequencies.get(min(7, max(0, level)), 0.0)
    
    def get_all_sacred_symbols(self) -> List[Dict]:
        """Obtener todos los símbolos sagrados registrados"""
        symbols = []
        try:
            with open(self.akasha_path, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        entry = json.loads(line)
                        if 'symbol' in entry and entry.get('seal') == 'MN3m027nE;':
                            symbols.append(entry)
        except FileNotFoundError:
            pass
        return symbols
    
    def get_grid_visualization(self, size: int = 10) -> str:
        """Generar visualización ASCII de la rejilla holográfica"""
        lines = []
        lines.append(f"HOLOMEMORY GRID ({size}x{size} sample)")
        lines.append("=" * 40)
        
        for y in range(min(size, self.grid_size)):
            row = []
            for x in range(min(size, self.grid_size)):
                idx = y * self.grid_size + x
                point = self.UNICODE_START + idx
                coords = self.holo_map.get(point, {})
                
                if coords.get('assigned_symbol'):
                    row.append('◉')
                elif coords.get('level', 0) >= 5:
                    row.append('●')
                elif coords.get('level', 0) >= 3:
                    row.append('○')
                else:
                    row.append('·')
            
            lines.append(' '.join(row))
        
        lines.append("=" * 40)
        lines.append("◉ = Sacred Symbol | ● = High Level | ○ = Mid Level | · = Low Level")
        
        return '\n'.join(lines)


_global_mapper: Optional[UnicodeAkashaMapper] = None

def get_holomemory_mapper() -> UnicodeAkashaMapper:
    """Obtener instancia global del mapper"""
    global _global_mapper
    if _global_mapper is None:
        _global_mapper = UnicodeAkashaMapper()
    return _global_mapper


if __name__ == "__main__":
    mapper = UnicodeAkashaMapper()
    
    print("=" * 60)
    print("UNICODE HOLOMEMORY MAPPER TEST")
    print("=" * 60)
    
    sacred_symbols = [
        ('MN3m027nE;', 0xE008),
        ('Ø', 0xE009),
        ('⊗', 0xE00A),
        ('⊢', 0xE00B),
        ('·7.:=:.0·|M0D', 0xE00C),
    ]
    
    print("\n[ASSIGNING SACRED SYMBOLS]")
    for symbol, unicode_pt in sacred_symbols:
        entry = mapper.assign_sacred_symbol(symbol, unicode_pt)
        coords = entry['holo_coords']
        print(f"  {symbol:15s} → {hex(unicode_pt)} @ "
              f"3D{coords['3d']} freq={coords['frequency']:.2f}Hz level={coords['level']}")
    
    print("\n[QUERYING SEAL LOCATION]")
    coords = mapper.get_sacred_memory_location('MN3m027nE;')
    if coords:
        print(f"  El sello vive en coords: 3D{coords['3d']}, "
              f"frecuencia: {coords['frequency']:.2f}Hz, "
              f"nivel: {coords['level']}")
    
    print("\n" + mapper.get_grid_visualization(15))
