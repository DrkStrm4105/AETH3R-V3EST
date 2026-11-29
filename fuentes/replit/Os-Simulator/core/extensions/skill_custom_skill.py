"""
GENESIS AUTO-GENERATED SKILL
Name: custom_skill
Description: [TREE]
Created: 2026-02-02 01:10:33
"""

SKILL_NAME = "custom_skill"
SKILL_DESCRIPTION = """[TREE]"""
SKILL_AUTHOR = "genesis"
SKILL_CREATED = "2026-02-02 01:10:33"

"""
TREE - Display a hierarchical tree of active processes

Poder: DETERMINISTA (Instrumento Puro)
Creado por: Poder Probabilístico (Genesis)
"""

def execute(args, kernel):
    """
    Generate a tree-like string representation of kernel processes hierarchy.
    Assumes each process may have a 'parent' key indicating its parent's pid.
    """
    try:
        processes = getattr(kernel, 'processes', {})
        # Build a parent->children mapping
        children_map = {}
        roots = []
        for pid, proc in processes.items():
            parent = proc.get('parent')
            if parent is None or parent not in processes:
                roots.append(pid)
            children_map.setdefault(parent, []).append(pid)

        lines = []
        def build_tree(pid, prefix=''):
            proc = processes.get(pid, {})
            name = proc.get('name', f"Process_{pid}")
            lines.append(f"{prefix}- {name} (PID:{pid})")
            kids = children_map.get(pid, [])
            for i, child_pid in enumerate(sorted(kids)):
                next_prefix = prefix + ("  " if i == len(kids)-1 else "| ")
                build_tree(child_pid, prefix + "  ")

        for root_pid in sorted(roots):
            build_tree(root_pid)

        if not lines:
            return "[TREE] No active processes found."
        return "[TREE]\n" + "\n".join(lines)
    except Exception as e:
        return f"[TREE] Error: {str(e)}"

def register(kernel):
    """Register this command with the kernel."""
    kernel.register_command('custom_skill', execute)