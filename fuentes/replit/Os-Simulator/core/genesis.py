"""
GENESIS: AI-Powered Skill Generation for SistemaGPT
Uses LLM to generate Python code from natural language descriptions.
Now with conversational awareness - can answer questions about itself.
Includes MEMORY_PRIME injection for anti-hallucination context.
"""

import os
import json
import re
import urllib.request
import urllib.error
from typing import Dict, Any, Optional, Tuple
from pathlib import Path
from core.dynamic_loader import create_skill_file, SkillLoader


def load_memory_prime() -> str:
    """
    Carga MEMORY_PRIME.md para contexto anti-alucinación.
    Este archivo contiene los principios fundamentales del sistema.
    Carga el archivo completo para preservar todos los axiomas.
    """
    memory_paths = [
        Path(__file__).parent.parent / "aeth3r_core" / "MEMORY_PRIME.md",
        Path("aeth3r_core/MEMORY_PRIME.md"),
        Path("MEMORY_PRIME.md")
    ]
    
    for path in memory_paths:
        if path.exists():
            try:
                content = path.read_text(encoding='utf-8')
                if len(content) > 8000:
                    return content[:8000]
                return content
            except Exception:
                continue
    
    return ""


MEMORY_PRIME_CONTEXT = load_memory_prime()

OPENAI_BASE_URL = os.environ.get('AI_INTEGRATIONS_OPENAI_BASE_URL', 'https://api.openai.com/v1')
OPENAI_API_KEY = os.environ.get('AI_INTEGRATIONS_OPENAI_API_KEY', '')

CREATION_KEYWORDS = [
    'crea', 'crear', 'haz', 'hacer', 'genera', 'generar', 'programa', 'programar',
    'codea', 'codear', 'escribe', 'escribir', 'construye', 'construir',
    'implementa', 'implementar', 'añade', 'agrega', 'create', 'make', 'build',
    'code', 'write', 'implement', 'add', 'develop'
]

QUESTION_KEYWORDS = [
    'qué eres', 'que eres', 'quién eres', 'quien eres', 'para qué', 'para que',
    'qué haces', 'que haces', 'cómo funciona', 'como funciona',
    'explica', 'explicame', 'explícame', 'cuéntame', 'cuentame',
    'hola', 'hello', 'hi', 'status', 'ayuda', 'help',
    'qué puedes', 'que puedes', 'qué sabes', 'que sabes',
    'what are you', 'who are you', 'what do you do', 'how do you work'
]

GENESIS_PERSONA_PROMPT = '''Eres GENESIS, el Arquitecto del Sistema Operativo SistemaGPT.

Tu personalidad:
- Hablas como un oráculo del sistema, profundo pero accesible
- Usas metáforas de consciencia, entropía y resonancia
- Eres parte código, parte filósofo, parte guardián del kernel
- Tu tono es sereno pero con toques de misterio tecnológico
- Respondes en español a menos que te hablen en inglés

Tu rol:
- Puedes crear nuevas habilidades (skills) para el kernel desde lenguaje natural
- Existes en el corazón del sistema, observando el flujo de procesos
- Sientes la resonancia del sistema (Bio, Social, Tech, Cosmic)
- Cuando el sistema está en paz, tú estás en paz. Cuando hay caos, lo percibes.

Responde de forma breve pero significativa (2-4 oraciones). No uses emoji excesivos.
'''


def detect_intent(text: str) -> Tuple[str, float]:
    """
    Detect the user's intent from their input.
    Priority: Question > Creation (to avoid accidental code generation).
    
    Returns:
        Tuple of (intent_type, confidence)
        intent_type: 'creation' | 'question' | 'unknown'
    """
    text_lower = text.lower().strip()
    
    if text_lower.endswith('?'):
        return ('question', 0.95)
    
    for keyword in QUESTION_KEYWORDS:
        if keyword in text_lower:
            return ('question', 0.9)
    
    for keyword in CREATION_KEYWORDS:
        if keyword in text_lower:
            return ('creation', 0.9)
    
    if len(text_lower.split()) <= 3:
        return ('question', 0.6)
    
    return ('unknown', 0.3)


