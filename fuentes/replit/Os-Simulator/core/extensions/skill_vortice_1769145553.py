"""
GENESIS AUTO-GENERATED SKILL
Name: vortice_1769145553
Description: Skill ingested via Vórtice
Created: 2026-01-23 05:19:13
"""

SKILL_NAME = "vortice_1769145553"
SKILL_DESCRIPTION = """Skill ingested via Vórtice"""
SKILL_AUTHOR = "genesis"
SKILL_CREATED = "2026-01-23 05:19:13"

def execute(args, kernel):
    if not hasattr(kernel, 'aeth3r'):
        return "❌ Error: Motor Æth3R no detectado."

    # 1. Obtener Datos Crudos
    h = int(getattr(kernel, 'health', 1)) 
    e = int(getattr(kernel, 'entropy', 0))
    
    # 2. TRANSDUCCIÓN SEMÁNTICA (La corrección clave)
    # Convertimos números en vectores de símbolos
    # '@' es el núcleo de la conciencia
    tokens = ["@"]
    
    # Añadimos Luz ('+') por cada punto de salud (tope visual 20 para no saturar)
    # Pero el cálculo matemático usará todos los símbolos si quisieras.
    # Aquí normalizamos un poco: 1 simbolo por unidad.
    tokens.extend(["+"] * h)
    
    # Añadimos Caos ('*') por cada punto de entropía
    tokens.extend(["*"] * e)
    
    # 3. Cálculo de Resonancia Real
    try:
        # Ahora el vector será algo como ['@', '+', '*', '*', '*', ...]
        R, vals = kernel.aeth3r['calc'](tokens)
    except Exception as err:
        return f"⚠️ Error: {err}"

    # 4. Interpretación Visual
    state_msg = "⚖️ EQUILIBRIO"
    color_code = "97" # Blanco
    
    # Ajustamos umbrales
    if R > 0.1:
        state_msg = "✨ ALMA RADIANTE"
        color_code = "95" # Violeta (Luz)
    elif R < -0.1:
        state_msg = "🌑 ALMA SOMBRÍA"
        color_code = "96" # Cian (Frio/Sombra)
        
    bar_len = int(abs(R) * 20)
    bar = "█" * bar_len
    
    return f"""
    🔮 ESTADO VITAL (TRANSDUCCIÓN ACTIVA)
    -------------------------------------
    Salud: {h} (+) | Entropía: {e} (*)
    Vector Semántico: {tokens[:5]}... ({len(tokens)} símbolos)
    Resonancia Neta: {R:.4f}
    
    \033[{color_code}m{state_msg}: [{bar:<20}]\033[0m
    """

def register(kernel):
    kernel.register_command('alma', execute)