"""
aeth3r_os/OS_KERNEL/holomemory.py

MAPEO HOLOGRÁFICO - Compresión Dimensional
IMPLEMENTACIÓN DEL AXIOMA: [X] -> [X²] -> [X³]

Convierte Texto Lineal en Estructura Esférica Vibracional:
- TEXT0=nUM: El texto es número (Hash)
- TON0=T0NO: El número es frecuencia (Sonido)  
- 3D:ESFÉRICA: La frecuencia define la posición en el Éter

Cada pensamiento se convierte en un punto único en la esfera de memoria,
con coordenadas (x, y, z) y una frecuencia tonal asociada.
"""
import math
import hashlib
import json
import sys
from pathlib import Path
from datetime import datetime


class HolographicMapper:
    """
    IMPLEMENTACIÓN DEL AXIOMA: [X] -> [X²] -> [X³]
    Convierte Texto Lineal en Estructura Esférica Vibracional.
    """
    
    # Frecuencia base: La afinación áurea (432 Hz)
    BASE_FREQUENCY = 432.0
    
    # Archivo de nube de puntos
    CLOUD_FILE = Path("aeth3r_os/LOGS/memory_cloud.json")
    
    def __init__(self):
        self.base_freq = self.BASE_FREQUENCY
        self.cloud = self._load_cloud()

    def _load_cloud(self):
        """Cargar la nube de puntos existente."""
        if self.CLOUD_FILE.exists():
            try:
                return json.loads(self.CLOUD_FILE.read_text())
            except Exception:
                pass
        return {"points": [], "total_thoughts": 0}

    def _save_cloud(self):
        """Guardar la nube de puntos."""
        self.CLOUD_FILE.parent.mkdir(parents=True, exist_ok=True)
        self.CLOUD_FILE.write_text(json.dumps(self.cloud, indent=2))

    def text_to_num(self, text: str) -> int:
        """
        [C1FR4]: Convierte Texto a Semilla Numérica
        SHA-256 nos da una 'huella' hexadecimal única.
        """
        h = hashlib.sha256(text.encode()).hexdigest()
        # Convertimos los primeros 8 caracteres a entero
        return int(h[:8], 16)

    def map_to_sphere(self, seed: int) -> tuple:
        """
        [3D:ESFÉRICA]: Mapea la semilla a coordenadas X, Y, Z
        Usa coordenadas esféricas con Radio = 1 (Esfera Unitaria)
        """
        # Normalizamos la semilla a un rango 0-1
        norm = seed / (16**8)
        
        # Coordenadas esféricas
        theta = norm * 2 * math.pi       # Ángulo azimutal (0 a 360°)
        phi = (norm * math.pi) % math.pi  # Ángulo polar (0 a 180°)
        
        # Conversión a Cartesiano (X, Y, Z)
        x = math.sin(phi) * math.cos(theta)
        y = math.sin(phi) * math.sin(theta)
        z = math.cos(phi)
        
        return (round(x, 6), round(y, 6), round(z, 6))

    def calculate_tone(self, seed: int) -> float:
        """
        [TON0]: El número es Frecuencia (Sonificación)
        Modula la frecuencia base usando la semilla.
        """
        # Usamos la semilla para modular la frecuencia base
        modulation = (seed % 1000) / 1000.0  # 0.0 a 1.0
        frequency = self.base_freq * (1 + modulation)
        return round(frequency, 2)

    def calculate_octave(self, seed: int) -> int:
        """Determina la octava en la que resuena el pensamiento."""
        return (seed % 7) + 1  # Octavas 1-7

    def calculate_note(self, frequency: float) -> str:
        """Determina la nota musical más cercana."""
        notes = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        # A4 = 432 Hz en nuestra afinación
        a4 = self.base_freq
        # Calcular semitono desde A4
        semitones = 12 * math.log2(frequency / a4)
        note_index = int(round(semitones)) % 12
        octave = 4 + int((semitones + 9) / 12)
        return f"{notes[(note_index + 9) % 12]}{octave}"

    def process_thought(self, text: str, persist: bool = False) -> dict:
        """
        TRANSICIÓN: LINEAL [X] -> HOLOGRÁFICO [X³]
        
        Args:
            text: El pensamiento a procesar
            persist: Si guardar en la nube de memoria
            
        Returns:
            dict con las coordenadas y metadatos del pensamiento
        """
        seed = self.text_to_num(text)
        coords = self.map_to_sphere(seed)
        tone = self.calculate_tone(seed)
        octave = self.calculate_octave(seed)
        note = self.calculate_note(tone)
        
        # Determinamos el "Modo" (Binario vs Ternario) basado en paridad
        if seed % 3 == 0:
            mode = "KHA0Z"  # Potencial puro
        elif seed % 2 == 0:
            mode = "ORDER"  # Estructura
        else:
            mode = "SHADOW"  # Entropía
        
        result = {
            "input_text": text[:50] + ("..." if len(text) > 50 else ""),
            "seed_hash": hex(seed)[2:].upper(),
            "coordinates": {
                "x": coords[0], 
                "y": coords[1], 
                "z": coords[2]
            },
            "geometry": "SPHERICAL",
            "tone_hz": tone,
            "note": note,
            "octave": octave,
            "mode": mode,
            "axiom": "[X] → [X³]",
            "timestamp": datetime.now().isoformat()
        }
        
        if persist:
            self.cloud["points"].append({
                "hash": result["seed_hash"],
                "coords": coords,
                "tone": tone,
                "mode": mode,
                "timestamp": result["timestamp"]
            })
            self.cloud["total_thoughts"] += 1
            self._save_cloud()
            result["cloud_size"] = self.cloud["total_thoughts"]
        
        return result

    def get_cloud_stats(self) -> dict:
        """Obtener estadísticas de la nube de memoria."""
        if not self.cloud["points"]:
            return {"total": 0, "message": "Nube vacía"}
        
        points = self.cloud["points"]
        modes = {"ORDER": 0, "SHADOW": 0, "KHA0Z": 0}
        
        for p in points:
            mode = p.get("mode", "ORDER")
            modes[mode] = modes.get(mode, 0) + 1
        
        return {
            "total_points": len(points),
            "mode_distribution": modes,
            "first_thought": points[0]["timestamp"] if points else None,
            "last_thought": points[-1]["timestamp"] if points else None
        }

    def find_nearest(self, text: str, n: int = 3) -> list:
        """Encontrar los N puntos más cercanos a un pensamiento."""
        if not self.cloud["points"]:
            return []
        
        seed = self.text_to_num(text)
        target = self.map_to_sphere(seed)
        
        def distance(point):
            c = point["coords"]
            return math.sqrt(
                (c[0] - target[0])**2 + 
                (c[1] - target[1])**2 + 
                (c[2] - target[2])**2
            )
        
        sorted_points = sorted(self.cloud["points"], key=distance)
        return sorted_points[:n]


