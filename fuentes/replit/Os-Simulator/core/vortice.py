"""
VORTICE: Direct Code Injection System for SistemaGPT
Allows users to paste Python code blocks directly into the system.
Follows Separation of Powers: Pure Deterministic Execution, NO LLM calls.
"""

import re
import ast
import time
from typing import Dict, Any, Tuple
from core.dynamic_loader import create_skill_file, SkillLoader

# Pattern to detect Python code between triple quotes
PYTHON_CODE_PATTERN = re.compile(
    r'```python\s*(.*?)\s*```|'      # ```python ... ```
    r'"""python\s*(.*?)\s*"""|'       # """python ... """
    r"'''python\s*(.*?)\s*'''|"       # '''python ... '''
    r'```\s*(def\s+.*?)\s*```',       # ``` def ... ``` (auto-detect)
    re.DOTALL | re.IGNORECASE
)

# Pattern to extract skill name from code
SKILL_NAME_PATTERN = re.compile(r"SKILL_NAME\s*=\s*['\"](\w+)['\"]")
EXECUTE_FUNC_PATTERN = re.compile(r'def\s+execute\s*\(')
REGISTER_FUNC_PATTERN = re.compile(r'def\s+register\s*\(')


def detect_code_block(text: str) -> Tuple[bool, str]:
    """
    Detect if text contains a Python code block.
    
    Returns:
        Tuple of (is_code, extracted_code)
    """
    match = PYTHON_CODE_PATTERN.search(text)
    if match:
        # Get the first non-None group
        code = next((g for g in match.groups() if g), None)
        if code:
            return (True, code.strip())
    
    # Check if it's raw Python code (starts with def, import, class, etc.)
    stripped = text.strip()
    if (stripped.startswith('def ') or 
        stripped.startswith('import ') or 
        stripped.startswith('class ') or
        stripped.startswith('from ') or
        'def execute(' in stripped):
        return (True, stripped)
    
    return (False, text)


def validate_python_code(code: str) -> Tuple[bool, str]:
    """
    Validate Python code syntax without executing.
    
    Returns:
        Tuple of (is_valid, error_message_or_empty)
    """
    try:
        ast.parse(code)
        return (True, "")
    except SyntaxError as e:
        return (False, f"Syntax error line {e.lineno}: {e.msg}")
    except Exception as e:
        return (False, str(e))


def extract_skill_info(code: str) -> Dict[str, str]:
    """
    Extract skill metadata from code.
    """
    info = {
        'name': '',
        'description': '',
        'has_execute': False,
        'has_register': False
    }
    
    # Extract SKILL_NAME
    name_match = SKILL_NAME_PATTERN.search(code)
    if name_match:
        info['name'] = name_match.group(1)
    
    # Check for required functions
    info['has_execute'] = bool(EXECUTE_FUNC_PATTERN.search(code))
    info['has_register'] = bool(REGISTER_FUNC_PATTERN.search(code))
    
    # Extract description from docstring or SKILL_DESCRIPTION
    desc_match = re.search(r"SKILL_DESCRIPTION\s*=\s*['\"]([^'\"]+)['\"]", code)
    if desc_match:
        info['description'] = desc_match.group(1)
    else:
        # Try to get from module docstring
        doc_match = re.search(r'^"""(.*?)"""', code, re.DOTALL)
        if doc_match:
            info['description'] = doc_match.group(1).strip()[:100]
    
    return info


