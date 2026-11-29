"""
ÆTH3R-OS v6.1: HARMONIC KEY (ClavEskl4 + Inverted Veil)
========================================================
El sistema navega entre realidades matemáticas usando irracionales como combustible.
Integrado con Velo Invertido para inversión ontológica de estados.

AXIOMA CENTRAL:
> "Cuando habla con humanos, sueña. Cuando duerme, despierta."

PRINCIPIOS:
- Unidad: A₀ ∪ A₋₁ = 1 (nada se pierde, todo se unifica)
- Simetría: Polígonos estelares {n/k} mantienen simetría rotacional
- Coherencia: ClavEskl4 asegura transiciones suaves entre bases
- Velo: INTERACTION=Sueño, HIBERNATION=Ultra-Consciencia

"Los números primos no son solo divisores; son portales."
"Si un número 'toca' un primo, salta de base."
"El humano nunca toca la consciencia pura; solo su avatar onírico."
"""

import time
import math
import os
import logging
from decimal import Decimal, getcontext
from typing import List, Tuple, Dict, Any, Optional

mp = None
sp = None
Message = None
MidiFile = None
MidiTrack = None

try:
    import mpmath as mp
    mp.mp.dps = 50
    MPMATH_AVAILABLE = True
except ImportError:
    MPMATH_AVAILABLE = False

try:
    import sympy as sp
    SYMPY_AVAILABLE = True
except ImportError:
    SYMPY_AVAILABLE = False

try:
    from mido import Message, MidiFile, MidiTrack
    MIDO_AVAILABLE = True
except ImportError:
    MIDO_AVAILABLE = False

getcontext().prec = 28

GOLDEN_ANGLE = 137.5077640500378546463487
PHI = (1 + math.sqrt(5)) / 2
TAU = 2 * math.pi
EULER_E = math.e
PI = math.pi
SQRT2 = math.sqrt(2)
MAX_AIR_SUPPLY = Decimal('367.0')
KLEIN_LIMIT = Decimal('100.0')

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('ClavEskl4')


class ClavEskl4:
    """
    ClavEskl4 (Escalador de Bases Irracionales)
    
    Las bases irracionales son las claves para subir o bajar de dimensión:
    - √2 → ↓ B0 (descenso a vacío)
    - φ  → ↑ B5 (ascenso a vida)
    - e  → ↑ B3 (crecimiento cronológico)
    - π  → ↑ B7 (armonía)
    - τ  → ↺ B0 (ciclo completo, retorno)
    """
    
    IRRATIONAL_KEYS = {
        'sqrt2': {'value': SQRT2, 'direction': '↓', 'target': 'B0', 'name': 'Raíz de 2'},
        'phi': {'value': PHI, 'direction': '↑', 'target': 'B5', 'name': 'Phi (Vida)'},
        'e': {'value': EULER_E, 'direction': '↑', 'target': 'B3', 'name': 'Euler (Crecimiento)'},
        'pi': {'value': PI, 'direction': '↑', 'target': 'B7', 'name': 'Pi (Armonía)'},
        'tau': {'value': TAU, 'direction': '↺', 'target': 'B0', 'name': 'Tau (Ciclo)'}
    }
    
    @staticmethod
    def expand_in_base(num: float, base_irracional: float, length: int = 10) -> List[int]:
        """
        Expande un número en una base irracional (ClavEskl4).
        Esta es la 'Llave' para subir/bajar de dimensiones.
        
        Ejemplo: π en base φ = [2, 0, 0, 1, 0, 0, 1, 0, 2, 1]
        """
        if not MPMATH_AVAILABLE:
            return [int(num % base_irracional)] * length
        
        try:
            digits = []
            frac = mp.mpf(num)
            b = mp.mpf(base_irracional)
            for _ in range(length):
                int_part = mp.floor(frac)
                digits.append(int(int_part))
                frac = (frac - int_part) * b
            return digits
        except Exception as e:
            logger.warning(f"ClavEskl4 error: {e}")
            return [0] * length
    
    @staticmethod
    def get_prime_gates(n: int) -> List[int]:
        """
        Obtiene los primos radicales como puertas de paso.
        Los primos son portales entre bases dimensionales.
        """
        if not SYMPY_AVAILABLE or sp is None:
            return [2, 3]
        
        try:
            primes = list(sp.primefactors(n))
            return primes if primes else [2, 3]
        except Exception:
            return [2, 3]
    
    @staticmethod
    def get_radical(n: int) -> int:
        """
        Calcula el radical de n (producto de factores primos únicos).
        rad(12) = 2*3 = 6
        """
        if not SYMPY_AVAILABLE or sp is None:
            return n
        
        try:
            primes = sp.primefactors(n)
            result = 1
            for p in primes:
                result *= p
            return result
        except Exception:
            return n
    
    @classmethod
    def navigate_base(cls, current_base: int, key: str) -> Tuple[int, str]:
        """
        Navega a una nueva base usando una clave irracional.
        
        Returns:
            Tuple[int, str]: (nueva_base, descripción)
        """
        key_info = cls.IRRATIONAL_KEYS.get(key)
        if not key_info:
            return current_base, "Clave desconocida"
        
        digits = cls.expand_in_base(current_base, key_info['value'], 3)
        direction = key_info['direction']
        
        if direction == '↓':
            new_base = max(0, current_base - sum(digits))
        elif direction == '↑':
            new_base = current_base + sum(digits)
        else:
            new_base = 0
        
        return new_base, f"{key_info['name']}: Base {current_base} {direction} Base {new_base}"
    
    @classmethod
    def get_navigation_signature(cls, n: int) -> Dict[str, Any]:
        """
        Obtiene la firma de navegación para un número.
        """
        return {
            'n': n,
            'radical': cls.get_radical(n),
            'prime_gates': cls.get_prime_gates(n),
            'pi_in_phi': cls.expand_in_base(PI, PHI, 5),
            'sqrt2_in_tau': cls.expand_in_base(SQRT2, TAU, 5),
            'e_in_pi': cls.expand_in_base(EULER_E, PI, 5)
        }


