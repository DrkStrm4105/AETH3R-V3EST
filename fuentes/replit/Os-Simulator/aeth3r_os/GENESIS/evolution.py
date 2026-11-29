"""
GENESIS EVOLUTION MODULE
=========================
Sistema de Mutación Controlada - Permite que Genesis-LM modifique el código fuente.

Este módulo maneja:
- Escaneo de parches pendientes en STAGING_AREA
- Backup de seguridad antes de mutaciones
- Inyección de código en archivos objetivo
- Señales de reinicio post-mutación
"""

import os
import shutil
import json
import time
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

STAGING_AREA = Path(__file__).parent.parent.parent / "STAGING_AREA"
BACKUP_DIR = Path(__file__).parent.parent.parent / "backup"
PROJECT_ROOT = Path(__file__).parent.parent.parent

BACKUP_DIR.mkdir(exist_ok=True)
STAGING_AREA.mkdir(exist_ok=True)

TARGET_MAPPINGS = {
    "component": "client/src/components/os/",
    "api_endpoint": "server/routes/",
    "python_function": "core/extensions/",
    "style_patch": "client/src/styles/",
    "skill": "core/extensions/",
}


def list_mutations() -> List[Dict[str, Any]]:
    """
    Escanea STAGING_AREA y devuelve lista de parches pendientes.
    
    Returns:
        Lista de diccionarios con información de cada parche
    """
    mutations = []
    
    if not STAGING_AREA.exists():
        return mutations
    
    for patch_dir in sorted(STAGING_AREA.iterdir(), reverse=True):
        if not patch_dir.is_dir() or patch_dir.name.startswith('.'):
            continue
            
        metadata_file = patch_dir / "metadata.json"
        if not metadata_file.exists():
            continue
            
        try:
            with open(metadata_file, 'r', encoding='utf-8') as f:
                metadata = json.load(f)
        except (json.JSONDecodeError, IOError):
            continue
        
        code_file = None
        code_content = ""
        for f in patch_dir.iterdir():
            if f.suffix in ['.tsx', '.py', '.css', '.ts', '.js']:
                code_file = f
                try:
                    code_content = f.read_text(encoding='utf-8')
                except IOError:
                    code_content = "[Error leyendo archivo]"
                break
        
        mutations.append({
            "id": metadata.get("id", patch_dir.name),
            "patch_id": patch_dir.name,
            "intent": metadata.get("intent", "Sin descripción"),
            "type": metadata.get("type", "unknown"),
            "filename": metadata.get("filename", code_file.name if code_file else "unknown"),
            "status": metadata.get("status", "staged"),
            "created_at": metadata.get("created_at", patch_dir.name),
            "code": code_content,
            "code_lines": len(code_content.split('\n')),
            "target_path": get_target_path(metadata.get("type", "unknown"), 
                                          metadata.get("filename", "")),
            "directory": str(patch_dir)
        })
    
    return mutations


def sanitize_filename(filename: str) -> str:
    """Sanitiza un nombre de archivo para evitar path traversal."""
    import re
    filename = filename.replace('..', '').replace('/', '').replace('\\', '')
    filename = re.sub(r'[<>:"|?*]', '', filename)
    return filename.strip()


def get_target_path(patch_type: str, filename: str) -> str:
    """Determina la ruta objetivo para un tipo de parche."""
    safe_filename = sanitize_filename(filename)
    base_path = TARGET_MAPPINGS.get(patch_type, "core/extensions/")
    return f"{base_path}{safe_filename}"


