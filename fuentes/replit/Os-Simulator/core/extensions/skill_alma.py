"""
GENESIS AUTO-GENERATED SKILL
Name: alma
Description: borra y recrea el comando 'alma' con esta lógica exacta en python: 1. obtén 'h = kernel.health' y 'e = kernel.entropy'. 2. crea una lista explícita: 'tokens = [str(h), str(e)]'. (esto es vital para evitar el error 'int not iterable'). 3. llama a 'r, vals = kernel.aeth3r['calc'](tokens)'. 4. si r > 0 imprime '✨ alma radiante'. si r < 0 imprime '🌑 alma sombría'. 5. muestra la barra violeta. ejecuta.
Created: 2026-01-23 05:09:23
"""

SKILL_NAME = "alma"
SKILL_DESCRIPTION = """borra y recrea el comando 'alma' con esta lógica exacta en python: 1. obtén 'h = kernel.health' y 'e = kernel.entropy'. 2. crea una lista explícita: 'tokens = [str(h), str(e)]'. (esto es vital para evitar el error 'int not iterable'). 3. llama a 'r, vals = kernel.aeth3r['calc'](tokens)'. 4. si r > 0 imprime '✨ alma radiante'. si r < 0 imprime '🌑 alma sombría'. 5. muestra la barra violeta. ejecuta."""
SKILL_AUTHOR = "genesis"
SKILL_CREATED = "2026-01-23 05:09:23"

"""
alma - Evalúa el estado del alma basándose en health y entropy

Poder: DETERMINISTA (Instrumento Puro)
Creado por: Poder Probabilístico (Genesis)
"""

def execute(args, kernel):
    """
    Ejecuta la lógica de alma:
    1. Obtiene health y entropy.
    2. Forma tokens explícitos.
    3. Ejecuta kernel.aeth3r['calc'] con tokens.
    4. Reporta alma radiante o sombría según resultado.
    5. Muestra barra violeta.
    """
    try:
        h = getattr(kernel, 'health', None)
        e = getattr(kernel, 'entropy', None)
        if h is None or e is None:
            return "Error: kernel no tiene health o entropy definidos."
        tokens = [str(h), str(e)]
        calc = kernel.aeth3r.get('calc') if hasattr(kernel, 'aeth3r') else None
        if not callable(calc):
            return "Error: kernel.aeth3r['calc'] no disponible."
        r, vals = calc(tokens)
        if r > 0:
            alma_status = "✨ alma radiante"
        elif r < 0:
            alma_status = "🌑 alma sombría"
        else:
            alma_status = "⚪ alma neutra"
        # Mostrar barra violeta (simulada aquí como texto)
        barra_violeta = "[========== VIOLETA =========]"
        return f"{alma_status}\n{barra_violeta}"
    except Exception as ex:
        return f"Error en alma: {ex}"

def register(kernel):
    """Register this command with the kernel."""
    kernel.register_command('alma', execute)