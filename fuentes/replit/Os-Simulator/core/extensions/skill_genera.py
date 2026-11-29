"""
GENESIS AUTO-GENERATED SKILL
Name: genera
Description: genera
Created: 2026-01-31 16:30:12
"""

SKILL_NAME = "genera"
SKILL_DESCRIPTION = """genera"""
SKILL_AUTHOR = "genesis"
SKILL_CREATED = "2026-01-31 16:30:12"

"""
genera - Genera procesos creativos en el kernel para aumentar resonancia y prosperidad

Poder: DETERMINISTA (Instrumento Puro)
Creado por: Poder Probabilístico (Genesis)
"""

def execute(args, kernel):
    """
    Genera procesos creativos que incrementan la resonancia y la prosperidad del sistema.
    Intenta crear tantos procesos de arte/música como se indique en args[0] (default 1).
    Reporta el número creado y los cambios en resonancia.
    """
    created = 0
    bio_before = kernel.resonance.get('Bio', 0)
    social_before = kernel.resonance.get('Social', 0)
    tech_before = kernel.resonance.get('Tech', 0)
    cosmic_before = kernel.resonance.get('Cosmic', 0)
    try:
        count = 1
        if args and args[0].isdigit():
            count = max(1, int(args[0]))
        for _ in range(count):
            if kernel.prosperity.inject_creativity():
                created += 1
            else:
                break
        bio_after = kernel.resonance.get('Bio', 0)
        social_after = kernel.resonance.get('Social', 0)
        tech_after = kernel.resonance.get('Tech', 0)
        cosmic_after = kernel.resonance.get('Cosmic', 0)
        report = (
            f"[genera] Procesos creados: {created}. "
            f"Resonancia ΔBio:{bio_after - bio_before:+.1f} "
            f"ΔSocial:{social_after - social_before:+.1f} "
            f"ΔTech:{tech_after - tech_before:+.1f} "
            f"ΔCosmic:{cosmic_after - cosmic_before:+.1f}."
        )
    except Exception as e:
        report = f"[genera] ERROR: {str(e)}"
    return report

def register(kernel):
    """Register this command with the kernel."""
    kernel.register_command('genera', execute)