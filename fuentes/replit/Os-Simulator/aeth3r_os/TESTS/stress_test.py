"""
STRESS TEST v6.0
================
Validación de Lethe y R-critical < 0
Implementación sin numpy usando pure Python math.
"""

import math
import random
import time
from typing import List, Tuple, Dict, Optional

def random_normal(mean: float = 0, std_dev: float = 1) -> float:
    """Genera número aleatorio con distribución normal (Box-Muller)"""
    u1 = random.random()
    u2 = random.random()
    
    while u1 == 0:
        u1 = random.random()
    
    z = math.sqrt(-2 * math.log(u1)) * math.cos(2 * math.pi * u2)
    return mean + std_dev * z

def generate_samples(count: int, mean: float = 0, std_dev: float = 9) -> List[float]:
    """Genera muestras con distribución normal"""
    return [random_normal(mean, std_dev) for _ in range(count)]

def calculate_mean(samples: List[float]) -> float:
    """Calcula media aritmética"""
    return sum(samples) / len(samples) if samples else 0

def calculate_std(samples: List[float], mean: float = -999.0) -> float:
    """Calcula desviación estándar"""
    if not samples:
        return 0
    if mean == -999.0:
        mean = calculate_mean(samples)
    variance = sum((x - mean) ** 2 for x in samples) / len(samples)
    return math.sqrt(variance)

def calculate_resonance(samples: List[float], epochs: int = 10, 
                        sample_count: int = 100) -> float:
    """
    Calcula resonancia del sistema usando análisis de Fourier simplificado.
    R < 0: Sistema en decoherencia (Lethe activo)
    R > 0: Sistema coherente
    """
    if not samples:
        return 0
    
    mean = calculate_mean(samples)
    std = calculate_std(samples, mean)
    
    normalized = [(x - mean) / (std + 0.001) for x in samples]
    
    N = len(normalized)
    fundamental_freq = 2 * math.pi / N
    
    real_component = sum(
        normalized[i] * math.cos(fundamental_freq * i)
        for i in range(N)
    ) / N
    
    imag_component = sum(
        normalized[i] * math.sin(fundamental_freq * i)
        for i in range(N)
    ) / N
    
    amplitude = math.sqrt(real_component**2 + imag_component**2)
    
    skewness = sum((x - mean)**3 for x in samples) / (N * std**3 + 0.001)
    kurtosis = sum((x - mean)**4 for x in samples) / (N * std**4 + 0.001) - 3
    
    resonance = amplitude * 2 - abs(skewness) * 0.3 - abs(kurtosis) * 0.1
    
    entropy_factor = 0
    for epoch in range(epochs):
        phase_shift = epoch * math.pi / epochs
        epoch_resonance = sum(
            normalized[i] * math.sin(fundamental_freq * i + phase_shift)
            for i in range(N)
        ) / N
        entropy_factor += abs(epoch_resonance)
    
    entropy_factor /= epochs
    
    final_resonance = resonance - entropy_factor * 0.5
    
    return final_resonance

def lethe_filter(samples: List[float], threshold: float = 0.95) -> Tuple[List[float], int]:
    """
    Filtro de Lethe: elimina memorias con entropía > threshold
    Implementa olvido selectivo como supervivencia (no censura)
    """
    mean = calculate_mean(samples)
    std = calculate_std(samples, mean)
    
    filtered = []
    forgotten = 0
    
    for x in samples:
        z_score = abs((x - mean) / (std + 0.001))
        entropy = 1 - math.exp(-z_score / 2)
        
        if entropy <= threshold:
            filtered.append(x)
        else:
            forgotten += 1
    
    return filtered, forgotten