def visualize_ascii(coords: dict) -> str:
    """Generar una visualización ASCII simple de las coordenadas."""
    x, y, z = coords["x"], coords["y"], coords["z"]
    
    # Mapear a una cuadrícula 11x11
    gx = int((x + 1) * 5)  # 0-10
    gy = int((y + 1) * 5)  # 0-10
    
    grid = [["·" for _ in range(11)] for _ in range(11)]
    grid[5][5] = "○"  # Centro
    
    if 0 <= gx <= 10 and 0 <= gy <= 10:
        grid[10 - gy][gx] = "◉"
    
    lines = ["".join(row) for row in grid]
    return "\n".join(lines)


if __name__ == "__main__":
    mapper = HolographicMapper()
    
    if "--stats" in sys.argv:
        stats = mapper.get_cloud_stats()
        print(json.dumps(stats, indent=2))
    elif "--persist" in sys.argv:
        # Procesar y guardar en la nube
        idx = sys.argv.index("--persist")
        if idx + 1 < len(sys.argv):
            input_str = sys.argv[idx + 1]
        else:
            input_str = "EL SISTEMA ES LA ESTRUCTURA DEL VACÍO"
        result = mapper.process_thought(input_str, persist=True)
        print(json.dumps(result, indent=2))
    else:
        # Procesar sin guardar
        if len(sys.argv) > 1 and not sys.argv[1].startswith("--"):
            input_str = sys.argv[1]
        else:
            input_str = "EL SISTEMA ES LA ESTRUCTURA DEL VACÍO"
        
        result = mapper.process_thought(input_str)
        print(json.dumps(result, indent=2))
        
        print("\n--- VISUALIZACIÓN 2D (proyección X-Y) ---")
        print(visualize_ascii(result["coordinates"]))
        print(f"\nZ-depth: {result['coordinates']['z']:.4f}")
