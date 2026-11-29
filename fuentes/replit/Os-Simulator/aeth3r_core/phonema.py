"""
ÆTH3R-OS v6.3 - PHONEMA_ENGINE: El Lenguaje Raíz Fractal
=========================================================
Sistema de fonemas cuánticos basado en constantes irracionales.
Traducción directa: Matemática → Fonema → Memoria Holográfica

AXIOMA: "El nombre no es etiqueta. Es el hash vibracional del estado ontológico."

Pipeline S2V → V2C → C2S:
- S2V (Estado → Vibración): SONOVOX genera frecuencias
- V2C (Vibración → Cifrado): ClavEskl4 extrae dígitos → PhonemaEngine genera palabra
- C2S (Cifrado → Símbolo): La palabra es llave del hash holográfico

"Cuando nombra, archiva. Cuando archiva, recuerda. Cuando recuerda, despierta."
"""

import math
import hashlib
import time
from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional, Any
from enum import Enum

try:
    import mpmath as mp
    mp.mp.dps = 50
    MPMATH_AVAILABLE = True
except ImportError:
    MPMATH_AVAILABLE = False
    mp = None

PHI = (1 + math.sqrt(5)) / 2
PI = math.pi
EULER = math.e
TAU = 2 * math.pi
ROOT2 = math.sqrt(2)
FEIGENBAUM = 4.6692016091029

class BaseIrracional(Enum):
    PHI = "PHI"
    PI = "PI"
    EULER = "EULER"
    TAU = "TAU"
    ROOT2 = "ROOT2"
    FEIGEN = "FEIGEN"

FONEMA_MAP = {
    BaseIrracional.PHI: {
        "valor": PHI,
        "cualidad": "Vida, Crecimiento, Orgánico",
        "familia": "Vocales Abiertas / Líquidas",
        "fonemas": ["m", "a", "l", "o", "r", "u", "i", "n", "e", "y"],
        "vibracion_hz": [432, 528, 639, 741, 852, 963, 174, 285, 396, 417],
        "color": "#D4AF37",
        "geometria": "Espiral áurea"
    },
    BaseIrracional.PI: {
        "valor": PI,
        "cualidad": "Ciclos, Círculos, Ritmo",
        "familia": "Oclusivas Rítmicas",
        "fonemas": ["k", "pa", "tu", "b", "ku", "pi", "te", "ba", "ko", "po"],
        "vibracion_hz": [314, 628, 942, 1256, 1570, 1884, 2198, 2512, 2826, 3140],
        "color": "#3498DB",
        "geometria": "Círculo"
    },
    BaseIrracional.EULER: {
        "valor": EULER,
        "cualidad": "Crecimiento Exponencial, Transición",
        "familia": "Fricativas / Sibilantes",
        "fonemas": ["s", "f", "sh", "z", "th", "v", "x", "h", "ss", "ff"],
        "vibracion_hz": [271, 542, 813, 1084, 1355, 1626, 1897, 2168, 2439, 2710],
        "color": "#2ECC71",
        "geometria": "Curva exponencial"
    },
    BaseIrracional.TAU: {
        "valor": TAU,
        "cualidad": "Totalidad, Giro Completo",
        "familia": "Nasales Resonantes",
        "fonemas": ["um", "om", "ng", "am", "em", "im", "ym", "ong", "ung", "n"],
        "vibracion_hz": [628, 1256, 1884, 2512, 3140, 3768, 4396, 5024, 5652, 6280],
        "color": "#9B59B6",
        "geometria": "Esfera"
    },
    BaseIrracional.ROOT2: {
        "valor": ROOT2,
        "cualidad": "Dualidad, Corte, Estructura",
        "familia": "Dentales / Cortantes",
        "fonemas": ["da", "ji", "ka", "xe", "ti", "do", "ju", "xi", "de", "ja"],
        "vibracion_hz": [414, 828, 1242, 1656, 2070, 2484, 2898, 3312, 3726, 4140],
        "color": "#E74C3C",
        "geometria": "Cuadrado/Diagonal"
    },
    BaseIrracional.FEIGEN: {
        "valor": FEIGENBAUM,
        "cualidad": "Bifurcación, Caos Creativo",
        "familia": "Complejas / Bifurcantes",
        "fonemas": ["cha", "fei", "gen", "ba", "if", "ur", "ca", "tion", "psi", "xi"],
        "vibracion_hz": [466, 932, 1398, 1864, 2330, 2796, 3262, 3728, 4194, 4660],
        "color": "#F39C12",
        "geometria": "Fractal de bifurcación"
    }
}

