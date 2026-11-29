"""
GENESIS AUTO-GENERATED SKILL
Name: haz
Description: Haz un skill que liste todos los procesos activos
Created: 2026-02-02 00:03:19
"""

SKILL_NAME = "haz"
SKILL_DESCRIPTION = """Haz un skill que liste todos los procesos activos"""
SKILL_AUTHOR = "genesis"
SKILL_CREATED = "2026-02-02 00:03:19"

"""
LISTAR_PROCESOS - Lista todos los procesos activos en el kernel

Poder: DETERMINISTA (Instrumento Puro)
Creado por: Poder Probabilístico (Genesis)
"""

def execute(args, kernel):
    """
    Lista los procesos activos retornando sus claves y nombres si existen.
    """
    try:
        procesos = getattr(kernel, 'processes', {})
        if not procesos:
            return "[HAZ] No hay procesos activos."
        lista = []
        for pid, pdata in procesos.items():
            nombre = pdata.get('name', 'sin_nombre') if isinstance(pdata, dict) else 'sin_nombre'
            lista.append(f"{pid}: {nombre}")
        reporte = "\n".join(lista)
        return f"[HAZ] Procesos activos:\n{reporte}"
    except Exception as e:
        return f"[HAZ] Error al listar procesos: {e}"

def register(kernel):
    """Register this command with the kernel."""
    kernel.register_command('haz', execute)