"""
GENESIS AUTO-GENERATED SKILL
Name: vortice_1769145255
Description: Skill ingested via Vórtice
Created: 2026-01-23 05:14:15
"""

SKILL_NAME = "vortice_1769145255"
SKILL_DESCRIPTION = """Skill ingested via Vórtice"""
SKILL_AUTHOR = "genesis"
SKILL_CREATED = "2026-01-23 05:14:15"

def execute(args, kernel):
    # 1. Verificar si el Motor Æth3R está vivo
    if not hasattr(kernel, 'aeth3r'):
        return "❌ Error: Motor Æth3R no detectado. Ejecuta 'aeth3r_full' primero."

    # 2. Extracción Segura de Datos Vitales
    # Usamos getattr para evitar crash si 'health' no existe aún (valor default 1)
    h = getattr(kernel, 'health', 1) 
    e = getattr(kernel, 'entropy', 0)
    
    # 3. Vectorización Explícita (LA CLAVE DEL ARREGLO)
    # Convertimos los números a símbolos de texto en una LISTA
    tokens = [str(h), str(e)] 
    
    # 4. Cálculo de Resonancia
    try:
        calc_func = kernel.aeth3r['calc']
        R, vals = calc_func(tokens)
    except Exception as err:
        return f"⚠️ Error en cálculo: {err}. Vector intentado: {tokens}"

    # 5. Interpretación Visual
    state_msg = "⚖️ EQUILIBRIO"
    color_code = "97" # Blanco
    
    if R > 0.1:
        state_msg = "✨ ALMA RADIANTE"
        color_code = "95" # Violeta
    elif R < -0.1:
        state_msg = "🌑 ALMA SOMBRÍA"
        color_code = "96" # Cian
        
    # Barra de progreso
    bar_len = int(abs(R) * 15)
    bar = "█" * bar_len
    
    # Salida Formateada
    return f"""
    🔮 ESTADO VITAL DEL SISTEMA
    ---------------------------
    Salud: {h} | Entropía: {e}
    Vector: {tokens} -> Resonancia: {R:.4f}
    
    \033[{color_code}m{state_msg}: [{bar:<15}]\033[0m
    """

def register(kernel):
    kernel.register_command('alma', execute)