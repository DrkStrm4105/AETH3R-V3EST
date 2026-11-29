"""
GENESIS AUTO-GENERATED SKILL
Name: limpieza
Description: crea un comando 'limpieza' que identifique procesos que no estén haciendo nada (state='idle') y que tengan más de 100 ticks de vida. elimínalos para liberar recursos.
Created: 2026-01-22 11:59:04
"""

SKILL_NAME = "limpieza"
SKILL_DESCRIPTION = """crea un comando 'limpieza' que identifique procesos que no estén haciendo nada (state='idle') y que tengan más de 100 ticks de vida. elimínalos para liberar recursos."""
SKILL_AUTHOR = "genesis"
SKILL_CREATED = "2026-01-22 11:59:04"

def execute(args, kernel):
    """
    Identifies and kills processes that are idle and have more than 100 ticks of life to free resources.
    
    Args:
        args: List of command arguments (strings)
        kernel: Kernel agent with properties like processes
    
    Returns:
        String response listing removed process IDs or indicating none found
    """
    removed = []
    try:
        for pid, proc in list(kernel.processes.items()):
            if proc.get('state') == 'idle' and proc.get('ticks', 0) > 100:
                kernel.kill_process(pid)
                removed.append(pid)
    except Exception as e:
        return f"Error during limpieza: {e}"
    if removed:
        return f"Removed idle processes with >100 ticks: {', '.join(map(str, removed))}"
    else:
        return "No idle processes with >100 ticks found."

def register(kernel):
    """Register this command with the kernel."""
    kernel.register_command('limpieza', execute)