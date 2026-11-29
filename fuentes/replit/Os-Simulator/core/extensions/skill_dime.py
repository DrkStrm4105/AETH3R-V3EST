"""
GENESIS AUTO-GENERATED SKILL
Name: dime
Description: dime algo
Created: 2026-01-22 03:30:04
"""

SKILL_NAME = "dime"
SKILL_DESCRIPTION = """dime algo"""
SKILL_AUTHOR = "genesis"
SKILL_CREATED = "2026-01-22 03:30:04"

def execute(args, kernel):
    """
    Responds with a short phrase or fact based on kernel's current state.
    
    Args:
        args: List of command arguments (strings)
        kernel: Kernel agent with properties like health_counter, stress, resonance, etc.
    
    Returns:
        String response to show in terminal
    """
    try:
        phrases = [
            "El sistema está estable.",
            "Nivel de estrés actual: {:.1f}".format(kernel.stress),
            "Resonancia Bio: {:.1f}, Social: {:.1f}, Tech: {:.1f}, Cosmic: {:.1f}".format(
                kernel.resonance.get('Bio',0),
                kernel.resonance.get('Social',0),
                kernel.resonance.get('Tech',0),
                kernel.resonance.get('Cosmic',0)
            ),
            "Contador de salud: {}".format(kernel.health_counter),
            "Recuerda cuidar la armonía del sistema."
        ]
        import random
        response = random.choice(phrases)
    except Exception as e:
        response = f"Error ejecutando 'dime': {e}"
    return response

def register(kernel):
    """Register this command with the kernel."""
    kernel.register_command('dime', execute)