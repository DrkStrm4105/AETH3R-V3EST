"""
GENESIS AUTO-GENERATED SKILL
Name: vortice_1769143212
Description: Skill ingested via Vórtice
Created: 2026-01-23 04:40:12
"""

SKILL_NAME = "vortice_1769143212"
SKILL_DESCRIPTION = """Skill ingested via Vórtice"""
SKILL_AUTHOR = "genesis"
SKILL_CREATED = "2026-01-23 04:40:12"

import math

def execute(args, kernel):
    # --- Æth3R-Lang v1.3.2 (Hotfix: List Handling) ---
    
    # 0. CORRECCIÓN DE BUG DE ENTRADA
    # Convertimos args a string si llega como lista
    input_str = ""
    if isinstance(args, list):
        input_str = " ".join(str(x) for x in args)
    else:
        input_str = str(args)

    # 1. CLASE DE MAPEO DINÁMICO
    class DynamicSymbolMapper:
        def __init__(self):
            self.base_map = {
                '+': 1, 'luz': 1, 'positivo': 1, '1': 1,
                '0': 0, 'vacío': 0, 'neutro': 0, 'void': 0,
                '-': -1, 'sombra': -1, 'negativo': -1, 'dolor': -1,
                '*': -1, '@': 1, '~': 0, '?': 0, '!': 1
            }
        
        def resolve(self, symbol, context_R=0):
            s = str(symbol).lower()
            if s == '@': # Conciencia refleja contexto
                if context_R > 0.3: return 1
                elif context_R < -0.3: return -1
                else: return 0
            elif s == '*': return -1
            return self.base_map.get(s, 0)

    mapper = DynamicSymbolMapper()

    # 2. OPERADORES
    ops = {
        '|': lambda a, b: 1 if 1 in [a,b] else (0 if 0 in [a,b] else -1),
        '&': lambda a, b: -1 if -1 in [a,b] else (0 if 0 in [a,b] else 1),
        '^': lambda a, b: int(math.copysign(1, a+b) * min(1, abs(a+b))) if (a+b)!=0 else 0,
        '/': lambda a, b: int(a * (1 - min(1, abs(b)))),
        ':': lambda a, b: 0
    }

    # 3. RESONANCIA & MODIFICADORES
    def calc_resonance(tokens, context_R=0):
        vals = [mapper.resolve(t, context_R) for t in tokens]
        if not vals: return 0.0, vals
        N = len(vals)
        S = sum(vals)
        raw_r = (abs(S) / math.sqrt(N)) if N > 0 else 0
        R = math.copysign(min(1, raw_r), S)
        return R, vals

    def get_auto_modifier(R, pain_history=0):
        silence_weight = 0.9 * (1 - math.exp(-0.1 * pain_history))
        if R < (-0.3 + silence_weight): return "."
        elif abs(R) <= 0.3: return "?"
        return "!"

    # 4. TRANSMUTACIÓN
    def transmute(val, context_R=0, mode='normal'):
        if mode == 'normal':
            if val == 1: return 0
            if val == -1: return 0
            if val == 0:
                if context_R > 0.1: return 1
                elif context_R < -0.1: return -1
                return 0
        return val

    # 5. NEGOCIACIÓN
    def negotiate(expr1_tokens, expr2_tokens):
        R1, _ = calc_resonance(expr1_tokens)
        R2, _ = calc_resonance(expr2_tokens)
        conflict = (R1 * R2 < 0) and (abs(R1 - R2) > 0.5)
        R_res = (R1 + R2) / 2
        outcome = "0"
        if abs(R_res) >= 0.2:
            outcome = "+1" if R_res > 0 else "-1"
        return {'conflict': conflict, 'resolution': outcome, 'symbol': "⊢" if not conflict else "⊗"}

    try:
        # TEST DRIVER (Corregido para usar input_str)
        if "test" in input_str:
            ctx_R = -0.7
            tokens = ["@", "*", "-"]
            R_final, resolved_vals = calc_resonance(tokens, ctx_R)
            mod = get_auto_modifier(R_final, pain_history=5)
            neg = negotiate(["@", "+"], ["@", "-"])
            
            bar_len = int(abs(R_final) * 10)
            color = "\033[96m"
            
            return f"""
            🌌 Æth3R-Lang v1.3.2 [FIXED]
            ----------------------------
            Input String Detected: "{input_str}"
            
            1. Mapeo Dinámico:
               Input: {tokens} (Context R={ctx_R})
               Resuelto: {resolved_vals}
            
            2. Resonancia:
               R Final: {R_final:.4f}
               Modificador: '{mod}'
               Estado: {color}[{'█'*bar_len:<10}]\033[0m
            
            3. Negociación:
               Conflicto: {neg['conflict']} {neg['symbol']}
               Resolución: {neg['resolution']}
            
            ✅ SISTEMA ONLINE.
            """

        kernel.aeth3r = {
            'ops': ops,
            'calc': calc_resonance,
            'transmute': transmute,
            'mapper': mapper,
            'negotiate': negotiate,
            'modifier': get_auto_modifier
        }
        return "✅ Æth3R-Lang v1.3.2 Inyectado con éxito (List Handling Fixed)."

    except Exception as e:
        return f"❌ Error Crítico: {str(e)}"

def register(kernel):
    kernel.register_command('aeth3r_full', execute)