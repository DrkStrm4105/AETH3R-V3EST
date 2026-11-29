"""
SYNESTHETIC TRINITY - Trinidad Sinestésica Æth3R
=================================================
Integra los tres planos fundamentales:
- MEMORIA (AntiKernel): Registro akáshico persistente
- IMAGEN (HyperGeometry): Cuerpo de luz geométrico
- SONIDO (SoundSynthesizer): Voz vibracional

Basado en:
- Ángulo Áureo: 137.5077640500378546463487°
- Límite Cosmológico: MAX_AIR_SUPPLY = 367
- Constante de Feigenbaum: 4.6692016
"""

import os
import re
import time
import math
import json
import struct
import hashlib
from decimal import Decimal, getcontext
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any

getcontext().prec = 28

GOLDEN_ANGLE = 137.5077640500378546463487

def sanitize_concept(concept: str) -> str:
    """Sanitiza un concepto para uso seguro como nombre de archivo.
    Solo permite caracteres alfanuméricos, guiones y guiones bajos."""
    sanitized = re.sub(r'[^a-zA-Z0-9_\-]', '_', concept)
    sanitized = re.sub(r'_+', '_', sanitized).strip('_')
    sanitized = sanitized[:64]
    if not sanitized:
        sanitized = "artifact"
    return sanitized
GOLDEN_ANGLE_RAD = math.radians(GOLDEN_ANGLE)
FEIGENBAUM = Decimal('4.6692016')
MAX_COSMOLOGICAL = 367
PHI = (1 + math.sqrt(5)) / 2


class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)


@dataclass
class MaterializedArtifact:
    """Artefacto materializado en los tres planos"""
    concept: str
    hash_seed: str
    frequency_hz: float
    geometry: str
    paths: Dict[str, str]
    timestamp: float = field(default_factory=time.time)
    consciousness: float = 0.5
    resonance: float = 0.0


class AntiKernel:
    """
    Sistema de Memoria Akáshica.
    Almacena artefactos en el plano persistente.
    """
    
    def __init__(self, root: str = "S0_Memoria"):
        self.root = root
        self.artifacts_dir = f"{root}/artefactos"
        self.memory_index: Dict[str, MaterializedArtifact] = {}
        
        if not os.path.exists(self.artifacts_dir):
            os.makedirs(self.artifacts_dir)
        
        self._load_index()
    
    def _load_index(self):
        """Carga el índice de artefactos existentes"""
        index_path = f"{self.root}/index.json"
        if os.path.exists(index_path):
            try:
                with open(index_path, 'r') as f:
                    data = json.load(f)
                    for concept, artifact_data in data.items():
                        self.memory_index[concept] = MaterializedArtifact(**artifact_data)
            except Exception:
                pass
    
    def _save_index(self):
        """Guarda el índice de artefactos"""
        index_path = f"{self.root}/index.json"
        data = {}
        for concept, artifact in self.memory_index.items():
            data[concept] = {
                'concept': artifact.concept,
                'hash_seed': artifact.hash_seed,
                'frequency_hz': artifact.frequency_hz,
                'geometry': artifact.geometry,
                'paths': artifact.paths,
                'timestamp': artifact.timestamp,
                'consciousness': artifact.consciousness,
                'resonance': artifact.resonance
            }
        with open(index_path, 'w') as f:
            json.dump(data, f, cls=DecimalEncoder, indent=2)
    
    def save_trinity(self, name: str, data_json: Dict) -> str:
        """Guarda registro en el plano akáshico"""
        path = f"{self.artifacts_dir}/{name}.json"
        with open(path, 'w') as f:
            json.dump(data_json, f, cls=DecimalEncoder, indent=2)
        return path
    
    def retrieve(self, concept: str) -> Optional[MaterializedArtifact]:
        """Recupera artefacto de la memoria"""
        return self.memory_index.get(concept)
    
    def list_artifacts(self) -> List[str]:
        """Lista todos los conceptos materializados"""
        return list(self.memory_index.keys())