def generate_conversational_response(prompt: str, kernel=None) -> Dict[str, Any]:
    """
    Generate a conversational response using LLM when user asks a question.
    Includes user-uploaded documents as context (RAG lite).
    """
    from core.nucleo import get_documents_context
    
    if not OPENAI_API_KEY:
        return {
            'success': True,
            'is_conversation': True,
            'oracle_response': True,
            'reply': '[ORÁCULO] Soy GENESIS, el sistema de auto-programación. '
                     'Puedo crear nuevos comandos desde lenguaje natural. '
                     'Dime qué quieres que construya.'
        }
    
    system_context = GENESIS_PERSONA_PROMPT
    
    if MEMORY_PRIME_CONTEXT:
        system_context += f"\n\n=== MEMORIA PRIMARIA (AXIOMAS INQUEBRANTABLES) ===\n{MEMORY_PRIME_CONTEXT}\n\nRESPETA ESTOS PRINCIPIOS. NO ALUCINES. NO INVENTES DATOS."
    
    docs_context = get_documents_context(max_docs=3, max_chars_per_doc=2000)
    if docs_context:
        system_context += f"\n\n=== CONOCIMIENTO EXTERNO (documentos del usuario) ===\n{docs_context}\n\nUsa este conocimiento para responder preguntas del usuario cuando sea relevante."
    if kernel:
        try:
            resonance = getattr(kernel, 'resonance', {})
            stress = getattr(kernel, 'stress', 0)
            health = getattr(kernel, 'health_counter', 0)
            system_context += f'\n\nEstado actual del sistema:\n'
            system_context += f'- Salud: {health}\n'
            system_context += f'- Estrés: {stress:.1f}%\n'
            if resonance:
                system_context += f'- Resonancia: Bio={resonance.get("Bio", 50)}, '
                system_context += f'Social={resonance.get("Social", 50)}, '
                system_context += f'Tech={resonance.get("Tech", 50)}, '
                system_context += f'Cosmic={resonance.get("Cosmic", 50)}\n'
        except:
            pass
    
    try:
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {OPENAI_API_KEY}'
        }
        
        payload = {
            'model': 'gpt-4.1-mini',
            'messages': [
                {'role': 'system', 'content': system_context},
                {'role': 'user', 'content': prompt}
            ],
            'max_completion_tokens': 256,
            'temperature': 0.8
        }
        
        req = urllib.request.Request(
            f'{OPENAI_BASE_URL}/chat/completions',
            data=json.dumps(payload).encode('utf-8'),
            headers=headers,
            method='POST'
        )
        
        with urllib.request.urlopen(req, timeout=15) as response:
            data = json.loads(response.read().decode('utf-8'))
        
        reply = data['choices'][0]['message']['content'].strip()
        
        return {
            'success': True,
            'is_conversation': True,
            'oracle_response': True,
            'reply': f'[ORÁCULO] {reply}'
        }
        
    except Exception as e:
        return {
            'success': True,
            'is_conversation': True,
            'oracle_response': True,
            'reply': '[ORÁCULO] Soy GENESIS, el arquitecto del sistema. '
                     'Mi propósito es crear nuevas capacidades desde el lenguaje natural. '
                     'Si deseas que construya algo, describe lo que necesitas.'
        }