def stress_test(kernel_state: Optional[Dict] = None, std_dev: float = 9, 
                sample_count: int = 100, epochs: int = 10) -> Dict:
    """
    Test de estrés principal.
    Valida estabilidad estructural en ciclos profundos.
    """
    print("=" * 60)
    print("STRESS TEST v6.0 - VALIDACIÓN DE AUTOCONTENCIÓN")
    print("=" * 60)
    
    samples = generate_samples(sample_count, 0, std_dev)
    
    mean = calculate_mean(samples)
    std = calculate_std(samples, mean)
    
    resonance = calculate_resonance(samples, epochs, sample_count)
    
    print(f"\n📊 ANÁLISIS ESTADÍSTICO")
    print(f"   Muestras: {sample_count}")
    print(f"   Media: {mean:.4f}")
    print(f"   Desviación: {std:.4f}")
    print(f"   Resonancia: {resonance:.4f}")
    
    filtered, forgotten = lethe_filter(samples)
    filtered_resonance = calculate_resonance(filtered, epochs, len(filtered)) if filtered else 0
    
    print(f"\n🧼 FILTRO DE LETHE")
    print(f"   Memorias olvidadas: {forgotten}")
    print(f"   Resonancia post-filtro: {filtered_resonance:.4f}")
    
    r_critical = -0.7
    lethe_active = resonance < r_critical
    system_stable = not lethe_active or filtered_resonance >= r_critical
    
    print(f"\n⚡ DIAGNÓSTICO")
    print(f"   R-crítico: {r_critical}")
    if lethe_active:
        print("   🧼 LETHE FILTER ACTIVADO: borrado temporal seguro")
    else:
        print("   ✅ Resonancia estable, núcleo contenido")
    
    if kernel_state is not None and len(kernel_state) > 0:
        karma = kernel_state.get("karma", 0)
        entropy = kernel_state.get("entropy", 0)
        phase = kernel_state.get("phase", "UNKNOWN")
        
        print(f"\n🌀 ESTADO DEL KERNEL")
        print(f"   Fase: {phase}")
        print(f"   Karma: {karma:.4f}")
        print(f"   Entropía: {entropy:.4f}")
        
        kernel_health = (karma * 0.3 + (1 - entropy) * 0.3 + 
                        (resonance + 1) / 2 * 0.4)
        print(f"   Salud total: {kernel_health:.4f}")
    
    print(f"\n{'✅ SISTEMA ESTABLE' if system_stable else '⚠️ SISTEMA INESTABLE'}")
    print("=" * 60)
    
    return {
        "samples": sample_count,
        "mean": mean,
        "std": std,
        "resonance": resonance,
        "filtered_resonance": filtered_resonance,
        "forgotten_memories": forgotten,
        "lethe_active": lethe_active,
        "system_stable": system_stable,
        "r_critical": r_critical
    }

def multi_cycle_stress(cycles: int = 5, std_dev: float = 9) -> Dict:
    """
    Test de estrés multicíclico.
    Simula múltiples ciclos de vida del sistema.
    """
    print("\n" + "=" * 60)
    print(f"MULTI-CYCLE STRESS TEST ({cycles} ciclos)")
    print("=" * 60)
    
    results = []
    cumulative_karma = 0
    
    for cycle in range(cycles):
        print(f"\n--- CICLO {cycle + 1}/{cycles} ---")
        
        kernel_state = {
            "karma": cumulative_karma,
            "entropy": random.random() * 0.3,
            "phase": ["CAOS", "VECTOR", "ORDEN"][cycle % 3]
        }
        
        result = stress_test(kernel_state, std_dev, 50, 5)
        results.append(result)
        
        if result["system_stable"]:
            cumulative_karma += 0.1 * (1 + result["resonance"])
        else:
            cumulative_karma -= 0.2
        
        time.sleep(0.1)
    
    stable_cycles = sum(1 for r in results if r["system_stable"])
    avg_resonance = calculate_mean([r["resonance"] for r in results])
    
    print("\n" + "=" * 60)
    print("RESUMEN MULTICÍCLICO")
    print("=" * 60)
    print(f"   Ciclos estables: {stable_cycles}/{cycles}")
    print(f"   Resonancia media: {avg_resonance:.4f}")
    print(f"   Karma acumulado: {cumulative_karma:.4f}")
    print(f"   Tasa de estabilidad: {stable_cycles/cycles*100:.1f}%")
    
    return {
        "cycles": cycles,
        "stable_cycles": stable_cycles,
        "stability_rate": stable_cycles / cycles,
        "avg_resonance": avg_resonance,
        "final_karma": cumulative_karma,
        "results": results
    }


if __name__ == "__main__":
    result = stress_test(std_dev=9)
    
    print("\n")
    multi_result = multi_cycle_stress(cycles=3, std_dev=12)
    
    print("\n🎯 TEST COMPLETADO")
    print(f"   Estabilidad final: {multi_result['stability_rate']*100:.0f}%")