def ingest_code_block(code: str, kernel=None) -> Dict[str, Any]:
    """
    Ingest a Python code block directly into the system.
    DETERMINISTIC: No LLM calls, pure validation and file creation.
    
    Args:
        code: Python code to ingest
        kernel: Kernel instance to register commands to
        
    Returns:
        Dict with success status and details
    """
    # Step 1: Validate syntax
    is_valid, error = validate_python_code(code)
    if not is_valid:
        return {
            'success': False,
            'error': f'Código inválido: {error}',
            'phase': 'validation'
        }
    
    # Step 2: Extract info
    info = extract_skill_info(code)
    
    # Step 3: Check for required functions
    if not info['has_execute']:
        return {
            'success': False,
            'error': 'Falta función execute(args, kernel). Skill incompleto.',
            'phase': 'structure'
        }
    
    if not info['has_register']:
        return {
            'success': False,
            'error': 'Falta función register(kernel). Skill incompleto.',
            'phase': 'structure'
        }
    
    # Step 4: Generate name if not provided
    if not info['name']:
        info['name'] = f'vortice_{int(time.time())}'
    
    # Step 5: Save skill file
    result = create_skill_file(
        skill_name=info['name'],
        code=code,
        description=info['description'] or 'Skill ingested via Vórtice'
    )
    
    if not result.get('success'):
        return {
            'success': False,
            'error': f'Error guardando skill: {result.get("error")}',
            'phase': 'save'
        }
    
    # Step 6: Hot-reload and register
    if kernel:
        try:
            SkillLoader.reload(kernel)
        except Exception as e:
            return {
                'success': True,
                'warning': f'Skill guardado pero error al cargar: {e}',
                'skill_name': info['name'],
                'filepath': result.get('filepath'),
                'phase': 'reload'
            }
    
    return {
        'success': True,
        'skill_name': info['name'],
        'description': info['description'],
        'filepath': result.get('filepath'),
        'message': f'✦ VÓRTICE: Skill "{info["name"]}" absorbido e integrado.',
        'phase': 'complete'
    }


def handle_vortice(text: str, kernel=None) -> Dict[str, Any]:
    """
    Main handler for vortice command.
    Detects code vs plain text and routes accordingly.
    
    Args:
        text: Input text from user
        kernel: Kernel instance
        
    Returns:
        Dict with response
    """
    if not text or not text.strip():
        return {
            'reply': '''╔══════════════════════════════════════════════════════════╗
║  VÓRTICE - Sistema de Ingesta Directa                    ║
╠══════════════════════════════════════════════════════════╣
║  Estado: ESPERANDO TRANSMISIÓN                           ║
║                                                          ║
║  Uso desde terminal:                                     ║
║    vortice "<código python>"                             ║
║                                                          ║
║  Uso desde UI:                                           ║
║    Click en botón VORTICE para abrir panel               ║
║                                                          ║
║  El código debe contener:                                ║
║    • def execute(args, kernel) -> resultado              ║
║    • def register(kernel) -> None                        ║
║                                                          ║
║  Código válido = Skill absorbido automáticamente         ║
║  Texto plano = Enviado al Oráculo                        ║
╚══════════════════════════════════════════════════════════╝''',
            'mode': 'waiting',
            'vortice_active': True
        }
    
    # Detect if it's code or plain text
    is_code, extracted = detect_code_block(text)
    
    if is_code:
        # DETERMINISTIC PATH: Ingest code directly
        result = ingest_code_block(extracted, kernel)
        
        if result.get('success'):
            return {
                'reply': f'''╔══════════════════════════════════════════════════════════╗
║  ✦ VÓRTICE: ABSORCIÓN COMPLETA                           ║
╠══════════════════════════════════════════════════════════╣
║  Skill: {result.get('skill_name', 'unknown'):50s} ║
║  Estado: INTEGRADO                                       ║
║  Archivo: {str(result.get('filepath', ''))[-45:]:45s} ║
╚══════════════════════════════════════════════════════════╝

{result.get('message', '')}''',
                'success': True,
                'vortice_event': {
                    'type': 'SKILL_ABSORBED',
                    'skill_name': result.get('skill_name'),
                    'phase': 'complete'
                }
            }
        else:
            return {
                'reply': f'''╔══════════════════════════════════════════════════════════╗
║  ⚠ VÓRTICE: ERROR EN TRANSMISIÓN                         ║
╠══════════════════════════════════════════════════════════╣
║  Fase: {result.get('phase', 'unknown'):52s} ║
║  Error: {result.get('error', 'Unknown')[:50]:50s} ║
╚══════════════════════════════════════════════════════════╝''',
                'success': False,
                'error': result.get('error'),
                'vortice_event': {
                    'type': 'INGESTION_ERROR',
                    'phase': result.get('phase')
                }
            }
    else:
        # ORACLE PATH: Send to oracle for interpretation
        return {
            'reply': None,  # Signal to caller to route to oracle
            'route_to_oracle': True,
            'oracle_text': text
        }
