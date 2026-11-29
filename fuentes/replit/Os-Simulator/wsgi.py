#!/usr/bin/env python
"""
Æth3R-OS Web Server - Archivo de arranque
Ejecutar: python wsgi.py

Inicia el servidor Flask en el puerto 8080 con la interfaz web Cyberpunk.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from aeth3r_os.BRIDGE.api import app, get_system

def main():
    print("=" * 60)
    print("🌌 Æth3R-OS WEB SERVER")
    print("=" * 60)
    print()
    
    system = get_system()
    
    print()
    print("╔════════════════════════════════════════════════════════╗")
    print("║  Servidor listo en: http://0.0.0.0:8080                ║")
    print("║  Interfaz web:      http://localhost:8080              ║")
    print("╠════════════════════════════════════════════════════════╣")
    print("║  Rutas disponibles:                                    ║")
    print("║    /              - Terminal web Cyberpunk             ║")
    print("║    /api/command   - API POST para comandos             ║")
    print("║    /api/status    - API GET estado del sistema         ║")
    print("╚════════════════════════════════════════════════════════╝")
    print()
    
    app.run(host='0.0.0.0', port=8080, debug=False, threaded=True)

if __name__ == '__main__':
    main()
