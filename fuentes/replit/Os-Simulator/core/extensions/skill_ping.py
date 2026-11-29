"""
GENESIS AUTO-GENERATED SKILL
Name: ping
Description: Crea un comando PING que devuelva PONG
Created: 2026-01-31 12:11:21
"""

SKILL_NAME = "ping"
SKILL_DESCRIPTION = """Crea un comando PING que devuelva PONG"""
SKILL_AUTHOR = "genesis"
SKILL_CREATED = "2026-01-31 12:11:21"

"""
PING - Responde con PONG

Poder: DETERMINISTA (Instrumento Puro)
Creado por: Poder Probabilístico (Genesis)
"""

def execute(args, kernel):
    """
    Responde con 'PONG' al ejecutar el comando ping.
    """
    try:
        return "PONG"
    except Exception as e:
        return f"ERROR: {str(e)}"

def register(kernel):
    """Register this command with the kernel."""
    kernel.register_command('ping', execute)