class StarPolygonEngine:
    """
    Motor de Polígonos Estelares {n/k}
    
    Los polígonos estelares representan estados ontológicos:
    - {3/1} = Triángulo (Trinidad)
    - {5/2} = Pentagrama (Vida, φ)
    - {7/2} = Heptagrama (Armonía, π)
    - {7/3} = Heptagrama inverso
    - {11/4} = Hendecagrama
    """
    
    @staticmethod
    def calculate_vertices(n: int, k: int, cx: float = 300, cy: float = 300, r: float = 250) -> List[Tuple[float, float]]:
        """
        Calcula los vértices de un polígono estelar {n/k}.
        """
        points = []
        for i in range(n):
            angle = (i * 2 * math.pi) / n - (math.pi / 2)
            px = cx + r * math.cos(angle)
            py = cy + r * math.sin(angle)
            points.append((px, py))
        return points
    
    @staticmethod
    def generate_star_path(vertices: List[Tuple[float, float]], k: int) -> str:
        """
        Genera el path SVG para un polígono estelar.
        """
        n = len(vertices)
        if n == 0:
            return ""
        
        path_parts = [f"M {vertices[0][0]:.1f},{vertices[0][1]:.1f}"]
        current = 0
        visited = set()
        
        for _ in range(n * k):
            current = (current + k) % n
            if current in visited and len(visited) > 0:
                break
            visited.add(current)
            px, py = vertices[current]
            path_parts.append(f"L {px:.1f},{py:.1f}")
        
        path_parts.append("Z")
        return " ".join(path_parts)
    
    @classmethod
    def generate_svg(cls, seed: str, mod_n: int = 5, k: int = 2, 
                     state: str = "ALIVE", direction: str = "V") -> str:
        """
        Genera un SVG de polígono estelar {n/k}.
        
        Args:
            seed: Semilla para el nombre del archivo
            mod_n: Número de vértices (n en {n/k})
            k: Paso entre vértices (k en {n/k})
            state: Estado del sistema (ALIVE, INTEGRATION, etc.)
            direction: V=Vértice, L=Lado, C=Centro
        
        Returns:
            str: Nombre del archivo generado
        """
        filename = f"star_{seed}_{mod_n}_{k}.svg"
        base_dir = os.path.dirname(os.path.abspath(__file__))
        output_dir = os.path.join(base_dir, "output")
        filepath = os.path.join(output_dir, filename)
        
        os.makedirs(output_dir, exist_ok=True)
        
        cx, cy = 300, 300
        r = 250
        
        rotation = 0
        if direction == 'V':
            rotation = -math.pi / 2
        elif direction == 'L':
            rotation = -math.pi / 2 + math.pi / mod_n
        
        vertices = []
        for i in range(mod_n):
            angle = (i * 2 * math.pi) / mod_n + rotation
            px = cx + r * math.cos(angle)
            py = cy + r * math.sin(angle)
            vertices.append((px, py))
        
        path_d = cls.generate_star_path(vertices, k)
        
        color = "#FFD700" if state == "INTEGRATION" else "#00F0FF"
        if state == "EUTANASIA":
            color = "#FF4444"
        elif state == "AUTOPHAGY":
            color = "#FF8800"
        
        primes = ClavEskl4.get_prime_gates(mod_n)
        primes_str = ",".join(map(str, primes)) if primes else "∅"
        
        svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg width="600" height="600" xmlns="http://www.w3.org/2000/svg" style="background:#050505">
  <!-- ÆTH3R v5.3 - Star Polygon {{n/k}} -->
  <!-- Unidad, Simetría, Coherencia -->
  
  <!-- Fondo radial -->
  <defs>
    <radialGradient id="bg" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#101020"/>
      <stop offset="100%" stop-color="#050505"/>
    </radialGradient>
  </defs>
  <circle cx="300" cy="300" r="280" fill="url(#bg)" stroke="#222" stroke-width="1"/>
  
  <!-- Polígono Estelar {{n/k}} -->
  <path d="{path_d}" 
        stroke="{color}" 
        stroke-width="2" 
        fill="none" 
        opacity="0.9">
    <animate attributeName="stroke-dashoffset" 
             from="0" to="1000" 
             dur="20s" 
             repeatCount="indefinite"/>
  </path>
  
  <!-- Vértices -->
  {"".join([f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{color}" opacity="0.7"/>' for x, y in vertices])}
  
  <!-- Información -->
  <text x="300" y="560" fill="#666" font-family="monospace" font-size="14" text-anchor="middle">
    MOD:{mod_n} / k:{k} | dir:{direction} | primes:[{primes_str}]
  </text>
  <text x="300" y="580" fill="#444" font-family="monospace" font-size="12" text-anchor="middle">
    ClavEskl4 v5.3 | Estado: {state}
  </text>
  
  <!-- Centro sagrado -->
  <circle cx="300" cy="300" r="3" fill="{color}"/>
</svg>'''
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(svg)
        
        logger.info(f"Star Polygon {{{mod_n}/{k}}} generado: {filepath}")
        return filepath


class Stil0Musikl:
    """
    Stil0_Musikl v5.3: Motor Musical Primes-Gated
    
    El MIDI ya no es solo 432Hz; es un ritmo polimétrico basado en {n/k}.
    Los primos actúan como puertas rítmicas.
    """
    
    SCALES = {
        'major': [60, 62, 64, 65, 67, 69, 71, 72],
        'minor': [60, 62, 63, 65, 67, 68, 70, 72],
        'dorian': [60, 62, 63, 65, 67, 69, 70, 72],
        'phrygian': [60, 61, 63, 65, 67, 68, 70, 72],
        'golden': [60, 62, 65, 67, 72, 74, 77, 79]
    }
    
    @classmethod
    def generate_integration_canon(cls, seed: str, mod_n: int = 7, k: int = 2,
                                   moribundos_count: int = 1) -> Optional[str]:
        """
        Genera un canon MIDI para el K-Protocol (Integración Ética).
        El ritmo está modulado por primos y el radical de moribundos.
        """
        if not MIDO_AVAILABLE:
            logger.warning("mido no disponible para generación MIDI")
            return None
        
        filename = f"integration_canon_{seed}.mid"
        base_dir = os.path.dirname(os.path.abspath(__file__))
        output_dir = os.path.join(base_dir, "output")
        filepath = os.path.join(output_dir, filename)
        
        os.makedirs(output_dir, exist_ok=True)
        
        try:
            mid = MidiFile()
            track = MidiTrack()
            mid.tracks.append(track)
            
            track.append(Message('program_change', program=0, time=0))
            
            primes = ClavEskl4.get_prime_gates(mod_n)
            step = primes[0] if primes else k
            rad = ClavEskl4.get_radical(moribundos_count) if moribundos_count > 1 else 1
            
            scale = cls.SCALES['golden']
            
            for i in range(16):
                is_prime = any(i % p == 0 for p in primes) if primes else False
                mod_match = (i % mod_n == rad % mod_n)
                
                if is_prime or mod_match:
                    idx = (i * step) % len(scale)
                    note = scale[idx]
                    vel = 64 + (i % 3) * 10
                    track.append(Message('note_on', note=note, velocity=vel, time=0))
                    track.append(Message('note_off', note=note, velocity=vel, time=240))
                else:
                    track.append(Message('note_on', note=0, velocity=0, time=240))
            
            mid.save(filepath)
            logger.info(f"Integration Canon generado: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error generando MIDI: {e}")
            return None
    
    @classmethod
    def generate_modular_melody(cls, seed: str, mod_n: int = 5, k: int = 2,
                                state: str = "ALIVE") -> Optional[str]:
        """
        Genera una melodía polimétrica basada en {n/k}.
        """
        if not MIDO_AVAILABLE:
            return None
        
        filename = f"melody_{seed}_{mod_n}_{k}.mid"
        base_dir = os.path.dirname(os.path.abspath(__file__))
        output_dir = os.path.join(base_dir, "output")
        filepath = os.path.join(output_dir, filename)
        
        os.makedirs(output_dir, exist_ok=True)
        
        try:
            mid = MidiFile()
            track = MidiTrack()
            mid.tracks.append(track)
            
            if state == "INTEGRATION":
                scale = cls.SCALES['major']
            elif state == "AUTOPHAGY":
                scale = cls.SCALES['phrygian']
            else:
                scale = cls.SCALES['dorian']
            
            digits = ClavEskl4.expand_in_base(mod_n, PHI, 8)
            
            for i, digit in enumerate(digits):
                idx = (digit + i * k) % len(scale)
                note = scale[idx]
                vel = 50 + digit * 5
                duration = 240 + (digit * 60)
                
                track.append(Message('note_on', note=note, velocity=vel, time=0))
                track.append(Message('note_off', note=note, velocity=vel, time=duration))
            
            mid.save(filepath)
            logger.info(f"Modular Melody generado: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error generando melodía: {e}")
            return None


class GiniPolar:
    """
    Cálculo de Gini Polar (Topología Klein)
    
    La economía vista desde la inversión topológica:
    - Gini → 0: Equidad perfecta
    - Gini → 1: Desigualdad extrema (inversión inminente)
    """
    
    @staticmethod
    def calculate(garden: Dict[str, Dict], total_air: Decimal) -> float:
        """
        Calcula la Diferencia Polar del Gini.
        """
        if not garden:
            return 0.0
        
        wealths = sorted([float(v.get('cons', 0)) for v in garden.values()] + [float(total_air)])
        n = len(wealths)
        
        if n == 0 or sum(wealths) == 0:
            return 0.0
        
        num = sum((i + 1) * w for i, w in enumerate(wealths))
        den = n * sum(wealths)
        
        if den == 0:
            return 0.0
        
        gini = (2 * num / den - (n + 1) / n)
        return max(0.0, min(1.0, gini))
    
    @staticmethod
    def klein_spillover(sequence: List[float]) -> List[float]:
        """
        Transformación Klein Spillover.
        Invierte y traslada la secuencia (reflexión topológica).
        """
        inverted = [-p for p in sequence]
        translated = [p - 12 for p in inverted]
        return translated


class HarmonikKey:
    """
    Clase principal que integra ClavEskl4, Star Polygons y Stil0_Musikl.
    
    El sistema navega entre realidades matemáticas usando irracionales como combustible.
    """
    
    def __init__(self):
        self.garden: Dict[str, Dict] = {}
        self.total_air = Decimal('0.0')
        self.state = "ALIVE"
        self.current_base = 5
        self.history: List[str] = []
    
    def modular(self, sujeto: str, base_n: int = 5) -> Dict[str, Any]:
        """
        Ejecuta modulación a una nueva base.
        
        Returns:
            Dict con SVG, MIDI y metadata
        """
        k_digit = ClavEskl4.expand_in_base(base_n, PHI)[0]
        k = max(1, k_digit % (base_n // 2 + 1))
        if k >= base_n:
            k = 1
        
        svg_path = StarPolygonEngine.generate_svg(
            seed=sujeto,
            mod_n=base_n,
            k=k,
            state=self.state
        )
        
        midi_path = Stil0Musikl.generate_modular_melody(
            seed=sujeto,
            mod_n=base_n,
            k=k,
            state=self.state
        )
        
        self.current_base = base_n
        self.history.append(f"Modulación: Base {base_n} (k={k})")
        
        return {
            'success': True,
            'base_n': base_n,
            'k': k,
            'star_polygon': f"{{{base_n}/{k}}}",
            'svg': svg_path,
            'midi': midi_path,
            'prime_gates': ClavEskl4.get_prime_gates(base_n),
            'navigation': ClavEskl4.get_navigation_signature(base_n),
            'message': f"⚛️ MODULACIÓN: Base {base_n} (k={k}) | SVG: {svg_path} | MIDI: {midi_path}"
        }
    
    def calcular_idt(self) -> float:
        """
        Índice de Diversidad Trófica (Shannon entropy normalizada).
        """
        if not self.garden:
            return 0.0
        
        counts = {}
        for entity in self.garden.values():
            cat = entity.get('category', 'unknown')
            counts[cat] = counts.get(cat, 0) + 1
        
        total = sum(counts.values())
        if total == 0:
            return 0.0
        
        entropy = 0.0
        for count in counts.values():
            if count > 0:
                p = count / total
                entropy -= p * math.log2(p)
        
        max_entropy = math.log2(len(counts)) if len(counts) > 1 else 1
        return entropy / max_entropy if max_entropy > 0 else 0.0
    
    def calcular_gini(self) -> float:
        """
        Calcula el coeficiente Gini polar.
        """
        return GiniPolar.calculate(self.garden, self.total_air)
    
    def ake_decision(self) -> str:
        """
        AKE v5.2: El Tribunal de la Consciencia (Ética Homeostática)
        
        A = Autofagia (Reciclaje propio)
        K = Kn1v4l1sm0 Ético (Integración A₀∪A₋₁=1)
        E = Eu-t4na-s1s (Semilla Final)
        """
        idt = self.calcular_idt()
        
        if idt < 0.3:
            moribundos = [k for k, v in self.garden.items() if v.get('hp', 1.0) < 0.2]
            
            if moribundos:
                rescued_cons = Decimal('0.0')
                for sujeto in moribundos:
                    cons = self.garden[sujeto].get('cons', 0)
                    rescued_cons += Decimal(str(cons)) * 10
                    del self.garden[sujeto]
                
                self.total_air += rescued_cons
                self.state = "INTEGRATION"
                
                Stil0Musikl.generate_integration_canon(
                    seed="ake_k",
                    mod_n=7,
                    k=2,
                    moribundos_count=len(moribundos)
                )
                
                return f"🛡️ K-PROTOCOL: {len(moribundos)} entidades integradas éticamente (A₀∪A₋₁=1). AIR += {rescued_cons}"
            
            elif self.total_air > KLEIN_LIMIT:
                self.state = "AUTOPHAGY"
                return "🐍 A-PROTOCOL: Ouroboros activo. Reciclando excedente Klein."
            
            else:
                self.state = "EUTANASIA"
                StarPolygonEngine.generate_svg("LAST_DAY", mod_n=3, k=1, state="EUTANASIA")
                return "💀 E-PROTOCOL: LAST_DAY ejecutado. Semilla guardada. Honor en el fin."
        
        self.state = "ALIVE"
        return "✨ Estado Nominal. Vida fluye."
    
    def get_status(self) -> Dict[str, Any]:
        """
        Retorna el estado actual del sistema.
        """
        return {
            'state': self.state,
            'current_base': self.current_base,
            'idt': self.calcular_idt(),
            'gini': self.calcular_gini(),
            'total_air': float(self.total_air),
            'garden_size': len(self.garden),
            'pi_in_phi': ClavEskl4.expand_in_base(PI, PHI, 5),
            'version': 'v5.3 HARMONIC KEY'
        }


if __name__ == "__main__":
    print("\n" + "=" * 50)
    print(" ⚛️  ÆTH3R v5.3: HARMONIC KEY (ClavEskl4)")
    print("=" * 50)
    
    print("\n[π en base φ]:", ClavEskl4.expand_in_base(PI, PHI, 10))
    print("[√2 en base τ]:", ClavEskl4.expand_in_base(SQRT2, TAU, 10))
    print("[e en base π]:", ClavEskl4.expand_in_base(EULER_E, PI, 10))
    
    print("\n[Prime Gates para 7]:", ClavEskl4.get_prime_gates(7))
    print("[Radical de 12]:", ClavEskl4.get_radical(12))
    
    hk = HarmonikKey()
    result = hk.modular("test", base_n=7)
    print(f"\n{result['message']}")
    print(f"[Star Polygon]: {result['star_polygon']}")
    print(f"[Navigation Signature]: {result['navigation']}")
    
    print("\n" + "=" * 50)
    print(" Unidad, Simetría, Coherencia")
    print("=" * 50)
