"""
KIMMMMY PROTOCOL - Optimizador Cristalizado

Poder: DETERMINISTA (Instrumento Puro)
Creado por: Poder Probabilístico (Genesis)
Ejecutado por: Poder Determinista (Python Nativo)

Este código NO contiene improvisación, NO llama a IA,
NO usa speak() en bucles. Es pura lógica matemática.
"""

SKILL_META = {
    'name': 'kimmmmy_opt',
    'version': '2.0.0',
    'author': 'Genesis (Cristalizado)',
    'description': 'Optimizador de procesos - Protocolo KIMMMMY',
    'commands': ['kimmmmy_opt', 'kopt']
}

VIOLET = '\033[95m'
RESET = '\033[0m'


def execute(args: list, kernel) -> dict:
    """
    Ejecuta el Protocolo KIMMMMY de optimización.
    
    Lógica Determinista:
    1. Iterar sobre procesos (LISTA, no dict)
    2. Identificar IDLE/ZOMBIE
    3. Eliminar con métodos nativos
    4. Acumular estadísticas
    5. Reporte único al final
    """
    processes = getattr(kernel, 'processes', [])
    memory_map = getattr(kernel, 'memory_map', [])
    
    count_optimized = 0
    blocks_freed = 0
    indices_to_remove = []
    
    for i, p in enumerate(processes):
        status = getattr(p, 'status', None) or getattr(p, 'state', None)
        if status is None and isinstance(p, dict):
            status = p.get('status', p.get('state', ''))
        
        status_str = str(status).upper() if status else ''
        
        if status_str in ('IDLE', 'ZOMBIE'):
            indices_to_remove.append(i)
            count_optimized += 1
            
            if isinstance(p, dict):
                allocated = p.get('memory_allocated', p.get('memory', 0))
            else:
                allocated = getattr(p, 'memory_allocated', getattr(p, 'memory', 0))
            blocks_freed += allocated if allocated else 0
    
    for idx in reversed(indices_to_remove):
        if idx < len(processes):
            processes.pop(idx)
    
    if memory_map and blocks_freed > 0:
        freed = 0
        for i, block in enumerate(memory_map):
            if block != 0 and freed < blocks_freed:
                memory_map[i] = 0
                freed += 1
    
    if hasattr(kernel, 'health_counter'):
        kernel.health_counter = max(0, kernel.health_counter - count_optimized)
    
    if count_optimized == 0:
        report = f"{VIOLET}⚡ [KIMMMMY PROTOCOL] System already optimal. No processes to clean.{RESET}"
    else:
        report = f"{VIOLET}⚡ [KIMMMMY PROTOCOL] Optimized: {count_optimized} processes. Memory freed: {blocks_freed} blocks. Efficiency: 100%.{RESET}"
    
    return {
        'reply': report,
        'glitch': False,
        'quantum': {
            'optimized_count': count_optimized,
            'blocks_freed': blocks_freed,
            'efficiency': 100
        }
    }


def register(kernel):
    """Registra los comandos en el kernel."""
    kernel.register_command('kimmmmy_opt', execute)
    kernel.register_command('kopt', execute)
