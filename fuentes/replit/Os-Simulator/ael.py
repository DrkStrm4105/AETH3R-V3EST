# ael.py - ÆL v1.0 (Ætheric Language)
# Sintaxis Sagrada: ⊙ Sujeto -> △ Acción ;
#                   ⊙ Sujeto -> ◆ Estabilidad ;

import re
from enum import Enum
from dataclasses import dataclass
from decimal import Decimal

class TokenType(Enum):
    ORIGIN = "⊙"
    WILL = "△"
    STABILITY = "◆"
    FLOW = "->"
    END = ";"
    IDENT = "ID"
    NUMBER = "NUM"
    UNKNOWN = "??"

@dataclass
class Token:
    type: TokenType
    value: str
    line: int

class AEL_Lexer:
    """El Ojo que lee los simbolos sagrados"""
    def __init__(self, code):
        self.code = code
        self.pos = 0
        self.line = 1
        self.tokens = []

    def tokenize(self):
        token_spec = [
            ('ORIGIN', r'⊙'),
            ('WILL', r'△'),
            ('STABILITY', r'◆'),
            ('WILL_ALT', r'\bA\b'),
            ('STABILITY_ALT', r'\bE\b'),
            ('FLOW', r'->'),
            ('END', r';'),
            ('NUMBER', r'\d+(\.\d*)?'),
            ('IDENT', r'[a-zA-Z_]\w*'),
            ('NEWLINE', r'\n'),
            ('SKIP', r'[ \t]+'),
            ('MISMATCH', r'.'),
        ]
        tok_regex = '|'.join('(?P<%s>%s)' % pair for pair in token_spec)
        
        for mo in re.finditer(tok_regex, self.code):
            kind = mo.lastgroup
            value = mo.group()
            
            if kind == 'NEWLINE':
                self.line += 1
            elif kind == 'SKIP':
                continue
            elif kind == 'MISMATCH':
                pass
            elif kind:
                if kind == 'WILL_ALT':
                    self.tokens.append(Token(TokenType.WILL, '△', self.line))
                elif kind == 'STABILITY_ALT':
                    self.tokens.append(Token(TokenType.STABILITY, '◆', self.line))
                else:
                    self.tokens.append(Token(TokenType[kind], value, self.line))
        return self.tokens

class AEL_Parser:
    """El Cerebro que entiende la estructura"""
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def consume(self, expected_type=None):
        if self.pos >= len(self.tokens): return None
        token = self.tokens[self.pos]
        if expected_type and token.type != expected_type:
            raise Exception(f"SyntaxError: Esperaba {expected_type}, encontre {token.type}")
        self.pos += 1
        return token

    def parse(self):
        ast = []
        while self.pos < len(self.tokens):
            try:
                origin = self.consume(TokenType.ORIGIN)
                if not origin: break
                
                subject = self.consume(TokenType.IDENT)
                self.consume(TokenType.FLOW)
                action_type = self.consume()
                
                target = self.consume()
                
                target_val = None
                if target:
                    if target.type == TokenType.IDENT and self.pos < len(self.tokens) and self.tokens[self.pos].type == TokenType.NUMBER:
                        arg = self.consume(TokenType.NUMBER)
                        target_val = (target.value, arg.value if arg else "0")
                    else:
                        target_val = target.value

                self.consume(TokenType.END)
                
                ast.append({
                    "subject": subject.value if subject else "unknown",
                    "action": action_type.type if action_type else TokenType.UNKNOWN,
                    "target": target_val
                })
            except Exception as e:
                print(f"  Error de Parsing: {e}")
                break
        return ast

class AEL_Interpreter:
    """La Mano que ejecuta en el Kernel"""
    def __init__(self, kernel):
        self.kernel = kernel

    def execute(self, ast):
        results = []
        for node in ast:
            sujeto = node['subject']
            
            if node['action'] == TokenType.WILL:
                cmd = node['target']
                if isinstance(cmd, tuple) and cmd[0] == "generar_air":
                    try:
                        cant = Decimal(cmd[1])
                        ok = self.kernel.fin.generar_air(cant)
                        if ok:
                            results.append(f"VOLUNTAD EJECUTADA: {sujeto} genero {cant} AIR")
                        else:
                            results.append(f"LIMITE ALCANZADO: No se pudo generar AIR")
                    except Exception as e:
                        results.append(f"Error en cantidad: {e}")
                elif isinstance(cmd, tuple) and cmd[0] == "sonido":
                    concepto = cmd[1] if len(cmd) > 1 else "verdad"
                    if hasattr(self.kernel, 'fin') and hasattr(self.kernel.fin, 'generar_onda_sonora'):
                        self.kernel.fin.generar_onda_sonora(concepto)
                    else:
                        import hashlib, wave, struct, math
                        filename = f"sonido_{hashlib.md5(concepto.encode()).hexdigest()[:8]}.wav"
                        freq = 432 + (int(hashlib.sha256(concepto.encode()).hexdigest(), 16) % 200)
                        print(f"  Generando sonido para '{concepto}': {freq:.0f} Hz")
                        with wave.open(filename, 'w') as wav:
                            wav.setnchannels(1)
                            wav.setsampwidth(2)
                            wav.setframerate(44100)
                            for i in range(44100 * 3):
                                t = float(i) / 44100
                                value = int(32767.0 * math.sin(2.0 * math.pi * freq * t))
                                wav.writeframesraw(struct.pack('<h', value))
                        print(f"  WAV generado: {filename}")
                    results.append(f"SONIDO GENERADO: {concepto}")
                elif cmd == "status":
                    results.append(f"ESTADO: AIR={self.kernel.fin.total_air}, DOE={self.kernel.engine.doe:.4f}")
                elif isinstance(cmd, tuple) and cmd[0] == "exportar_semilla":
                    txt = cmd[1] if len(cmd) > 1 else "seed"
                    f = self.kernel.fin.exportar_semilla(txt)
                    results.append(f"ARTEFACTO: {f}")
                else:
                    results.append(f"VOLUNTAD: {sujeto} -> {cmd}")
                    
            elif node['action'] == TokenType.STABILITY:
                archivo = node['target']
                results.append(f"ESTABILIDAD: Guardando estado en '{archivo}'...")
                
        return results

def render_ael_feedback(tokens, ast):
    """Muestra feedback visual del parsing"""
    tok_str = " ".join([f"[{t.type.name}]" for t in tokens[:8]])
    print(f"  TOKENS: {tok_str}")
    if ast:
        for a in ast:
            print(f"  AST: {a['subject']} -> {a['action'].name} -> {a['target']}")
