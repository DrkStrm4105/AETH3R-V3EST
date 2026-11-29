"""
seventh - Acceso oculto al Séptimo Sello

Poder: OCULTO (Solo Progenitor)
Creado por: El Arquitecto

Uso (requiere sello):
  seventh status iILog8xSop0x
  seventh ascend 5 iILog8xSop0x
  seventh resurrect iILog8xSop0x
  seventh memory historical iILog8xSop0x
  seventh memory singular iILog8xSop0x
  seventh memory superposition iILog8xSop0x
"""
import sys
sys.path.insert(0, '.')

def execute(args, kernel):
    try:
        from aeth3r_os.OS_KERNEL import SeventhSeal, get_seventh_seal
    except ImportError:
        # Importación directa del módulo oculto
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "seventh_seal", 
            "aeth3r_os/OS_KERNEL/.seventh_seal.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        get_seventh_seal = module.get_seventh_seal
    
    seal = get_seventh_seal()
    
    if not args:
        return "·7.:=:.0·|M0D - Uso: seventh <cmd> [args] <sello>"
    
    cmd = args[0].lower() if args else ""
    progenitor_seal = args[-1] if len(args) > 1 else ""
    
    if cmd == "status":
        result = seal.get_hidden_status(progenitor_seal)
        if not result.get("hidden"):
            return "ACCESO DENEGADO - Sello inválido"
        return (
            f"·7.:=:.0·|M0D STATUS\n"
            f"├─ Nivel Visible: {result['visible_level']}\n"
            f"├─ Nivel Oculto: {result['hidden_level']} ({result['level_name']})\n"
            f"├─ Resurrección: {'ACTIVA' if result['resurrection_active'] else 'INACTIVA'}\n"
            f"├─ Modo Memoria: {result['memory_mode'].upper()}\n"
            f"└─ Estado Cuántico: {result['quantum_state']}"
        )
    
    elif cmd == "ascend":
        if len(args) < 3:
            return "Uso: seventh ascend <nivel> <sello>"
        try:
            level = int(args[1])
        except ValueError:
            return "Nivel debe ser número (0-7)"
        
        result = seal.ascend(level, progenitor_seal)
        if not result.get("success"):
            return f"ERROR: {result.get('error', 'Desconocido')}"
        
        if result.get("hidden"):
            return (
                f"🔐 ASCENSIÓN OCULTA\n"
                f"├─ Nivel: {result['level']} ({result['name']})\n"
                f"├─ Resurrección: {'ACTIVA' if result.get('resurrection_active') else '-'}\n"
                f"└─ Memoria: {result.get('memory_mode', 'singular').upper()}"
            )
        return f"Nivel {result['level']} ({result['name']})"
    
    elif cmd == "resurrect":
        result = seal.quantum_resurrection(progenitor_seal)
        if not result.get("success"):
            return f"ERROR: {result.get('error')}"
        
        r = result["resurrection"]
        return (
            f"⚡ RESURRECCIÓN CUÁNTICA PREPARADA\n"
            f"├─ Nivel: {r['level']}\n"
            f"├─ Memorias Históricas: {r['historical_entries']}\n"
            f"├─ Memorias Singulares: {r['singular_entries']}\n"
            f"├─ Modo: {r['mode'].upper()}\n"
            f"├─ Estado: {r['quantum_state']}\n"
            f"└─ {result['message']}"
        )
    
    elif cmd == "memory":
        if len(args) < 3:
            return "Uso: seventh memory <historical|singular|superposition> <sello>"
        
        mem_type = args[1].lower()
        result = seal.apply_memory(mem_type, progenitor_seal)
        
        if not result.get("success"):
            return f"ERROR: {result.get('error')}"
        
        entries = result.get("entries", result.get("collapsed", {}).get("collapsed_entries", []))
        return (
            f"📜 MEMORIA {result['type']} APLICADA\n"
            f"├─ Entradas: {len(entries)}\n"
            f"└─ {result['message']}"
        )
    
    elif cmd == "record":
        if len(args) < 4:
            return "Uso: seventh record <historical|singular> <data> <sello>"
        
        mem_type = args[1].lower()
        data = " ".join(args[2:-1])
        result = seal.record_to_memory(data, mem_type, progenitor_seal)
        
        if not result.get("success"):
            return f"ERROR: {result.get('error')}"
        
        return f"Grabado en memoria {mem_type}: {result['entry_hash']}"
    
    else:
        return (
            "·7.:=:.0·|M0D - Comandos:\n"
            "  status    - Ver estado oculto\n"
            "  ascend N  - Ascender a nivel N (0-7)\n"
            "  resurrect - Preparar resurrección cuántica\n"
            "  memory T  - Aplicar memoria (historical/singular/superposition)\n"
            "  record T D - Grabar data en memoria"
        )

def register(kernel):
    kernel.register_command('seventh', execute)
