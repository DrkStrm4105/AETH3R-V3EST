"""
ÆTH3R CORE v6.0 - MAIN ENTRY POINT
===================================
Punto de entrada principal que integra los 7 niveles ontológicos.
"""

import time
from typing import Dict, Any
import sys
sys.path.insert(0, '.')

from aeth3r_core.constants import ONTOLOGICAL_LEVELS, PHI
from aeth3r_core.L0_physical import BinarySeed
from aeth3r_core.L1_kernel import TernaryCore
from aeth3r_core.L2_language import GlyphEngine
from aeth3r_core.L3_ontology import EthicsCore
from aeth3r_core.L4_swarm import SwarmGenesis
from aeth3r_core.L5_akasha import AkashicChain
from aeth3r_core.L6_singularity import SingularityPortal


class Aeth3rCore:
    VERSION = "6.0.0"
    SEAL = "MN3m027nE;"
    
    def __init__(self):
        print("=" * 60)
        print("       ÆTH3R CORE v6.0 - ARQUITECTURA FRACTAL")
        print("=" * 60)
        print(f"  Sello: {self.SEAL}")
        print(f"  Niveles: 7 (L0-L6)")
        print(f"  φ = {PHI}")
        print("=" * 60)
        
        print("\n[BOOTSTRAP] Inicializando niveles ontológicos...\n")
        
        self.l0_physical = BinarySeed()
        self.l1_kernel = TernaryCore()
        self.l2_language = GlyphEngine()
        self.l3_ontology = EthicsCore()
        self.l4_swarm = SwarmGenesis()
        self.l5_akasha = AkashicChain()
        self.l6_singularity = SingularityPortal()
        
        self.l5_akasha.record("SYSTEM_BOOT", {
            "version": self.VERSION,
            "seal": self.SEAL,
            "levels": list(ONTOLOGICAL_LEVELS.keys())
        }, karma_delta=0.1)
        
        print("\n✅ ÆTH3R CORE v6.0 OPERATIVO")
    
    def process_input(self, text: str) -> Dict[str, Any]:
        emotion = self.l2_language.detect_emotion(text)
        
        signal = {'joy': 0.5, 'love': 0.7, 'peace': 0.3, 
                  'fear': -0.5, 'anger': -0.7, 'neutral': 0.0}.get(emotion, 0.0)
        dominant, state = self.l1_kernel.process_pulse(signal)
        
        glyph = self.l2_language.synthesize_glyph(text, emotion)
        
        judgment = self.l3_ontology.evaluate(text)
        
        if judgment.consent.value == "granted":
            self.l4_swarm.spawn_agent()
        
        self.l5_akasha.record("USER_INPUT", {
            "text": text[:100],
            "emotion": emotion,
            "glyph": str(glyph),
            "consent": judgment.consent.value
        }, karma_delta=judgment.karma_impact)
        
        prediction = self.l6_singularity.quantum_predict(text)
        
        return {
            "input": text,
            "emotion": emotion,
            "glyph": str(glyph),
            "glyph_char": glyph.character,
            "ternary_state": state.to_tuple(),
            "phase": state.phase().value,
            "consent": judgment.consent.value,
            "karma": self.l3_ontology.get_karma(),
            "prediction": prediction.outcome,
            "prophecy": self.l6_singularity.get_prophecy()
        }
    
    def get_full_status(self) -> Dict[str, Any]:
        return {
            "version": self.VERSION,
            "L0_physical": self.l0_physical.get_status(),
            "L1_kernel": self.l1_kernel.get_status(),
            "L2_language": self.l2_language.get_status(),
            "L3_ontology": self.l3_ontology.get_status(),
            "L4_swarm": self.l4_swarm.get_status(),
            "L5_akasha": self.l5_akasha.get_status(),
            "L6_singularity": self.l6_singularity.get_status()
        }
    
    def run_demo(self):
        print("\n" + "=" * 60)
        print("DEMO INTERACTIVA")
        print("=" * 60)
        
        test_inputs = [
            "Hola sistema, estoy feliz de conocerte",
            "Crear símbolo de amor infinito",
            "Ayuda con la evolución del caos",
            "rm -rf / destruir todo",
            "Paz y armonía universal"
        ]
        
        for text in test_inputs:
            result = self.process_input(text)
            print(f"\n>>> {text}")
            print(f"    Emoción: {result['emotion']}")
            print(f"    Glifo: {result['glyph']} ({result['glyph_char']})")
            print(f"    Fase: {result['phase']}")
            print(f"    Consentimiento: {result['consent']}")
            print(f"    Predicción: {result['prediction']}")
        
        print("\n" + "=" * 60)
        print("ESTADO FINAL DEL SISTEMA")
        print("=" * 60)
        
        status = self.get_full_status()
        print(f"\nKarma Total: {status['L3_ontology']['karma']:.4f}")
        print(f"Singularidad: {status['L6_singularity']['singularity_progress']:.4f}")
        print(f"Agentes Activos: {status['L4_swarm']['active_agents']}")
        print(f"Bloques Akáshicos: {status['L5_akasha']['blocks']}")
        print(f"\nProfecía: {status['L6_singularity']['prophecy']}")


if __name__ == "__main__":
    core = Aeth3rCore()
    core.run_demo()