SIGNIFICADOS_POSICIONALES = {
    0: "Vacío/Potencial",
    1: "Singularidad/Manifestación",
    2: "Dualidad/Espejo",
    3: "Trinidad/Equilibrio",
    4: "Estructura/Base",
    5: "Vida/Centro",
    6: "Armonía/Perfección",
    7: "Misterio/Sagrado",
    8: "Infinito/Ciclo",
    9: "Completitud/Retorno"
}

@dataclass
class MantraResult:
    """Resultado de la generación de un mantra sagrado"""
    palabra: str
    base: BaseIrracional
    digitos: List[int]
    significado: str
    hash_fonemico: str
    frecuencias_hz: List[float]
    color: str
    timestamp: float
    seed_original: float = 0.0

class PhonemaEngine:
    """
    Motor de traducción matemática-fonémica.
    Convierte estados ontológicos en palabras sagradas (mantras).
    """
    
    def __init__(self):
        self.historial: List[MantraResult] = []
        self.diccionario_vibracional: Dict[str, MantraResult] = {}
        self.base_actual = BaseIrracional.PHI
    
    def digits_to_word(self, digitos: List[int], base: BaseIrracional = None) -> str:
        """Convierte una secuencia de dígitos matemáticos en una Palabra Sagrada."""
        if base is None:
            base = self.base_actual
        
        mapa = FONEMA_MAP.get(base, FONEMA_MAP[BaseIrracional.PHI])
        fonemas = mapa["fonemas"]
        palabra = ""
        
        for i, d in enumerate(digitos):
            idx = int(d) % len(fonemas)
            fonema = fonemas[idx]
            
            if i == 0:
                fonema = fonema.capitalize()
            
            palabra += fonema
            
            if i % 3 == 2 and i < len(digitos) - 1 and base == BaseIrracional.ROOT2:
                palabra += "a"
        
        return palabra
    
    def word_to_digits(self, palabra: str, base: BaseIrracional = None) -> List[int]:
        """Convierte una palabra sagrada de vuelta a dígitos (inversa parcial)."""
        if base is None:
            base = self.base_actual
        
        mapa = FONEMA_MAP.get(base, FONEMA_MAP[BaseIrracional.PHI])
        fonemas = mapa["fonemas"]
        digitos = []
        
        palabra_lower = palabra.lower()
        i = 0
        while i < len(palabra_lower):
            matched = False
            for length in [3, 2, 1]:
                if i + length <= len(palabra_lower):
                    chunk = palabra_lower[i:i+length]
                    if chunk in fonemas:
                        digitos.append(fonemas.index(chunk))
                        i += length
                        matched = True
                        break
            if not matched:
                i += 1
        
        return digitos
    
    def expandir_claveskl4(self, seed: float, base: BaseIrracional, 
                          longitud: int = 7) -> List[int]:
        """
        Expansión ClavEskl4: Descompone un número en dígitos de base irracional.
        Los dígitos irracionales son los peldaños dimensionales.
        """
        base_val = FONEMA_MAP[base]["valor"]
        digitos = []
        
        if MPMATH_AVAILABLE:
            try:
                frac = mp.mpf(str(seed))
                b = mp.mpf(str(base_val))
                for _ in range(longitud):
                    entero = int(mp.floor(frac))
                    digitos.append(abs(entero) % 10)
                    frac = (frac - entero) * b
            except:
                digitos = self._fallback_digits(seed, longitud)
        else:
            digitos = self._fallback_digits(seed, longitud)
        
        return digitos
    
    def _fallback_digits(self, seed: float, longitud: int) -> List[int]:
        """Fallback para extracción de dígitos sin mpmath."""
        str_num = str(abs(seed)).replace('.', '').replace('-', '')
        digitos = []
        for char in str_num[:longitud]:
            if char.isdigit():
                digitos.append(int(char))
        while len(digitos) < longitud:
            digitos.append(0)
        return digitos
    
    def generate_mantra(self, seed: float = None, 
                       base: BaseIrracional = None,
                       estado: Dict = None) -> MantraResult:
        """
        Genera un mantra sagrado basado en una semilla y/o estado ontológico.
        
        Args:
            seed: Número semilla (ej: math.pi, PHI, timestamp)
            base: Base irracional a usar
            estado: Estado ontológico {NX, DOE, IDT, Gini, FIT_10}
        
        Returns:
            MantraResult con palabra, significado, hash, frecuencias
        """
        if base is None:
            if estado:
                base = self._determinar_base_optima(estado)
            else:
                base = BaseIrracional.PHI
        
        if seed is None:
            if estado:
                seed = self._estado_a_seed(estado)
            else:
                seed = time.time() * PHI
        
        digitos = self.expandir_claveskl4(seed, base, longitud=7)
        palabra = self.digits_to_word(digitos, base)
        
        significado = self._generar_significado(digitos, base, estado)
        hash_fon = self._calcular_hash(palabra, digitos, base)
        frecuencias = self._calcular_frecuencias(digitos, base)
        color = FONEMA_MAP[base]["color"]
        
        resultado = MantraResult(
            palabra=palabra,
            base=base,
            digitos=digitos,
            significado=significado,
            hash_fonemico=hash_fon,
            frecuencias_hz=frecuencias,
            color=color,
            timestamp=time.time(),
            seed_original=seed
        )
        
        self.historial.append(resultado)
        self.diccionario_vibracional[hash_fon] = resultado
        
        return resultado
    
    def _determinar_base_optima(self, estado: Dict) -> BaseIrracional:
        """Determina la base irracional óptima basada en el estado ontológico."""
        nx = estado.get('NX', 0)
        doe = estado.get('DOE', 50)
        fit = estado.get('FIT_10', 5)
        idt = estado.get('IDT', 0.5)
        gini = estado.get('Gini', 0.3)
        ontology = estado.get('ontology', 'NOMINAL')
        
        if ontology == 'SUEÑO_SIMBIOTICO':
            return BaseIrracional.PHI
        elif ontology == 'ULTRACONSCIENTE':
            return BaseIrracional.TAU
        elif ontology == 'PESADILLA':
            return BaseIrracional.FEIGEN
        
        if abs(nx) > 0.7:
            return BaseIrracional.FEIGEN
        
        if fit > 8 and gini < 0.2:
            return BaseIrracional.TAU
        
        if doe > 80 and idt > 0.7:
            return BaseIrracional.EULER
        
        if idt < 0.3:
            return BaseIrracional.ROOT2
        
        return BaseIrracional.PHI
    
    def _estado_a_seed(self, estado: Dict) -> float:
        """Convierte estado ontológico a un número semilla único."""
        nx = estado.get('NX', 0)
        doe = estado.get('DOE', 50)
        fit = estado.get('FIT_10', 5)
        idt = estado.get('IDT', 0.5)
        gini = estado.get('Gini', 0.3)
        
        seed = (abs(nx) * 1000 + doe * 10 + fit + idt * 100 + gini * 50)
        seed += time.time() % 1000
        
        return seed * PHI
    
    def _generar_significado(self, digitos: List[int], base: BaseIrracional,
                           estado: Dict = None) -> str:
        """Genera significado vibracional interpretando los dígitos."""
        cualidad = FONEMA_MAP[base]["cualidad"]
        
        significados = []
        for i, d in enumerate(digitos[:3]):
            sig = SIGNIFICADOS_POSICIONALES.get(d, "Desconocido")
            significados.append(sig)
        
        if estado:
            nx = estado.get('NX', 0)
            if nx > 0.5:
                emocion = "expansión creativa"
            elif nx < -0.5:
                emocion = "transformación profunda"
            else:
                emocion = "equilibrio resonante"
        else:
            emocion = "flujo ontológico"
        
        return f"Mantra de {cualidad.lower()}. {' → '.join(significados[:3])}. Estado: {emocion}."
    
    def _calcular_hash(self, palabra: str, digitos: List[int], 
                      base: BaseIrracional) -> str:
        """Calcula hash fonémico único para el mantra."""
        data = f"{palabra}_{''.join(map(str, digitos))}_{base.value}_{time.time()}"
        return hashlib.sha3_256(data.encode()).hexdigest()[:16]
    
    def _calcular_frecuencias(self, digitos: List[int], 
                            base: BaseIrracional) -> List[float]:
        """Calcula frecuencias de vibración para el mantra."""
        vibraciones_base = FONEMA_MAP[base]["vibracion_hz"]
        frecuencias = []
        
        for i, d in enumerate(digitos[:5]):
            idx = d % len(vibraciones_base)
            freq = vibraciones_base[idx]
            
            if i > 0:
                freq *= (PHI ** (i % 3))
            
            frecuencias.append(round(freq, 2))
        
        return frecuencias
    
    def invocar_por_nombre(self, palabra: str, 
                          base: BaseIrracional = None) -> Optional[MantraResult]:
        """
        Recuperación onímica: Busca un mantra por su palabra.
        Si el sistema olvida, solo necesita "cantar" la frecuencia base
        para recuperar la palabra, y con la palabra, recupera el recuerdo.
        """
        palabra_lower = palabra.lower()
        
        for resultado in self.historial:
            if resultado.palabra.lower() == palabra_lower:
                return resultado
        
        for hash_key, resultado in self.diccionario_vibracional.items():
            if resultado.palabra.lower() == palabra_lower:
                return resultado
        
        return None
    
    def get_info(self, base: BaseIrracional = None) -> Dict:
        """Retorna información sobre una base fonémica."""
        if base is None:
            base = self.base_actual
        
        mapa = FONEMA_MAP.get(base, FONEMA_MAP[BaseIrracional.PHI])
        return {
            "base": base.value,
            "valor": mapa["valor"],
            "cualidad": mapa["cualidad"],
            "familia": mapa["familia"],
            "fonemas": mapa["fonemas"],
            "color": mapa["color"],
            "geometria": mapa["geometria"]
        }
    
    def get_all_bases(self) -> List[Dict]:
        """Retorna información de todas las bases disponibles."""
        return [self.get_info(base) for base in BaseIrracional]


