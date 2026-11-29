"""
SistemaGPT - Memoria SQLite
Persiste eventos ternarios del kernel
"""
import sqlite3
import json
import time
from typing import Dict, Any, List
from pathlib import Path

class MemoriaTernaria:
    """SQLite memory for ternary kernel events"""
    
    def __init__(self, db_path: str = "data/memoria.db"):
        self.db_path = db_path
        Path("data").mkdir(exist_ok=True)
        self._init_db()
    
    def _init_db(self):
        """Initialize database schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS eventos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL NOT NULL,
                tipo TEXT NOT NULL,
                contenido TEXT NOT NULL,
                entropia_ternaria REAL DEFAULT 0
            )
        """)
        
        conn.commit()
        conn.close()
    
    def log_evento(self, tipo: str, contenido: Dict[str, Any], entropia: float = 0) -> int:
        """
        Log a kernel event.
        
        Args:
            tipo: Event type (COMMAND, TRANSITION, GLITCH, etc.)
            contenido: Event data as dict
            entropia: Current ternary entropy level (0-100)
            
        Returns:
            int: The ID of the inserted event
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO eventos (timestamp, tipo, contenido, entropia_ternaria)
            VALUES (?, ?, ?, ?)
        """, (
            time.time(),
            tipo,
            json.dumps(contenido),
            entropia
        ))
        
        event_id = cursor.lastrowid if cursor.lastrowid is not None else 0
        conn.commit()
        conn.close()
        
        return event_id
    
    def get_recent_eventos(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Retrieve recent events"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, timestamp, tipo, contenido, entropia_ternaria
            FROM eventos
            ORDER BY id DESC
            LIMIT ?
        """, (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [
            {
                'id': row[0],
                'timestamp': row[1],
                'tipo': row[2],
                'contenido': json.loads(row[3]),
                'entropia': row[4]
            }
            for row in rows
        ]
    
    def get_entropy_timeline(self, limit: int = 100) -> List[tuple]:
        """Get entropy evolution over time"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT timestamp, entropia_ternaria
            FROM eventos
            ORDER BY id DESC
            LIMIT ?
        """, (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return rows
    
    def clear_old_eventos(self, days: int = 7):
        """Clear events older than N days"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cutoff = time.time() - (days * 86400)
        cursor.execute("DELETE FROM eventos WHERE timestamp < ?", (cutoff,))
        
        conn.commit()
        conn.close()
