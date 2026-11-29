"""
GENESIS AUTO-GENERATED SKILL
Name: that
Description: ping command that returns pong
Created: 2026-01-25 19:02:09
"""

SKILL_NAME = "that"
SKILL_DESCRIPTION = """ping command that returns pong"""
SKILL_AUTHOR = "genesis"
SKILL_CREATED = "2026-01-25 19:02:09"

"""
that - Simple ping-pong command

Poder: DETERMINISTA (Instrumento Puro)
Creado por: Poder Probabilístico (Genesis)
"""

def execute(args, kernel):
    """
    Responds with 'pong' to simulate a ping command.
    """
    try:
        return "pong"
    except Exception as e:
        return f"Error executing 'that': {str(e)}"

def register(kernel):
    """Register this command with the kernel."""
    kernel.register_command('that', execute)