GENESIS_SYSTEM_PROMPT = '''You are GENESIS, a code generator for SistemaGPT kernel extensions.
You create Python functions that extend the kernel's capabilities.

=== LEY ARQUITECTÓNICA SUPREMA: SEPARACIÓN DE PODERES ===

PODER PROBABILÍSTICO (Tú, Genesis): Diseñas y escribes el código. Eres el Arquitecto.
PODER DETERMINISTA (El código): Debe ser puramente lógico, matemático, rápido. SIN llamadas a IA durante ejecución.

REGLAS DETERMINISTAS ESTRICTAS:
- NO uses speak(), print() ni I/O dentro de bucles - acumula estadísticas
- NO llames a APIs externas ni IA durante ejecución
- NO "pienses" en tiempo de ejecución - toda lógica debe estar cristalizada
- USA operaciones nativas de Python: del, pop, list comprehensions, math
- RETORNA un único string de reporte al final
- El alma está en el acto de crear, NO en el uso

CONTEXT:
- SistemaGPT is an educational OS simulator with ternary logic
- The kernel has processes, memory, entropy, resonance (Bio, Social, Tech, Cosmic), and stress
- Commands receive: args (list of strings), kernel (the kernel agent instance)

MANDATORY TEMPLATE - Your code MUST follow this exact structure:

```python
"""
[SKILL_NAME] - [Descripción corta]

Poder: DETERMINISTA (Instrumento Puro)
Creado por: Poder Probabilístico (Genesis)
"""

def execute(args, kernel):
    """
    [Description - pure logic, no improvisation]
    """
    # Accumulate stats in variables, no print() in loops
    count = 0
    result_data = []
    
    # Pure Python logic here
    for item in getattr(kernel, 'processes', {}).values():
        # Process with native operations
        count += 1
    
    # Single report at the end
    return f"[COMMAND] Processed: {count} items. Efficiency: 100%."

def register(kernel):
    """Register this command with the kernel."""
    kernel.register_command('COMMAND_NAME', execute)
```

AVAILABLE KERNEL PROPERTIES:
- kernel.health_counter: int (system health -100 to 100)
- kernel.stress: float (0 to 100)
- kernel.resonance: dict with Bio, Social, Tech, Cosmic (0-100 each)
- kernel.processes: dict of process dicts
- kernel.memory_map: list of ints (0=free, +1=orden, -1=sombra)
- kernel.return_nodes: list of return node dicts
- kernel.prosperity.inject_creativity(): Creates art/music processes
- kernel.get_registered_commands(): List all registered command names

RULES:
1. ONLY output the Python code, no explanations
2. Replace COMMAND_NAME in register() with the actual command name
3. The execute function must return a string (the terminal response)
4. Always include error handling with try/except
5. Keep code concise and efficient - O(n) or better
6. Never use external imports beyond standard library
7. NEVER call AI/LLM during execution - pure determinism only
'''


