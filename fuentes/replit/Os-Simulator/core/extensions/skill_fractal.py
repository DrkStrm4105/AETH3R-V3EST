"""
GENESIS AUTO-GENERATED SKILL
Name: fractal
Description: crea un comando 'fractal' que llene la memoria siguiendo la secuencia de fibonacci
Created: 2026-01-22 03:42:08
"""

SKILL_NAME = "fractal"
SKILL_DESCRIPTION = """crea un comando 'fractal' que llene la memoria siguiendo la secuencia de fibonacci"""
SKILL_AUTHOR = "genesis"
SKILL_CREATED = "2026-01-22 03:42:08"

def execute(args, kernel):
    """
    Fill kernel memory with Fibonacci sequence values as a fractal pattern.
    
    Args:
        args: List of command arguments (strings)
        kernel: Kernel agent with properties like memory
    
    Returns:
        String response to show in terminal
    """
    try:
        # Determine memory size from kernel if available, else default
        mem_size = getattr(kernel, 'memory_size', 100)
        # Generate Fibonacci sequence up to mem_size
        fib = [0, 1]
        while len(fib) < mem_size:
            fib.append(fib[-1] + fib[-2])
        # Fill kernel memory with Fibonacci sequence truncated to memory size
        if hasattr(kernel, 'memory'):
            for i in range(min(mem_size, len(kernel.memory))):
                kernel.memory[i] = fib[i]
            return f"Memory filled with Fibonacci sequence up to {mem_size} elements."
        else:
            return "Kernel has no memory attribute to fill."
    except Exception as e:
        return f"Error executing fractal command: {e}"

def register(kernel):
    """Register this command with the kernel."""
    kernel.register_command('fractal', execute)