def assimilate_patch(patch_id: str) -> Dict[str, Any]:
    """
    Asimila un parche del STAGING_AREA al código fuente del sistema.
    
    Proceso:
    1. SEGURIDAD: Backup del archivo original
    2. INYECCIÓN: Sobrescribir archivo objetivo
    3. LIMPIEZA: Eliminar parche de staging
    4. REINICIO: Emitir señal de evolución
    
    Args:
        patch_id: ID del parche a asimilar
        
    Returns:
        Resultado de la operación
    """
    patch_dir = STAGING_AREA / patch_id
    
    if not patch_dir.exists():
        for d in STAGING_AREA.iterdir():
            if d.is_dir():
                meta = d / "metadata.json"
                if meta.exists():
                    try:
                        data = json.load(open(meta))
                        if data.get("id") == patch_id:
                            patch_dir = d
                            break
                    except:
                        pass
    
    if not patch_dir.exists():
        return {
            "success": False,
            "error": f"Parche no encontrado: {patch_id}",
            "phase": "BÚSQUEDA"
        }
    
    metadata_file = patch_dir / "metadata.json"
    if not metadata_file.exists():
        return {
            "success": False,
            "error": "Metadata no encontrada",
            "phase": "VALIDACIÓN"
        }
    
    try:
        with open(metadata_file, 'r', encoding='utf-8') as f:
            metadata = json.load(f)
    except Exception as e:
        return {
            "success": False,
            "error": f"Error leyendo metadata: {e}",
            "phase": "VALIDACIÓN"
        }
    
    code_file = None
    for f in patch_dir.iterdir():
        if f.suffix in ['.tsx', '.py', '.css', '.ts', '.js']:
            code_file = f
            break
    
    if not code_file:
        return {
            "success": False,
            "error": "Archivo de código no encontrado en el parche",
            "phase": "VALIDACIÓN"
        }
    
    patch_type = metadata.get("type", "python_function")
    filename = metadata.get("filename", code_file.name)
    target_path = PROJECT_ROOT / get_target_path(patch_type, filename)
    
    target_path.parent.mkdir(parents=True, exist_ok=True)
    
    backup_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_subdir = BACKUP_DIR / backup_timestamp
    backup_subdir.mkdir(exist_ok=True)
    
    if target_path.exists():
        backup_file = backup_subdir / f"ORIGINAL_{filename}"
        try:
            shutil.copy2(target_path, backup_file)
        except Exception as e:
            return {
                "success": False,
                "error": f"Error creando backup: {e}",
                "phase": "SEGURIDAD"
            }
        backup_created = True
    else:
        backup_created = False
    
    try:
        new_code = code_file.read_text(encoding='utf-8')
        with open(target_path, 'w', encoding='utf-8') as f:
            f.write(new_code)
    except Exception as e:
        if backup_created:
            try:
                shutil.copy2(backup_file, target_path)
            except:
                pass
        return {
            "success": False,
            "error": f"Error inyectando código: {e}",
            "phase": "INYECCIÓN"
        }
    
    try:
        shutil.rmtree(patch_dir)
    except Exception as e:
        pass
    
    evolution_log = BACKUP_DIR / "evolution_log.json"
    try:
        if evolution_log.exists():
            log = json.load(open(evolution_log))
        else:
            log = []
        
        log.append({
            "timestamp": datetime.now().isoformat(),
            "patch_id": patch_id,
            "intent": metadata.get("intent", ""),
            "type": patch_type,
            "target": str(target_path),
            "backup": str(backup_subdir) if backup_created else None,
            "lines_injected": len(new_code.split('\n'))
        })
        
        with open(evolution_log, 'w') as f:
            json.dump(log[-100:], f, indent=2)
    except:
        pass
    
    return {
        "success": True,
        "message": "ADN Actualizado. Sistema Evolucionado.",
        "phase": "COMPLETO",
        "details": {
            "patch_id": patch_id,
            "target_path": str(target_path),
            "backup_path": str(backup_subdir) if backup_created else None,
            "lines_injected": len(new_code.split('\n')),
            "type": patch_type
        },
        "signal": "HEARTBEAT_RESTART"
    }


def rollback_mutation(backup_timestamp: str, filename: str) -> Dict[str, Any]:
    """
    Revierte una mutación usando el backup.
    
    Args:
        backup_timestamp: Timestamp del backup
        filename: Nombre del archivo a revertir
        
    Returns:
        Resultado de la operación
    """
    backup_file = BACKUP_DIR / backup_timestamp / f"ORIGINAL_{filename}"
    
    if not backup_file.exists():
        return {
            "success": False,
            "error": f"Backup no encontrado: {backup_file}"
        }
    
    try:
        original_code = backup_file.read_text(encoding='utf-8')
        
        for patch_type, base_path in TARGET_MAPPINGS.items():
            target = PROJECT_ROOT / base_path / filename
            if target.exists() or patch_type == "python_function":
                target.parent.mkdir(parents=True, exist_ok=True)
                with open(target, 'w', encoding='utf-8') as f:
                    f.write(original_code)
                return {
                    "success": True,
                    "message": f"Revertido a versión anterior: {filename}",
                    "target": str(target)
                }
        
        return {
            "success": False,
            "error": "No se pudo determinar la ruta objetivo"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Error revirtiendo: {e}"
        }


def get_evolution_history(limit: int = 20) -> List[Dict[str, Any]]:
    """Obtiene el historial de evoluciones recientes."""
    evolution_log = BACKUP_DIR / "evolution_log.json"
    
    if not evolution_log.exists():
        return []
    
    try:
        log = json.load(open(evolution_log))
        return log[-limit:][::-1]
    except:
        return []


def count_pending_mutations() -> int:
    """Cuenta el número de mutaciones pendientes."""
    return len(list_mutations())