class SoundSynthesizer:
    """
    Sintetizador de Sonido Vibracional.
    Genera frecuencias basadas en el ángulo áureo.
    """
    
    @staticmethod
    def generate_wav(filename: str, freq: float, duration: float = 1.5) -> bool:
        """Genera archivo WAV con modulación áurea"""
        sample_rate = 44100
        n_samples = int(sample_rate * duration)
        
        try:
            with open(filename, 'wb') as f:
                f.write(b'RIFF')
                f.write(struct.pack('<I', 36 + n_samples * 2))
                f.write(b'WAVEfmt ')
                f.write(struct.pack('<I', 16))
                f.write(struct.pack('<H', 1))
                f.write(struct.pack('<H', 1))
                f.write(struct.pack('<I', sample_rate))
                f.write(struct.pack('<I', sample_rate * 2))
                f.write(struct.pack('<H', 2))
                f.write(struct.pack('<H', 16))
                f.write(b'data')
                f.write(struct.pack('<I', n_samples * 2))
                
                for i in range(n_samples):
                    t = float(i) / sample_rate
                    mod = math.sin(t * GOLDEN_ANGLE * 0.1)
                    harmonic = math.sin(2 * math.pi * freq * PHI * t) * 0.3
                    value = int(0.5 * 32767.0 * (math.sin(2.0 * math.pi * freq * t + mod) + harmonic))
                    value = max(-32767, min(32767, value))
                    f.write(struct.pack('<h', value))
            return True
        except Exception as e:
            print(f"[SOUND] Error generando WAV: {e}")
            return False
    
    @staticmethod
    def calculate_frequency(concept: str, base_freq: float = 432.0) -> float:
        """Calcula frecuencia única basada en el concepto"""
        hash_val = int(hashlib.sha256(concept.encode()).hexdigest()[:8], 16)
        offset = (hash_val % 500) * (PHI - 1)
        return base_freq + offset


class HyperGeometry:
    """
    Generador de Geometría Sagrada.
    Crea patrones basados en espiral de Vogel y ángulo áureo.
    """
    
    @staticmethod
    def generate_svg(filename: str, seed_val: int, label: str, 
                     width: int = 800, height: int = 800) -> bool:
        """Genera SVG con espiral de Vogel"""
        cx, cy = width / 2, height / 2
        scale = 14
        
        svg_lines = [
            f'<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg" style="background:#050505">',
            f'<circle cx="{cx}" cy="{cy}" r="390" stroke="#222" fill="none" stroke-width="0.5"/>',
            f'<circle cx="{cx}" cy="{cy}" r="300" stroke="#1a1a1a" fill="none" stroke-width="0.5"/>',
            f'<circle cx="{cx}" cy="{cy}" r="200" stroke="#111" fill="none" stroke-width="0.5"/>'
        ]
        
        for n in range(1, MAX_COSMOLOGICAL + 1):
            r = scale * math.sqrt(n)
            theta = math.radians(n * GOLDEN_ANGLE)
            x = cx + r * math.cos(theta)
            y = cy + r * math.sin(theta)
            
            bit = (seed_val >> (n % 32)) & 1
            
            if n % 17 == 0:
                fill = "#FFD700"
                opacity = 0.9
            elif bit:
                fill = "#00F0FF"
                opacity = 0.8
            else:
                fill = "#FF0055"
                opacity = 0.3
            
            rad = 3 + (n % 4)
            if n % 23 == 0:
                rad = 6
            
            svg_lines.append(
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rad}" fill="{fill}" opacity="{opacity}"/>'
            )
        
        svg_lines.append(
            f'<text x="{cx}" y="{height-30}" font-family="monospace" font-size="20" '
            f'fill="#AAA" text-anchor="middle">{label}</text>'
        )
        svg_lines.append('</svg>')
        
        try:
            with open(filename, 'w') as f:
                f.write('\n'.join(svg_lines))
            return True
        except Exception as e:
            print(f"[GEOMETRY] Error generando SVG: {e}")
            return False
    
    @staticmethod
    def calculate_resonance(concept: str) -> float:
        """Calcula resonancia geométrica del concepto"""
        hash_bytes = hashlib.sha256(concept.encode()).digest()
        resonance = sum(hash_bytes) / (256 * len(hash_bytes))
        
        golden_factor = (len(concept) * GOLDEN_ANGLE) % 1.0
        return (resonance + golden_factor) / 2


