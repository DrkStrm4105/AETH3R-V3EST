"""
GENESIS: Dynamic Skill Loader for SistemaGPT
Allows hot-loading of new commands at runtime via plugin architecture.
"""

import os
import importlib.util
import traceback
import time
from typing import Dict, Callable, Any, Optional, List

EXTENSIONS_DIR = os.path.join(os.path.dirname(__file__), 'extensions')


class SkillLoader:
    """
    Dynamic skill loader that scans and loads Python plugins from core/extensions/
    Each plugin must have a register(kernel) function that registers commands.
    """
    
    _loaded_modules: Dict[str, Any] = {}
    _skill_metadata: Dict[str, Dict[str, Any]] = {}
    
    @classmethod
    def ensure_extensions_dir(cls):
        """Ensure the extensions directory exists."""
        if not os.path.exists(EXTENSIONS_DIR):
            os.makedirs(EXTENSIONS_DIR)
        init_file = os.path.join(EXTENSIONS_DIR, '__init__.py')
        if not os.path.exists(init_file):
            with open(init_file, 'w') as f:
                f.write('# Dynamic Extensions Package\n')
    
    @classmethod
    def load_extensions(cls, kernel) -> List[str]:
        """
        Scan and load all extensions from core/extensions/.
        Uses importlib to dynamically import each module.
        Calls register(kernel) on each module to inject commands.
        
        Args:
            kernel: The kernel instance to register commands to
            
        Returns:
            List of successfully loaded skill names
        """
        cls.ensure_extensions_dir()
        loaded = []
        
        for filename in os.listdir(EXTENSIONS_DIR):
            if filename.startswith('skill_') and filename.endswith('.py'):
                try:
                    skill_name = cls._load_extension(filename, kernel)
                    if skill_name:
                        loaded.append(skill_name)
                except Exception as e:
                    print(f"[GENESIS] Error loading {filename}: {e}")
                    traceback.print_exc()
        
        return loaded
    
    @classmethod
    def _load_extension(cls, filename: str, kernel) -> Optional[str]:
        """Load a single extension file and register its commands."""
        filepath = os.path.join(EXTENSIONS_DIR, filename)
        module_name = filename[:-3]  # Remove .py
        
        spec = importlib.util.spec_from_file_location(module_name, filepath)
        if spec is None or spec.loader is None:
            return None
        
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        # Store module reference
        cls._loaded_modules[module_name] = module
        
        # Call register(kernel) if it exists
        if hasattr(module, 'register'):
            module.register(kernel)
            
            # Extract metadata
            skill_name = getattr(module, 'SKILL_NAME', module_name.replace('skill_', ''))
            cls._skill_metadata[skill_name] = {
                'description': getattr(module, 'SKILL_DESCRIPTION', 'No description'),
                'author': getattr(module, 'SKILL_AUTHOR', 'genesis'),
                'created': getattr(module, 'SKILL_CREATED', 'unknown'),
                'filepath': filepath,
                'module_name': module_name
            }
            
            return skill_name
        
        return None
    
    @classmethod
    def reload(cls, kernel) -> List[str]:
        """
        Reload all extensions. Call this after adding new skills.
        
        Args:
            kernel: The kernel instance to register commands to
            
        Returns:
            List of loaded skill names
        """
        # Clear loaded modules
        cls._loaded_modules.clear()
        cls._skill_metadata.clear()
        
        return cls.load_extensions(kernel)
    
    @classmethod
    def reload_single(cls, skill_name: str, kernel) -> bool:
        """Reload a specific skill by name."""
        filename = f"skill_{skill_name}.py"
        filepath = os.path.join(EXTENSIONS_DIR, filename)
        
        if not os.path.exists(filepath):
            return False
        
        try:
            result = cls._load_extension(filename, kernel)
            return result is not None
        except Exception as e:
            print(f"[GENESIS] Error reloading {skill_name}: {e}")
            return False
    
    @classmethod
    def list_skills(cls) -> Dict[str, Dict[str, Any]]:
        """Return all loaded skills with their metadata."""
        return cls._skill_metadata.copy()
    
    @classmethod
    def get_skill_count(cls) -> int:
        """Return the number of loaded skills."""
        return len(cls._skill_metadata)


def create_skill_file(skill_name: str, code: str, description: str = '') -> Dict[str, Any]:
    """
    Create a new skill file and return info.
    
    Args:
        skill_name: Name of the skill (command name)
        code: Python code for the skill (must include execute and register functions)
        description: Human-readable description
    
    Returns:
        Dict with success status and file path
    """
    SkillLoader.ensure_extensions_dir()
    
    timestamp = int(time.time())
    safe_name = ''.join(c if c.isalnum() or c == '_' else '_' for c in skill_name.lower())
    filename = f"skill_{safe_name}.py"
    filepath = os.path.join(EXTENSIONS_DIR, filename)
    
    # Add metadata header
    header = f'''"""
GENESIS AUTO-GENERATED SKILL
Name: {skill_name}
Description: {description}
Created: {time.strftime('%Y-%m-%d %H:%M:%S')}
"""

SKILL_NAME = "{safe_name}"
SKILL_DESCRIPTION = """{description}"""
SKILL_AUTHOR = "genesis"
SKILL_CREATED = "{time.strftime('%Y-%m-%d %H:%M:%S')}"

'''
    
    full_code = header + code
    
    try:
        with open(filepath, 'w') as f:
            f.write(full_code)
        
        return {
            'success': True,
            'skill_name': safe_name,
            'filepath': filepath,
            'message': f'Skill "{safe_name}" saved to {filepath}'
        }
    except Exception as e:
        return {
            'success': False,
            'skill_name': safe_name,
            'error': str(e),
            'message': f'Failed to create skill: {e}'
        }


# Initialize directory on import
SkillLoader.ensure_extensions_dir()