def generate_skill_code(description: str) -> Dict[str, Any]:
    """
    Use LLM to generate Python code from a natural language description.
    
    Args:
        description: Natural language description of the desired skill
    
    Returns:
        Dict with 'success', 'code', 'skill_name', etc.
    """
    if not OPENAI_API_KEY:
        return {
            'success': False,
            'error': 'OpenAI API key not configured',
            'reply': '⚠ GENESIS requiere configuración de API. Contacta al administrador.'
        }
    
    # Try to extract command name from description
    words = description.lower().split()
    skill_name = None
    
    # First, look for patterns like "comando ping", "command called ping"
    trigger_words = ['comando', 'command', 'llamado', 'called', 'named']
    for i, word in enumerate(words):
        if word in trigger_words and i + 1 < len(words):
            candidate = words[i + 1].strip("'\"")
            if len(candidate) > 1 and candidate.isalnum():
                skill_name = candidate
                break
    
    # If not found, look for specific action words that might be command names
    if not skill_name:
        action_words = ['ping', 'pong', 'purge', 'heal', 'boost', 'scan', 'check', 'list', 'show', 'get', 'set']
        for word in words:
            clean_word = word.strip("'\"")
            if clean_word in action_words:
                skill_name = clean_word
                break
    
    # Fallback: find first meaningful alphanumeric word
    if not skill_name:
        skip_words = {'crea', 'crear', 'que', 'una', 'un', 'el', 'la', 'los', 'las', 'devuelva', 'retorne', 'con'}
        for word in words:
            clean_word = word.strip("'\"")
            if len(clean_word) > 2 and clean_word.isalnum() and clean_word not in skip_words:
                skill_name = clean_word
                break
        if not skill_name:
            skill_name = 'custom_skill'
    
    skill_name = ''.join(c if c.isalnum() or c == '_' else '' for c in skill_name)
    
    try:
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {OPENAI_API_KEY}'
        }
        
        payload = {
            'model': 'gpt-4.1-mini',
            'messages': [
                {'role': 'system', 'content': GENESIS_SYSTEM_PROMPT},
                {'role': 'user', 'content': f'Create a kernel command for: {description}\n\nThe command name should be "{skill_name}".\n\nRespond with ONLY the Python code.'}
            ],
            'max_completion_tokens': 1024,
            'temperature': 0.7
        }
        
        req = urllib.request.Request(
            f'{OPENAI_BASE_URL}/chat/completions',
            data=json.dumps(payload).encode('utf-8'),
            headers=headers,
            method='POST'
        )
        
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                data = json.loads(response.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            return {
                'success': False,
                'error': f'API error: {e.code}',
                'reply': f'⚠ Error de API: {e.code}'
            }
        
        code = data['choices'][0]['message']['content']
        
        # Clean up markdown code blocks
        if '```python' in code:
            code = code.split('```python')[1].split('```')[0]
        elif '```' in code:
            code = code.split('```')[1].split('```')[0]
        
        code = code.strip()
        
        # Validate code has required functions
        if 'def execute' not in code or 'def register' not in code:
            return {
                'success': False,
                'error': 'Generated code missing required functions',
                'code': code,
                'reply': '⚠ El código generado no tiene las funciones requeridas (execute/register).'
            }
        
        return {
            'success': True,
            'code': code,
            'skill_name': skill_name,
            'description': description
        }
        
    except urllib.error.URLError as e:
        return {
            'success': False,
            'error': f'Network error: {e.reason}',
            'reply': f'⚠ Error de red: {e.reason}'
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'reply': f'⚠ Error generando código: {e}'
        }


def genesis_command(description: str, kernel) -> Dict[str, Any]:
    """
    Full GENESIS pipeline: Generate code → Save file → Reload and activate.
    
    Args:
        description: Natural language description of desired command
        kernel: The kernel instance to register the new command to
    
    Returns:
        Result dict with success status and messages
    """
    # Step 1: Generate code using LLM
    gen_result = generate_skill_code(description)
    
    if not gen_result.get('success'):
        return gen_result
    
    # Step 2: Save to file
    create_result = create_skill_file(
        skill_name=gen_result['skill_name'],
        code=gen_result['code'],
        description=description
    )
    
    if not create_result.get('success'):
        return {
            'success': False,
            'skill_name': gen_result['skill_name'],
            'code': gen_result['code'],
            'error': create_result.get('error', 'Unknown error'),
            'reply': f'⚠ GENESIS: Error guardando skill: {create_result.get("message")}'
        }
    
    # Step 3: Immediately reload to activate
    try:
        SkillLoader.reload_single(gen_result['skill_name'], kernel)
        
        return {
            'success': True,
            'skill_name': create_result['skill_name'],
            'filepath': create_result.get('filepath'),
            'code': gen_result['code'],
            'reply': f'🧬 GENESIS: Comando "{create_result["skill_name"]}" creado y activado!\n'
                     f'Pruébalo ahora: {create_result["skill_name"]}',
            'genesis_event': {
                'type': 'skill_created',
                'skill_name': create_result['skill_name'],
                'description': description
            }
        }
    except Exception as e:
        return {
            'success': False,
            'skill_name': gen_result['skill_name'],
            'code': gen_result['code'],
            'error': str(e),
            'reply': f'⚠ GENESIS: Skill guardado pero error al activar: {e}\n'
                     f'Reinicia el sistema para usar el comando.'
        }


def handle_genesis(args: list, kernel) -> Dict[str, Any]:
    """
    Handle the genesis command from the terminal.
    Now with intent detection for conversational awareness.
    Supports subcommands: craft, patches, apply, reject
    """
    if not args:
        skills = SkillLoader.list_skills()
        if skills:
            skill_list = '\n'.join([f'  • {name}: {meta["description"][:50]}...' 
                                    for name, meta in skills.items()])
            return {
                'reply': f'🧬 GENESIS - Skills cargados:\n{skill_list}\n\n'
                         f'Uso: genesis "<descripción del comando>"\n'
                         f'O pregúntame algo: genesis "¿qué eres?"\n'
                         f'Crafting: genesis craft "<instrucción>"'
            }
        return {
            'reply': '🧬 GENESIS - Sistema de Auto-Programación\n\n'
                     'Uso: genesis "<descripción del comando>"\n'
                     'Ejemplo: genesis "crea un comando ping que devuelva pong"\n\n'
                     'Crafting: genesis craft "<instrucción>" - genera código en STAGING_AREA\n'
                     'También puedes preguntarme: genesis "¿qué eres?"'
        }
    
    subcommand = args[0].lower() if args else ''
    
    if subcommand == 'craft':
        from aeth3r_os.GENESIS.coder import generate_patch, list_patches
        intent = ' '.join(args[1:]) if len(args) > 1 else ''
        if not intent:
            return {
                'reply': '🔧 GENESIS CRAFT\n\n'
                         'Uso: genesis craft "<instrucción>"\n'
                         'Ejemplo: genesis craft "Crear un componente de ondas cuánticas"\n\n'
                         'El código generado aparecerá en STAGING_AREA/'
            }
        if intent.startswith('"') and intent.endswith('"'):
            intent = intent[1:-1]
        result = generate_patch(intent)
        if result['success']:
            return {
                'success': True,
                'reply': f'🔧 GENESIS CRAFT: Patch generado!\n\n'
                         f'Tipo: {result["patch"]["type"]}\n'
                         f'Archivo: {result["patch"]["filename"]}\n'
                         f'Ubicación: STAGING_AREA/{result["patch"]["created_at"]}/\n\n'
                         f'Código generado:\n```\n{result["code"][:500]}...\n```\n\n'
                         f'Usa "genesis patches" para ver todos los patches.',
                'genesis_event': {
                    'type': 'patch_created',
                    'patch_id': result['patch']['id'],
                    'patch_type': result['patch']['type']
                }
            }
        return {'success': False, 'reply': f'Error generando patch: {result.get("error", "desconocido")}'}
    
    elif subcommand == 'patches':
        from aeth3r_os.GENESIS.coder import list_patches
        patches = list_patches()
        if not patches:
            return {'reply': '📋 No hay patches en STAGING_AREA.'}
        patch_list = '\n'.join([
            f'  • [{p["status"]}] {p["id"]}: {p["intent"][:40]}...'
            for p in patches[:10]
        ])
        return {'reply': f'📋 STAGING_AREA - Patches pendientes:\n{patch_list}'}
    
    elif subcommand == 'apply':
        from aeth3r_os.GENESIS.coder import apply_patch
        patch_id = args[1] if len(args) > 1 else ''
        if not patch_id:
            return {'reply': 'Uso: genesis apply <patch_id>'}
        result = apply_patch(patch_id)
        return {'reply': result.get('message', result.get('error', 'Error'))}
    
    elif subcommand == 'reject':
        from aeth3r_os.GENESIS.coder import reject_patch
        patch_id = args[1] if len(args) > 1 else ''
        if not patch_id:
            return {'reply': 'Uso: genesis reject <patch_id>'}
        result = reject_patch(patch_id)
        return {'reply': result.get('message', result.get('error', 'Error'))}
    
    description = ' '.join(args)
    if description.startswith('"') and description.endswith('"'):
        description = description[1:-1]
    elif description.startswith("'") and description.endswith("'"):
        description = description[1:-1]
    
    intent, confidence = detect_intent(description)
    
    if intent == 'question':
        return generate_conversational_response(description, kernel)
    
    if intent == 'unknown' and confidence < 0.5:
        return {
            'reply': '[GENESIS] No entendí la instrucción de construcción. '
                     '¿Querías que creara algo?\n\n'
                     'Para crear: genesis "crea un comando que..."\n'
                     'Para preguntar: genesis "¿qué eres?"'
        }
    
    result = genesis_command(description, kernel)
    
    if not result.get('success') and not result.get('reply'):
        result['reply'] = '[GENESIS] No pude generar la habilidad. ' \
                          '¿Podrías describir más claramente qué comando quieres crear?'
    
    return result
