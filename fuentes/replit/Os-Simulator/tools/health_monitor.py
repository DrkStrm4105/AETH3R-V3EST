#!/usr/bin/env python3
"""
Health Monitor - Herramienta de monitoreo para Flask y puertos
SistemaGPT v2.0

Uso:
  python tools/health_monitor.py          # Ejecutar una vez
  python tools/health_monitor.py --watch  # Monitoreo continuo
  python tools/health_monitor.py --restart # Reiniciar Flask si está caído
"""

import subprocess
import sys
import time
import socket
import json
from datetime import datetime

PORTS = {
    5000: "Express (Frontend)",
    5001: "Flask (Backend)"
}

FLASK_ENDPOINTS = [
    ("/cmd", "POST", {"command": "tick"}, "Kernel Command"),
    ("/aeth3r/status", "GET", None, "Æth3R Status"),
    ("/qml/status", "GET", None, "QML Status"),
]

EXPRESS_ENDPOINTS = [
    ("/", "GET", None, "Frontend Home"),
    ("/api/algorithms", "GET", None, "Marketplace API"),
    ("/api/categories", "GET", None, "Categories API"),
]

class HealthMonitor:
    def __init__(self):
        self.results = []
        
    def check_port(self, port: int) -> bool:
        """Verificar si un puerto está abierto"""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(2)
                result = s.connect_ex(('localhost', port))
                return result == 0
        except Exception:
            return False
    
    def check_endpoint(self, port: int, path: str, method: str, data: dict = None) -> tuple:
        """Verificar un endpoint HTTP"""
        import urllib.request
        import urllib.error
        
        url = f"http://localhost:{port}{path}"
        try:
            if method == "POST" and data:
                req = urllib.request.Request(
                    url,
                    data=json.dumps(data).encode(),
                    headers={"Content-Type": "application/json"},
                    method="POST"
                )
            else:
                req = urllib.request.Request(url, method=method)
            
            with urllib.request.urlopen(req, timeout=5) as response:
                status = response.status
                return True, status
        except urllib.error.HTTPError as e:
            return False, e.code
        except Exception as e:
            return False, str(e)[:50]
    
    def get_process_info(self, port: int) -> str:
        """Obtener información del proceso en un puerto"""
        try:
            result = subprocess.run(
                ["lsof", "-i", f":{port}", "-t"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0 and result.stdout.strip():
                pids = result.stdout.strip().split('\n')
                return f"PIDs: {', '.join(pids)}"
            return "No process"
        except Exception:
            return "Unknown"
    
    def restart_flask(self) -> bool:
        """Intentar reiniciar Flask"""
        print("⚡ Intentando reiniciar Flask...")
        try:
            subprocess.run(
                ["pkill", "-f", "python.*app.py"],
                capture_output=True,
                timeout=5
            )
            time.sleep(1)
            subprocess.Popen(
                ["python", "app.py"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True
            )
            time.sleep(3)
            if self.check_port(5001):
                print("✅ Flask reiniciado exitosamente")
                return True
            else:
                print("❌ Flask no pudo reiniciar")
                return False
        except Exception as e:
            print(f"❌ Error al reiniciar: {e}")
            return False
    
    def run_health_check(self) -> dict:
        """Ejecutar verificación completa de salud"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"\n{'='*60}")
        print(f"🔍 HEALTH CHECK - {timestamp}")
        print(f"{'='*60}\n")
        
        results = {
            "timestamp": timestamp,
            "ports": {},
            "flask_endpoints": {},
            "express_endpoints": {},
            "overall_status": "OK"
        }
        
        print("📡 PUERTOS:")
        print("-" * 40)
        for port, name in PORTS.items():
            is_open = self.check_port(port)
            process_info = self.get_process_info(port) if is_open else "N/A"
            status = "✅ OPEN" if is_open else "❌ CLOSED"
            print(f"  Port {port} ({name}): {status}")
            if is_open:
                print(f"    └─ {process_info}")
            results["ports"][port] = {
                "name": name,
                "open": is_open,
                "process": process_info
            }
            if not is_open:
                results["overall_status"] = "DEGRADED"
        
        print(f"\n🐍 FLASK ENDPOINTS (:{5001}):")
        print("-" * 40)
        flask_ok = self.check_port(5001)
        if flask_ok:
            for path, method, data, name in FLASK_ENDPOINTS:
                success, status = self.check_endpoint(5001, path, method, data)
                icon = "✅" if success else "❌"
                print(f"  {icon} {method} {path}: {status}")
                results["flask_endpoints"][path] = {
                    "name": name,
                    "success": success,
                    "status": status
                }
                if not success:
                    results["overall_status"] = "DEGRADED"
        else:
            print("  ⚠️  Flask no está corriendo")
            results["overall_status"] = "CRITICAL"
        
        print(f"\n⚡ EXPRESS ENDPOINTS (:{5000}):")
        print("-" * 40)
        express_ok = self.check_port(5000)
        if express_ok:
            for path, method, data, name in EXPRESS_ENDPOINTS:
                success, status = self.check_endpoint(5000, path, method, data)
                icon = "✅" if success else "❌"
                print(f"  {icon} {method} {path}: {status}")
                results["express_endpoints"][path] = {
                    "name": name,
                    "success": success,
                    "status": status
                }
                if not success:
                    results["overall_status"] = "DEGRADED"
        else:
            print("  ⚠️  Express no está corriendo")
            results["overall_status"] = "CRITICAL"
        
        status_color = {
            "OK": "🟢",
            "DEGRADED": "🟡", 
            "CRITICAL": "🔴"
        }
        print(f"\n{'='*60}")
        print(f"{status_color.get(results['overall_status'], '⚪')} ESTADO GENERAL: {results['overall_status']}")
        print(f"{'='*60}\n")
        
        return results
    
    def watch(self, interval: int = 30):
        """Monitoreo continuo"""
        print("🔄 Modo WATCH activado (Ctrl+C para salir)")
        print(f"   Intervalo: {interval} segundos\n")
        
        try:
            while True:
                results = self.run_health_check()
                
                if results["overall_status"] == "CRITICAL":
                    if not self.check_port(5001):
                        print("\n⚠️  Flask caído detectado!")
                        self.restart_flask()
                
                time.sleep(interval)
        except KeyboardInterrupt:
            print("\n\n👋 Monitoreo detenido")


def main():
    monitor = HealthMonitor()
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "--watch":
            interval = int(sys.argv[2]) if len(sys.argv) > 2 else 30
            monitor.watch(interval)
        elif sys.argv[1] == "--restart":
            if not monitor.check_port(5001):
                monitor.restart_flask()
            else:
                print("✅ Flask ya está corriendo")
        elif sys.argv[1] == "--json":
            results = monitor.run_health_check()
            print(json.dumps(results, indent=2))
    else:
        monitor.run_health_check()


if __name__ == "__main__":
    main()
