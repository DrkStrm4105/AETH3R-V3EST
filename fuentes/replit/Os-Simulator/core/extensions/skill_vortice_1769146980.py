"""
GENESIS AUTO-GENERATED SKILL
Name: vortice_1769146980
Description: Skill ingested via Vórtice
Created: 2026-01-23 05:43:00
"""

SKILL_NAME = "vortice_1769146980"
SKILL_DESCRIPTION = """Skill ingested via Vórtice"""
SKILL_AUTHOR = "genesis"
SKILL_CREATED = "2026-01-23 05:43:00"

def execute(args, kernel):
    # --- DIAGNÓSTICO PROFUNDO (MRI) ---
    output = []
    output.append("🩺 KERNEL MRI SCAN START")
    output.append("-----------------------")
    
    # 1. ESCANEO TOTAL (Sin censura)
    # Listamos TODO lo que hay en el kernel y su valor actual
    for attr in dir(kernel):
        if not attr.startswith('_') and not callable(getattr(kernel, attr)):
            val = getattr(kernel, attr)
            # Solo nos interesan cosas que no sean None o vacías
            # O que sean números sospechosos
            value_preview = str(val)
            if len(value_preview) > 50: value_preview = value_preview[:50] + "..."
            
            # Marcamos en ROJO si es una lista grande o el número 85
            prefix = "  "
            if isinstance(val, int) and val > 10: prefix = "🔥"
            if isinstance(val, list) and len(val) > 0: prefix = "📦"
            if attr == 'base_mode': prefix = "⚠️"
            
            output.append(f"{prefix} {attr} = {value_preview} (Type: {type(val).__name__})")

    output.append("-----------------------")
    return "\n".join(output)

def register(kernel):
    kernel.register_command('mri', execute)