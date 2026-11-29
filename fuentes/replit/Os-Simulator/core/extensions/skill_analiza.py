"""
GENESIS AUTO-GENERATED SKILL
Name: analiza
Description: analiza
Created: 2026-01-25 21:36:14
"""

SKILL_NAME = "analiza"
SKILL_DESCRIPTION = """analiza"""
SKILL_AUTHOR = "genesis"
SKILL_CREATED = "2026-01-25 21:36:14"

"""
analiza - Analiza el estado actual del kernel y reporta estadísticas clave

Poder: DETERMINISTA (Instrumento Puro)
Creado por: Poder Probabilístico (Genesis)
"""

def execute(args, kernel):
    """
    Recolecta y analiza datos del kernel:
    - Cuenta procesos activos
    - Calcula proporción de memoria libre vs ocupada
    - Promedia valores de resonancia (Bio, Social, Tech, Cosmic)
    - Reporta stress y salud del sistema
    """
    try:
        proc_count = len(getattr(kernel, 'processes', {}))
        memory = getattr(kernel, 'memory_map', [])
        total_mem = len(memory)
        free_mem = memory.count(0)
        orden_mem = memory.count(1)
        sombra_mem = memory.count(-1)
        if total_mem > 0:
            free_ratio = free_mem / total_mem * 100
            orden_ratio = orden_mem / total_mem * 100
            sombra_ratio = sombra_mem / total_mem * 100
        else:
            free_ratio = orden_ratio = sombra_ratio = 0.0
        resonance = getattr(kernel, 'resonance', {})
        bio = resonance.get('Bio', 0)
        social = resonance.get('Social', 0)
        tech = resonance.get('Tech', 0)
        cosmic = resonance.get('Cosmic', 0)
        resonance_avg = (bio + social + tech + cosmic) / 4 if resonance else 0
        stress = getattr(kernel, 'stress', 0.0)
        health = getattr(kernel, 'health_counter', 0)

        report = (
            f"[analiza] Procesos activos: {proc_count} | "
            f"Memoria total: {total_mem} bloques | "
            f"Liberada: {free_mem} ({free_ratio:.1f}%) | "
            f"Orden: {orden_mem} ({orden_ratio:.1f}%) | "
            f"Sombra: {sombra_mem} ({sombra_ratio:.1f}%) | "
            f"Resonancia promedio: {resonance_avg:.1f} (Bio:{bio} Social:{social} Tech:{tech} Cosmic:{cosmic}) | "
            f"Stress: {stress:.1f}/100 | Salud: {health}/100"
        )
        return report
    except Exception as e:
        return f"[analiza] Error en análisis: {str(e)}"

def register(kernel):
    """Register this command with the kernel."""
    kernel.register_command('analiza', execute)