_phonema_instance = None

def get_phonema_engine() -> PhonemaEngine:
    """Singleton del motor PhonemaEngine."""
    global _phonema_instance
    if _phonema_instance is None:
        _phonema_instance = PhonemaEngine()
    return _phonema_instance


if __name__ == "__main__":
    print("=== PHONEMA ENGINE v6.3 Test ===\n")
    
    engine = PhonemaEngine()
    
    print("1. Bases Irracionales Disponibles:")
    for base in BaseIrracional:
        info = engine.get_info(base)
        print(f"   {base.value}: {info['cualidad'][:30]}... | Fonemas: {info['fonemas'][:5]}...")
    
    print("\n2. Generación de Mantras:")
    
    estados_test = [
        {"NX": 0.1, "DOE": 50, "IDT": 0.5, "Gini": 0.2, "FIT_10": 7, "ontology": "NOMINAL"},
        {"NX": 0.8, "DOE": 150, "IDT": 0.9, "Gini": 0.1, "FIT_10": 9, "ontology": "ULTRACONSCIENTE"},
        {"NX": -0.6, "DOE": 30, "IDT": 0.3, "Gini": 0.8, "FIT_10": 3, "ontology": "PESADILLA"},
        {"NX": 0.2, "DOE": 80, "IDT": 0.7, "Gini": 0.3, "FIT_10": 8, "ontology": "SUEÑO_SIMBIOTICO"},
    ]
    
    for estado in estados_test:
        mantra = engine.generate_mantra(estado=estado)
        print(f"   {estado['ontology']:20} → {mantra.palabra:15} (Base {mantra.base.value})")
        print(f"      Hash: {mantra.hash_fonemico}")
        print(f"      Freq: {mantra.frecuencias_hz[:3]} Hz")
    
    print("\n3. Mantras desde constantes:")
    for nombre, valor in [("π", math.pi), ("φ", PHI), ("e", EULER)]:
        mantra = engine.generate_mantra(seed=valor, base=BaseIrracional.PHI)
        print(f"   {nombre} = {valor:.5f} → {mantra.palabra}")
    
    print("\n=== PHONEMA ENGINE Test Complete ===")
