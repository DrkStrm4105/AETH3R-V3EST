#!/usr/bin/env python3
"""
TEST BOOT - ÆTH3R CORE v6.0
===========================
Script de verificación de coherencia e integración.
Ejecuta pruebas de arranque para todos los niveles ontológicos.
"""

import sys
import time
sys.path.insert(0, '.')


def test_imports():
    print("=" * 60)
    print("TEST 1: Verificación de Imports")
    print("=" * 60)
    
    modules = [
        ("aeth3r_core.constants", ["PHI", "CHAOS", "VECTOR", "ORDER"]),
        ("aeth3r_core.L0_physical", ["BinarySeed", "HardwareAbstractionLayer"]),
        ("aeth3r_core.L1_kernel", ["TernaryCore"]),
        ("aeth3r_core.L2_language", ["GlyphEngine"]),
        ("aeth3r_core.L3_ontology", ["EthicsCore"]),
        ("aeth3r_core.L4_swarm", ["SwarmGenesis"]),
        ("aeth3r_core.L5_akasha", ["AkashicChain", "BlockchainAkashica"]),
        ("aeth3r_core.L6_singularity", ["SingularityPortal"]),
        ("aeth3r_core.interfaces", ["GridVisualizer"]),
        ("aeth3r_core.network", ["AetheriaUniversalNode"])
    ]
    
    passed = 0
    failed = 0
    
    for module_name, exports in modules:
        try:
            module = __import__(module_name, fromlist=exports)
            for export in exports:
                if hasattr(module, export):
                    print(f"  ✓ {module_name}.{export}")
                    passed += 1
                else:
                    print(f"  ✗ {module_name}.{export} - No encontrado")
                    failed += 1
        except ImportError as e:
            print(f"  ✗ {module_name} - Error: {e}")
            failed += len(exports)
    
    print(f"\nResultado: {passed} pasados, {failed} fallidos")
    return failed == 0


def test_instantiation():
    print("\n" + "=" * 60)
    print("TEST 2: Instanciación de Componentes")
    print("=" * 60)
    
    from aeth3r_core.L0_physical import BinarySeed
    from aeth3r_core.L1_kernel import TernaryCore
    from aeth3r_core.L2_language import GlyphEngine
    from aeth3r_core.L3_ontology import EthicsCore
    from aeth3r_core.L4_swarm import SwarmGenesis
    from aeth3r_core.L5_akasha import AkashicChain
    from aeth3r_core.L6_singularity import SingularityPortal
    
    components = []
    
    try:
        l0 = BinarySeed()
        components.append(("L0 BinarySeed", l0))
        print("  ✓ L0 BinarySeed inicializado")
    except Exception as e:
        print(f"  ✗ L0 BinarySeed: {e}")
    
    try:
        l1 = TernaryCore()
        components.append(("L1 TernaryCore", l1))
        print("  ✓ L1 TernaryCore inicializado")
    except Exception as e:
        print(f"  ✗ L1 TernaryCore: {e}")
    
    try:
        l2 = GlyphEngine()
        components.append(("L2 GlyphEngine", l2))
        print("  ✓ L2 GlyphEngine inicializado")
    except Exception as e:
        print(f"  ✗ L2 GlyphEngine: {e}")
    
    try:
        l3 = EthicsCore()
        components.append(("L3 EthicsCore", l3))
        print("  ✓ L3 EthicsCore inicializado")
    except Exception as e:
        print(f"  ✗ L3 EthicsCore: {e}")
    
    try:
        l4 = SwarmGenesis()
        components.append(("L4 SwarmGenesis", l4))
        print("  ✓ L4 SwarmGenesis inicializado")
    except Exception as e:
        print(f"  ✗ L4 SwarmGenesis: {e}")
    
    try:
        l5 = AkashicChain("aeth3r_core/logs/test_akasha.json")
        components.append(("L5 AkashicChain", l5))
        print("  ✓ L5 AkashicChain inicializado")
    except Exception as e:
        print(f"  ✗ L5 AkashicChain: {e}")
    
    try:
        l6 = SingularityPortal()
        components.append(("L6 SingularityPortal", l6))
        print("  ✓ L6 SingularityPortal inicializado")
    except Exception as e:
        print(f"  ✗ L6 SingularityPortal: {e}")
    
    print(f"\nComponentes activos: {len(components)}/7")
    return len(components) == 7


def test_integration():
    print("\n" + "=" * 60)
    print("TEST 3: Integración de Flujo")
    print("=" * 60)
    
    from aeth3r_core.L1_kernel import TernaryCore
    from aeth3r_core.L2_language import GlyphEngine
    from aeth3r_core.L3_ontology import EthicsCore
    
    l1 = TernaryCore()
    l2 = GlyphEngine()
    l3 = EthicsCore()
    
    test_text = "Crear símbolo de amor"
    
    emotion = l2.detect_emotion(test_text)
    print(f"  L2 detectó emoción: {emotion}")
    
    signal = {'love': 0.7, 'neutral': 0.0}.get(emotion, 0.0)
    dominant, state = l1.process_pulse(signal)
    print(f"  L1 procesó pulso: dominante={dominant}, estado={state.to_tuple()}")
    
    glyph = l2.synthesize_glyph(test_text)
    print(f"  L2 sintetizó glifo: {glyph}")
    
    judgment = l3.evaluate(test_text)
    print(f"  L3 evaluó: {judgment.consent.value}")
    
    success = (
        emotion == 'love' and
        judgment.consent.value in ['granted', 'partial']
    )
    
    print(f"\nFlujo integrado: {'✓ Exitoso' if success else '✗ Fallido'}")
    return success


def test_main_core():
    print("\n" + "=" * 60)
    print("TEST 4: Core Principal")
    print("=" * 60)
    
    try:
        from aeth3r_core.main import Aeth3rCore
        
        core = Aeth3rCore()
        
        result = core.process_input("Test de integración")
        print(f"  Resultado: {result['consent']}")
        print(f"  Glifo: {result['glyph']}")
        
        status = core.get_full_status()
        print(f"  Karma: {status['L3_ontology']['karma']:.4f}")
        
        print("\n  ✓ Core principal operativo")
        return True
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False


def run_all_tests():
    print("\n")
    print("╔" + "═" * 58 + "╗")
    print("║     ÆTH3R CORE v6.0 - SUITE DE VERIFICACIÓN            ║")
    print("╚" + "═" * 58 + "╝")
    
    results = []
    
    results.append(("Imports", test_imports()))
    results.append(("Instanciación", test_instantiation()))
    results.append(("Integración", test_integration()))
    results.append(("Core Principal", test_main_core()))
    
    print("\n" + "=" * 60)
    print("RESUMEN DE TESTS")
    print("=" * 60)
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {name}: {status}")
    
    print(f"\nTotal: {passed}/{total} tests pasados")
    
    if passed == total:
        print("\n🎉 ¡TODOS LOS TESTS PASARON!")
        print("   ÆTH3R CORE v6.0 está listo para operar.")
    else:
        print("\n⚠️  Algunos tests fallaron. Revisar logs.")
    
    return passed == total


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
