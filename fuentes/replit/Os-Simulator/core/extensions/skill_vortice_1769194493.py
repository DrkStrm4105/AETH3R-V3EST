"""
GENESIS AUTO-GENERATED SKILL
Name: vortice_1769194493
Description: Skill ingested via Vórtice
Created: 2026-01-23 18:54:53
"""

SKILL_NAME = "vortice_1769194493"
SKILL_DESCRIPTION = """Skill ingested via Vórtice"""
SKILL_AUTHOR = "genesis"
SKILL_CREATED = "2026-01-23 18:54:53"

def execute(args, kernel):
    # Wrapper para usar el nuevo motor v1.5
    if not hasattr(kernel, 'aeth3r') or not hasattr(kernel.aeth3r, 'process_aeth3r_message'):
        return "⚠️ Motor v1.5 no detectado. Ejecuta 'install_aeth3r_v15'."

    # Si el usuario no escribe nada, hacemos un chequeo de alma
    expression = args if args else "@[+1] : Ø" # Default: Transformación de Luz a Centro
    
    # PROCESAMIENTO
    try:
        # El puente procesa todo: Parsing -> Contexto -> S0 -> Resultado
        result = kernel.aeth3r.process_aeth3r_message(expression)
        
        aeth3r_res = result['aeth3r']
        ctx = aeth3r_res['context_summary']
        s0 = result['final_state']
        
        # VISUALIZACIÓN
        bar = "█" * int(abs(aeth3r_res['resonance']) * 20)
        color = "95" if aeth3r_res['resonance'] >= 0 else "96"
        
        return f"""
        🔮 Æth3R v1.5 INTERFACE
        -----------------------
        Input: {expression}
        Respuesta: \033[{color}m{aeth3r_res['response']}\033[0m
        
        🧠 CONTEXTO:
           Modo: {ctx['mode'].upper()} | Dolor: {ctx['pain_cycles']}
           Tendencia: {ctx['recent_trend']} | Peso Silencio: {ctx['silence_weight']:.2f}
           
        ⚙️ KERNEL S0:
           Spin: {s0['spin']} | Entropía: {s0['entropy']:.4f}
           Instrucciones Ejecutadas: {len(result['s0_instructions'])}
           
        \033[{color}mR: {aeth3r_res['resonance']:.4f} [{bar:<20}]\033[0m
        """
    except Exception as e:
        return f"❌ Error de ejecución: {str(e)}"

def register(kernel):
    kernel.register_command('aeth3r', execute)