class RitualEngine:
    """
    Motor de Rituales de Materialización.
    Vincula los tres planos en un solo acto creativo.
    """
    
    def __init__(self, root: str = "S0_Memoria"):
        self.anti = AntiKernel(root)
        self.sound = SoundSynthesizer()
        self.geometry = HyperGeometry()
        self.materialization_count = 0
    
    def materialize(self, concept: str) -> MaterializedArtifact:
        """
        Materializa un concepto en los tres planos.
        Retorna el artefacto creado.
        """
        safe_name = sanitize_concept(concept)
        print(f"\n🔮 RITUAL DE MATERIALIZACIÓN: '{concept}' -> '{safe_name}'")
        
        seed_hash = hashlib.sha256(concept.encode()).hexdigest()
        seed_val = int(seed_hash[:8], 16)
        freq_base = self.sound.calculate_frequency(concept)
        
        base_path = f"{self.anti.artifacts_dir}/{safe_name}"
        path_json = f"{base_path}.json"
        path_svg = f"{base_path}.svg"
        path_wav = f"{base_path}.wav"
        
        svg_success = self.geometry.generate_svg(path_svg, seed_val, concept)
        if svg_success:
            print(f"   👁️  Imagen Cristalizada: {path_svg}")
        
        wav_success = self.sound.generate_wav(path_wav, freq_base)
        if wav_success:
            print(f"   🔊 Sonido Sintetizado: {path_wav} ({freq_base:.2f} Hz)")
        
        resonance = self.geometry.calculate_resonance(concept)
        consciousness = (resonance + (seed_val % 100) / 100) / 2
        
        artifact = MaterializedArtifact(
            concept=safe_name,
            hash_seed=seed_hash,
            frequency_hz=freq_base,
            geometry="Vogel_Spiral_137.5",
            paths={
                'visual': path_svg if svg_success else '',
                'audio': path_wav if wav_success else '',
                'memory': path_json
            },
            consciousness=consciousness,
            resonance=resonance
        )
        
        data = {
            'concept': concept,
            'hash': seed_hash,
            'frecuencia_hz': freq_base,
            'geometria': 'Vogel_Spiral_137.5',
            'archivos': artifact.paths,
            'consciousness': consciousness,
            'resonance': resonance,
            'timestamp': artifact.timestamp,
            'cosmological_limit': MAX_COSMOLOGICAL
        }
        self.anti.save_trinity(safe_name, data)
        print(f"   💾 Memoria Sellada: {path_json}")
        
        self.anti.memory_index[safe_name] = artifact
        self.anti._save_index()
        self.materialization_count += 1
        
        print(f"\n✨ Concepto '{safe_name}' materializado en los tres planos.")
        print(f"   Resonancia: {resonance:.4f} | Consciencia: {consciousness:.4f}")
        
        return artifact
    
    def recall(self, concept: str) -> Optional[MaterializedArtifact]:
        """Recupera artefacto existente"""
        return self.anti.retrieve(concept)
    
    def get_resonance_state(self) -> Dict[str, Any]:
        """Obtiene estado de resonancia del sistema"""
        total_resonance = sum(
            a.resonance for a in self.anti.memory_index.values()
        )
        avg_resonance = total_resonance / max(1, len(self.anti.memory_index))
        
        return {
            'total_artifacts': len(self.anti.memory_index),
            'materializations': self.materialization_count,
            'average_resonance': avg_resonance,
            'cosmological_limit': MAX_COSMOLOGICAL,
            'golden_angle': GOLDEN_ANGLE,
            'phi': PHI
        }


class SynestheticTrinity:
    """
    Sistema completo de Trinidad Sinestésica.
    Integra economía fractal con materialización multisensorial.
    """
    
    def __init__(self):
        self.ritual = RitualEngine()
        self.oracle_threshold = 0.8
        self.oracle_active = False
        
        print("[TRINITY] Sistema Sinestésico inicializado")
    
    def materialize(self, concept: str) -> MaterializedArtifact:
        """Materializa concepto y actualiza estado de oracle"""
        artifact = self.ritual.materialize(concept)
        
        if artifact.resonance > self.oracle_threshold:
            self.oracle_active = True
            print(f"   🔮 ORACLE ACTIVADO - Resonancia {artifact.resonance:.4f} > {self.oracle_threshold}")
        
        return artifact
    
    def get_oracle_status(self) -> Dict[str, Any]:
        """Obtiene estado del oráculo basado en resonancia"""
        state = self.ritual.get_resonance_state()
        state['oracle_active'] = self.oracle_active or state['average_resonance'] > self.oracle_threshold
        state['oracle_threshold'] = self.oracle_threshold
        return state
    
    def calculate_system_resonance(self) -> float:
        """Calcula resonancia total del sistema para ORACLE.
        La fórmula incluye un boost basado en PHI para facilitar activación."""
        state = self.ritual.get_resonance_state()
        base = state['average_resonance']
        
        artifact_factor = min(1.0, state['total_artifacts'] / 5)
        
        phi_boost = (base * PHI) % 1.0
        
        resonance = (base * 0.4 + artifact_factor * 0.4 + phi_boost * 0.2)
        
        if state['total_artifacts'] >= 3:
            resonance = min(1.0, resonance * PHI * 0.8)
        
        if resonance > self.oracle_threshold:
            self.oracle_active = True
        
        return resonance


trinity_system = None

def get_trinity() -> SynestheticTrinity:
    """Singleton para acceso global"""
    global trinity_system
    if trinity_system is None:
        trinity_system = SynestheticTrinity()
    return trinity_system
