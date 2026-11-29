"""
Genesis Architect - Auto-DevOps Module
Sistema autopoyético de auto-modificación para Æth3R-OS
"""

import os
import subprocess
import sys
from typing import Dict, List, Optional, Tuple
from pathlib import Path


class GenesisArchitect:
    """
    Capacidad divina de auto-modificación del sistema.
    Permite a Æth3R-OS modificarse a sí mismo.
    """
    
    def __init__(self, root_path: str = "."):
        self.root_path = Path(root_path).resolve()
        self.history: List[Dict] = []
        self.protected_paths = [
            ".git",
            "node_modules",
            "__pycache__",
            ".replit",
            "replit.nix"
        ]
        self.substrate_root = (self.root_path / "aeth3r_os").resolve()

    def _is_substrate(self, target: Path) -> bool:
        """Verifica si un path cae dentro del sustrato congelado aeth3r_os/ (directiva D3)."""
        try:
            target.resolve().relative_to(self.substrate_root)
            return True
        except ValueError:
            return False
    
    def _log_action(self, action: str, path: str, success: bool, details: str = ""):
        """Registra acciones en el historial"""
        self.history.append({
            "action": action,
            "path": path,
            "success": success,
            "details": details[:500]
        })
    
    def _is_protected(self, path: str) -> bool:
        """Verifica si una ruta está protegida contra modificación."""
        for protected in self.protected_paths:
            if protected in path:
                return True
        critical_paths = ["/etc", "/usr", "/bin", "/sbin", "/var", "/boot", "/root"]
        for critical in critical_paths:
            if path.startswith(critical):
                return True
        return False
    
    def _validate_path(self, path: str) -> Tuple[bool, str, Optional[Path]]:
        """
        Validates a path for safe access within the project.
        Enforces protection rules and prevents directory traversal attacks.
        
        Returns:
            (is_valid, error_message, resolved_path)
        """
        try:
            if path.startswith('/'):
                target = Path(path).resolve()
            else:
                target = (self.root_path / path).resolve()
            
            try:
                target.relative_to(self.root_path)
            except ValueError:
                self._log_action("path_access", path, False, "External path access BLOCKED")
                return False, "Access denied: Path outside project root", None
            
            if self._is_protected(str(target)):
                self._log_action("path_access", path, False, "Protected path access BLOCKED")
                return False, f"Access denied: Protected path {path}", None
            
            return True, "", target
            
        except Exception as e:
            return False, f"Invalid path: {str(e)}", None
    
    def list_files(self, path: str = ".", max_depth: int = 3) -> Dict:
        """
        Devuelve el árbol de directorios del sistema.
        
        Args:
            path: Ruta relativa desde la raíz
            max_depth: Profundidad máxima del árbol
        
        Returns:
            Dict con estructura del árbol
        """
        try:
            # Validar path traversal
            is_valid, error_msg, target = self._validate_path(path)
            if not is_valid or target is None:
                return {"error": error_msg or "Invalid path"}
            
            if not target.exists():
                return {"error": f"Path not found: {path}"}
            
            def build_tree(current_path: Path, depth: int) -> Dict:
                if depth > max_depth:
                    return {"...": "max depth reached"}
                
                result = {}
                try:
                    items = sorted(current_path.iterdir())
                    for item in items[:100]:
                        if self._is_protected(str(item)):
                            continue
                        
                        if item.is_dir():
                            result[f"📁 {item.name}"] = build_tree(item, depth + 1)
                        else:
                            size = item.stat().st_size
                            result[f"📄 {item.name}"] = f"{size} bytes"
                except PermissionError:
                    result["error"] = "Permission denied"
                
                return result
            
            tree = build_tree(target, 0)
            self._log_action("list_files", path, True, f"Listed {len(tree)} items")
            return {"path": str(target), "tree": tree}
            
        except Exception as e:
            self._log_action("list_files", path, False, str(e))
            return {"error": str(e)}
    
    def read_file(self, path: str) -> Dict:
        """
        Lee el contenido de cualquier archivo del proyecto.
        
        Args:
            path: Ruta relativa al archivo
        
        Returns:
            Dict con contenido o error
        """
        try:
            # Validar path traversal
            is_valid, error_msg, target = self._validate_path(path)
            if not is_valid or target is None:
                return {"error": error_msg or "Invalid path"}
            
            if not target.exists():
                return {"error": f"File not found: {path}"}
            
            if not target.is_file():
                return {"error": f"Not a file: {path}"}
            
            size = target.stat().st_size
            if size > 100000:  # 100KB limit
                return {"error": f"File too large: {size} bytes (max 100KB)"}
            
            content = target.read_text(encoding='utf-8', errors='replace')
            lines = content.count('\n') + 1
            
            self._log_action("read_file", path, True, f"Read {lines} lines")
            
            return {
                "path": str(target),
                "content": content,
                "lines": lines,
                "size": size
            }
            
        except Exception as e:
            self._log_action("read_file", path, False, str(e))
            return {"error": str(e)}
    
    def write_file(self, path: str, content: str, create_dirs: bool = True,
                   allow_substrate: bool = False) -> Dict:
        """
        CREA o SOBRESCRIBE archivos (La capacidad divina).
        
        Args:
            path: Ruta relativa del archivo
            content: Contenido a escribir
            create_dirs: Crear directorios padre si no existen
            allow_substrate: Permitir escritura dentro de aeth3r_os/ (sustrato
                congelado, directiva D3). Default False: escribir en el sustrato
                exige este flag explícito.
        
        Returns:
            Dict con resultado
        """
        try:
            # Validar path traversal (incluye check de protección)
            is_valid, error_msg, target = self._validate_path(path)
            if not is_valid or target is None:
                return {"error": error_msg or "Invalid path"}
            
            if self._is_substrate(target) and not allow_substrate:
                self._log_action("write_file", path, False, "Substrate write BLOCKED (D3)")
                return {"error": "Access denied: aeth3r_os/ es sustrato congelado (D3). "
                                 "Usa allow_substrate=True para forzar."}
            
            if create_dirs:
                target.parent.mkdir(parents=True, exist_ok=True)
            
            existed = target.exists()
            target.write_text(content, encoding='utf-8')
            
            action = "overwritten" if existed else "created"
            lines = content.count('\n') + 1
            
            self._log_action("write_file", path, True, f"{action} {lines} lines")
            
            return {
                "success": True,
                "path": str(target),
                "action": action,
                "lines": lines,
                "size": len(content.encode('utf-8'))
            }
            
        except Exception as e:
            self._log_action("write_file", path, False, str(e))
            return {"error": str(e)}
    
    def execute_shell(self, command: str, timeout: int = 30) -> Dict:
        """
        Executes a shell command with strict security restrictions.
        Only allowlisted commands are permitted. All path arguments must be within project.
        
        Args:
            command: Command to execute (only safe, allowlisted commands)
            timeout: Maximum time in seconds (default 30, max 60)
        
        Returns:
            Dict with stdout, stderr and exit code
        """
        import shlex
        
        ALLOWED_COMMANDS = {'pwd', 'date', 'whoami'}
        
        try:
            timeout = min(timeout, 60)
            
            try:
                cmd_parts = shlex.split(command)
            except ValueError as e:
                return {"error": f"Invalid command syntax: {e}"}
            
            if not cmd_parts:
                return {"error": "Empty command"}
            
            base_cmd = cmd_parts[0].split('/')[-1]
            if base_cmd not in ALLOWED_COMMANDS:
                self._log_action("execute_shell", command[:50], False, f"Not in allowlist: {base_cmd}")
                return {"error": f"Command not allowed: {base_cmd}. Allowed: {', '.join(sorted(ALLOWED_COMMANDS))}"}
            
            if len(cmd_parts) > 1:
                self._log_action("execute_shell", command[:50], False, "No arguments allowed")
                return {"error": f"Command '{base_cmd}' does not accept any arguments"}
            
            result = subprocess.run(
                cmd_parts,
                shell=False,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=str(self.root_path)
            )
            
            success = result.returncode == 0
            self._log_action("execute_shell", command[:50], success, result.stdout[:200])
            
            return {
                "success": success,
                "stdout": result.stdout[-5000:],
                "stderr": result.stderr[-2000:],
                "return_code": result.returncode
            }
            
        except subprocess.TimeoutExpired:
            self._log_action("execute_shell", command[:50], False, "Timeout")
            return {"error": f"Command timed out after {timeout}s"}
        except Exception as e:
            self._log_action("execute_shell", command[:50], False, str(e))
            return {"error": str(e)}
    
    def install_package(self, package_name: str) -> Dict:
        """
        Usa pip para instalar librerías.
        
        Args:
            package_name: Nombre del paquete pip
        
        Returns:
            Dict con resultado de instalación
        """
        try:
            if not package_name.replace('-', '').replace('_', '').replace('.', '').isalnum():
                return {"error": "Invalid package name"}
            
            result = subprocess.run(
                [sys.executable, '-m', 'pip', 'install', package_name],
                capture_output=True,
                text=True,
                timeout=120
            )
            
            success = result.returncode == 0
            self._log_action("install_package", package_name, success, result.stdout[:200])
            
            return {
                "success": success,
                "package": package_name,
                "output": result.stdout[-2000:],
                "errors": result.stderr[-1000:] if result.stderr else None
            }
            
        except subprocess.TimeoutExpired:
            return {"error": "Installation timed out"}
        except Exception as e:
            self._log_action("install_package", package_name, False, str(e))
            return {"error": str(e)}
    
    def get_history(self, limit: int = 20) -> List[Dict]:
        """Devuelve el historial de acciones"""
        return self.history[-limit:]
    
    def delete_file(self, path: str, allow_substrate: bool = False) -> Dict:
        """
        Elimina un archivo (con confirmación implícita).
        
        Args:
            path: Ruta del archivo a eliminar
            allow_substrate: Permitir borrado dentro de aeth3r_os/ (sustrato
                congelado, directiva D3). Default False: borrar del sustrato
                exige este flag explícito.
        
        Returns:
            Dict con resultado
        """
        try:
            # Validar path traversal (incluye check de protección)
            is_valid, error_msg, target = self._validate_path(path)
            if not is_valid or target is None:
                return {"error": error_msg or "Invalid path"}
            
            if self._is_substrate(target) and not allow_substrate:
                self._log_action("delete_file", path, False, "Substrate delete BLOCKED (D3)")
                return {"error": "Access denied: aeth3r_os/ es sustrato congelado (D3). "
                                 "Usa allow_substrate=True para forzar."}
            
            if not target.exists():
                return {"error": f"File not found: {path}"}
            
            if target.is_dir():
                return {"error": "Cannot delete directories. Use shell for rmdir."}
            
            target.unlink()
            self._log_action("delete_file", path, True, "Deleted")
            
            return {"success": True, "deleted": str(target)}
            
        except Exception as e:
            self._log_action("delete_file", path, False, str(e))
            return {"error": str(e)}


# Singleton instance
_architect_instance = None

def get_architect() -> GenesisArchitect:
    """Obtiene la instancia singleton del Architect"""
    global _architect_instance
    if _architect_instance is None:
        _architect_instance = GenesisArchitect()
    return _architect_instance
