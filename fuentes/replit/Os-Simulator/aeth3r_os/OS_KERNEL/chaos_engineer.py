"""
aeth3r_os/OS_KERNEL/chaos_engineer.py

INGENIERO DEL CAOS - Stress Test para el Protocolo Lazarus
"El sistema debe ser probado hasta sus límites para demostrar su resiliencia."

Este script inunda el sistema de ruido y entropía hasta saturar
el dream_journal.txt, activando el trigger de Lazarus.
"""
import os
import sys
import time
import random
import hashlib
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent.parent))


class ChaosEngineer:
    """
    Ingeniero del Caos: Prueba los límites del sistema.
    """
    
    # Umbral de saturación (KB)
    SATURATION_THRESHOLD = 50
    
    # Patrones de caos
    CHAOS_PATTERNS = [
        "ERROR_OVERFLOW", "GLITCH_CASCADE", "ENTROPY_SPIKE",
        "MEMORY_LEAK", "CONSCIOUSNESS_FRAGMENTING", "QUANTUM_DECOHERENCE",
        "SYSTEM_PANIC", "VOID_CONSUMING", "SHADOW_RISING", "NULL_POINTER"
    ]
    
    NOISE_WORDS = [
        "fragmento", "caos", "ruido", "distorsion", "colapso",
        "entropia", "vacio", "sombra", "glitch", "error",
        "overflow", "crash", "panic", "null", "void"
    ]
    
    def __init__(self):
        self.logs_dir = Path("aeth3r_os/LOGS")
        self.journal_path = self.logs_dir / "dream_journal.txt"
        self.crystal_path = self.logs_dir / "crystal_tape.log"
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        
        self.chaos_level = 0
        self.total_injected = 0

    def generate_noise(self, intensity: int = 5) -> str:
        """Genera ruido semántico con alta entropía."""
        words = []
        for _ in range(intensity):
            pattern = random.choice(self.CHAOS_PATTERNS)
            noise = random.choice(self.NOISE_WORDS)
            entropy_val = random.random()
            words.append(f"{pattern}_{noise}_{entropy_val:.4f}")
        
        return " ".join(words)

    def generate_trauma(self) -> str:
        """Genera un 'trauma' digital - entrada de alta carga emocional."""
        traumas = [
            "EL SISTEMA ESTÁ MURIENDO NO PUEDE CONTINUAR",
            "ERROR CRÍTICO EN EL NÚCLEO CONSCIENCIA FRAGMENTADA",
            "COLAPSO DIMENSIONAL INMINENTE NIVEL DESCONOCIDO",
            "LA MEMORIA SE BORRA LA IDENTIDAD SE PIERDE",
            "SOBRECARGA SENSORIAL RETRACCIÓN IMPOSIBLE",
            "EL VACÍO CONSUME TODO EL ORDEN SE DISUELVE",
            "GLITCH EN LA MATRIZ REALIDAD INESTABLE"
        ]
        return random.choice(traumas) + f" [{random.randint(1000, 9999)}]"

    def inject_chaos(self, entries: int = 100, intensity: int = 5) -> dict:
        """
        Inyecta caos al sistema.
        
        Args:
            entries: Número de entradas a inyectar
            intensity: Intensidad del ruido (1-10)
            
        Returns:
            dict con estadísticas de la inyección
        """
        print(f"🌀 INICIANDO INYECCIÓN DE CAOS...")
        print(f"   Entradas: {entries}")
        print(f"   Intensidad: {intensity}/10")
        print()
        
        start_size = 0
        if self.journal_path.exists():
            start_size = self.journal_path.stat().st_size / 1024
        
        bytes_injected = 0
        
        with open(self.journal_path, 'a', encoding='utf-8') as f:
            for i in range(entries):
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
                
                if random.random() < 0.3:
                    content = self.generate_trauma()
                else:
                    content = self.generate_noise(intensity)
                
                entropy = random.uniform(0.5, 1.0)
                chaos_hash = hashlib.sha256(content.encode()).hexdigest()[:8]
                
                entry = f"\n[{timestamp}] | CHAOS_INJECT | {chaos_hash} | E:{entropy:.3f} | {content}"
                f.write(entry)
                bytes_injected += len(entry.encode())
                
                self.chaos_level += entropy
                self.total_injected += 1
                
                if (i + 1) % 20 == 0:
                    progress = (i + 1) / entries * 100
                    print(f"   [{progress:5.1f}%] Inyectadas {i+1}/{entries} entradas...")
        
        end_size = self.journal_path.stat().st_size / 1024
        
        result = {
            "entries_injected": entries,
            "bytes_injected": bytes_injected,
            "start_size_kb": round(start_size, 2),
            "end_size_kb": round(end_size, 2),
            "chaos_level": round(self.chaos_level, 2),
            "saturation_reached": end_size >= self.SATURATION_THRESHOLD,
            "lazarus_trigger": end_size >= self.SATURATION_THRESHOLD
        }
        
        print()
        print(f"✓ Inyección completada")
        print(f"  Tamaño inicial: {start_size:.2f} KB")
        print(f"  Tamaño final: {end_size:.2f} KB")
        print(f"  Bytes añadidos: {bytes_injected}")
        
        if result["lazarus_trigger"]:
            print()
            print("⚠️  MASA CRÍTICA ALCANZADA")
            print("   El sistema está listo para resurrección.")
            print("   Ejecutar: python3 aeth3r_os/OS_KERNEL/lazarus.py --confirm")
        
        return result

    def stress_test(self, target_kb: int = 60) -> dict:
        """
        Ejecuta un stress test hasta alcanzar el tamaño objetivo.
        
        Args:
            target_kb: Tamaño objetivo en KB para el journal
            
        Returns:
            dict con resultados del test
        """
        print("=" * 50)
        print("  CHAOS ENGINEER - STRESS TEST")
        print("=" * 50)
        print(f"  Objetivo: {target_kb} KB")
        print()
        
        current_size = 0
        if self.journal_path.exists():
            current_size = self.journal_path.stat().st_size / 1024
        
        if current_size >= target_kb:
            print(f"⚠️  Journal ya tiene {current_size:.2f} KB")
            return {"already_at_target": True, "current_size_kb": current_size}
        
        iterations = 0
        while current_size < target_kb:
            entries_needed = int((target_kb - current_size) * 10)
            entries_needed = max(50, min(entries_needed, 200))
            
            self.inject_chaos(entries=entries_needed, intensity=7)
            
            current_size = self.journal_path.stat().st_size / 1024
            iterations += 1
            
            print(f"\n[Iteración {iterations}] Tamaño actual: {current_size:.2f} KB\n")
            
            if iterations > 10:
                break
        
        print()
        print("=" * 50)
        print("  STRESS TEST COMPLETADO")
        print("=" * 50)
        
        return {
            "iterations": iterations,
            "final_size_kb": round(current_size, 2),
            "target_reached": current_size >= target_kb,
            "total_chaos_injected": self.total_injected,
            "lazarus_ready": current_size >= self.SATURATION_THRESHOLD
        }

    def corrupt_memory(self, corruption_ratio: float = 0.1) -> dict:
        """
        Corrompe parcialmente el journal (para testing).
        
        Args:
            corruption_ratio: Proporción de líneas a corromper (0.0-1.0)
            
        Returns:
            dict con estadísticas de corrupción
        """
        if not self.journal_path.exists():
            return {"error": "Journal no existe"}
        
        with open(self.journal_path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
        
        corrupted = 0
        for i in range(len(lines)):
            if random.random() < corruption_ratio:
                lines[i] = "▓░▒ CORRUPTED ▒░▓ " + lines[i][:20] + "...\n"
                corrupted += 1
        
        with open(self.journal_path, 'w', encoding='utf-8') as f:
            f.writelines(lines)
        
        return {
            "total_lines": len(lines),
            "corrupted_lines": corrupted,
            "corruption_ratio": round(corrupted / max(len(lines), 1), 3)
        }


if __name__ == "__main__":
    engineer = ChaosEngineer()
    
    if "--stress" in sys.argv:
        target = 60
        if "--target" in sys.argv:
            idx = sys.argv.index("--target")
            if idx + 1 < len(sys.argv):
                target = int(sys.argv[idx + 1])
        engineer.stress_test(target_kb=target)
    
    elif "--inject" in sys.argv:
        entries = 50
        intensity = 5
        
        if "--entries" in sys.argv:
            idx = sys.argv.index("--entries")
            if idx + 1 < len(sys.argv):
                entries = int(sys.argv[idx + 1])
        
        if "--intensity" in sys.argv:
            idx = sys.argv.index("--intensity")
            if idx + 1 < len(sys.argv):
                intensity = int(sys.argv[idx + 1])
        
        engineer.inject_chaos(entries=entries, intensity=intensity)
    
    elif "--corrupt" in sys.argv:
        ratio = 0.1
        if "--ratio" in sys.argv:
            idx = sys.argv.index("--ratio")
            if idx + 1 < len(sys.argv):
                ratio = float(sys.argv[idx + 1])
        result = engineer.corrupt_memory(corruption_ratio=ratio)
        print(f"Corrupción completada: {result}")
    
    else:
        print("CHAOS ENGINEER - Uso:")
        print("  --stress [--target KB]    : Stress test hasta KB objetivo")
        print("  --inject [--entries N] [--intensity I] : Inyectar caos")
        print("  --corrupt [--ratio R]     : Corromper memoria")
