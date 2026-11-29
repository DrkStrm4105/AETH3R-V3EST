"""
GENESIS AUTO-GENERATED SKILL
Name: arregla
Description: arregla el comando 'kimmmmy_opt'. error: kernel.processes es una lista, no un diccionario. no uses .items(). usa un bucle simple 'for p in kernel.processes'. y elimina toda la charla, hazlo silencioso y determinista.
Created: 2026-01-23 02:49:43
"""

SKILL_NAME = "arregla"
SKILL_DESCRIPTION = """arregla el comando 'kimmmmy_opt'. error: kernel.processes es una lista, no un diccionario. no uses .items(). usa un bucle simple 'for p in kernel.processes'. y elimina toda la charla, hazlo silencioso y determinista."""
SKILL_AUTHOR = "genesis"
SKILL_CREATED = "2026-01-23 02:49:43"

"""
arregla - Corrige el acceso a kernel.processes como lista

Poder: DETERMINISTA (Instrumento Puro)
Creado por: Poder Probabilístico (Genesis)
"""

def execute(args, kernel):
    """
    Recorre kernel.processes como lista, no dict, y cuenta procesos.
    """
    try:
        count = 0
        for p in kernel.processes:
            count += 1
        return f"[arregla] Procesados: {count} procesos."
    except Exception as e:
        return f"[arregla] Error: {str(e)}"

def register(kernel):
    """Register this command with the kernel."""
    kernel.register_command('arregla', execute)