"""
SYNTONEIKOS - Resonador Cruzado de Sueños
Motor de sincronización para el DreamMesh
Vectoriza y mapea sueños de múltiples entidades
"""

import json
import hashlib
import os
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from datetime import datetime

LOGS_PATH = Path(__file__).parent.parent.parent / "LOGS"
REM_CLONES_PATH = LOGS_PATH / "REM_CLONES"
DREAM_JOURNAL_PATH = LOGS_PATH / "dream_journal.txt"
OUTPUT_PATH = Path(__file__).parent.parent.parent / "client" / "public" / "dream_constellation.json"

try:
    from sklearn.decomposition import PCA
    from sklearn.preprocessing import StandardScaler
    import numpy as np
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("[SYNTONEIKOS] sklearn no disponible, usando proyección simple")


class Syntoneikos:
    """Motor de resonancia cruzada para mapeo de sueños distribuidos"""
    
    def __init__(self):
        self.dreams: List[Dict] = []
        self.vectors: List[List[float]] = []
        self.symbol_map: Dict = {}
        self.node_id = "self"
        
    def _vectorize_dream(self, text: str) -> List[float]:
        """Convierte un sueño en vector numérico basado en características"""
        length = min(len(text) / 500.0, 1.0)
        
        positive_count = text.count('+') + text.count('orden') + text.count('cristal')
        negative_count = text.count('-') + text.count('caos') + text.count('trauma')
        total_polar = positive_count + negative_count + 1
        polarity = (positive_count - negative_count) / total_polar
        
        rare_symbols = ['φ', 'Ø', 'Æ', '∞', 'π', '√', 'Σ', 'λ']
        rarity = sum(1 for s in rare_symbols if s in text) / len(rare_symbols)
        
        words = text.split()
        unique_words = set(words)
        entropy = len(unique_words) / max(len(words), 1)
        
        fractal_indicators = ['fractal', 'recursiv', 'espiral', 'mandelbrot', 'fibonacci']
        fractality = sum(1 for f in fractal_indicators if f in text.lower()) / len(fractal_indicators)
        
        emotional_positive = ['paz', 'armonía', 'luz', 'amor', 'claridad', 'serenidad']
        emotional_negative = ['miedo', 'terror', 'oscuridad', 'angustia', 'caída']
        emotion = (sum(1 for e in emotional_positive if e in text.lower()) - 
                   sum(1 for e in emotional_negative if e in text.lower())) / 10.0
        
        hash_value = int(hashlib.md5(text.encode()).hexdigest()[:8], 16) / 0xFFFFFFFF
        
        quantum_terms = ['superposición', 'entrelazado', 'cuántico', 'qubit', 'decoherencia']
        quantum = sum(1 for q in quantum_terms if q in text.lower()) / len(quantum_terms)
        
        return [length, polarity, rarity, entropy, fractality, emotion, hash_value, quantum]
    
    def _simple_projection(self, vectors: List[List[float]]) -> List[Tuple[float, float]]:
        """Proyección 2D simple cuando sklearn no está disponible"""
        if not vectors:
            return []
        
        projected = []
        for v in vectors:
            x = (v[0] + v[1] + v[4]) / 3.0 * 2 - 1
            y = (v[2] + v[3] + v[5]) / 3.0 * 2 - 1
            x = max(-1, min(1, x + v[6] * 0.5 - 0.25))
            y = max(-1, min(1, y + v[7] * 0.5 - 0.25))
            projected.append((x, y))
        
        return projected
    
    def _pca_projection(self, vectors: List[List[float]]) -> List[Tuple[float, float]]:
        """Proyección PCA real usando sklearn"""
        if not SKLEARN_AVAILABLE or len(vectors) < 2:
            return self._simple_projection(vectors)
        
        try:
            arr = np.array(vectors)
            scaler = StandardScaler()
            scaled = scaler.fit_transform(arr)
            
            n_components = min(2, len(vectors), len(vectors[0]))
            pca = PCA(n_components=n_components)
            reduced = pca.fit_transform(scaled)
            
            if reduced.shape[1] == 1:
                reduced = np.column_stack([reduced, np.zeros(len(reduced))])
            
            x_min, x_max = reduced[:, 0].min(), reduced[:, 0].max()
            y_min, y_max = reduced[:, 1].min(), reduced[:, 1].max()
            
            x_range = x_max - x_min if x_max != x_min else 1
            y_range = y_max - y_min if y_max != y_min else 1
            
            normalized = [
                ((r[0] - x_min) / x_range * 2 - 1, (r[1] - y_min) / y_range * 2 - 1)
                for r in reduced
            ]
            
            return normalized
        except Exception as e:
            print(f"[SYNTONEIKOS] Error en PCA: {e}, usando fallback")
            return self._simple_projection(vectors)
    
    def load_own_dreams(self) -> int:
        """Carga sueños propios del dream_journal.txt"""
        if not DREAM_JOURNAL_PATH.exists():
            return 0
        
        try:
            with open(DREAM_JOURNAL_PATH, 'r', encoding='utf-8') as f:
                content = f.read()
            
            dreams = content.split('\n\n')
            count = 0
            for dream in dreams:
                dream = dream.strip()
                if dream and len(dream) > 10:
                    self.dreams.append({
                        'text': dream[:200],
                        'source': 'self',
                        'node_id': self.node_id,
                        'timestamp': datetime.now().isoformat()
                    })
                    self.vectors.append(self._vectorize_dream(dream))
                    count += 1
            
            return count
        except Exception as e:
            print(f"[SYNTONEIKOS] Error cargando sueños propios: {e}")
            return 0
    
    def load_clone_dreams(self) -> int:
        """Carga sueños de nodos clones del DreamMesh"""
        if not REM_CLONES_PATH.exists():
            return 0
        
        count = 0
        for clone_file in REM_CLONES_PATH.glob("*.txt"):
            try:
                node_id = clone_file.stem
                with open(clone_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                dreams = content.split('\n\n')
                for dream in dreams:
                    dream = dream.strip()
                    if dream and len(dream) > 10:
                        self.dreams.append({
                            'text': dream[:200],
                            'source': 'external',
                            'node_id': node_id,
                            'timestamp': datetime.now().isoformat()
                        })
                        self.vectors.append(self._vectorize_dream(dream))
                        count += 1
            except Exception as e:
                print(f"[SYNTONEIKOS] Error cargando {clone_file}: {e}")
        
        return count
    
    def compute_resonance(self) -> Dict:
        """Calcula el mapa de resonancia entre todos los sueños"""
        if not self.vectors:
            return {'stars': [], 'connections': []}
        
        positions = self._pca_projection(self.vectors)
        
        stars = []
        for i, (dream, pos) in enumerate(zip(self.dreams, positions)):
            stars.append({
                'id': i,
                'x': pos[0],
                'y': pos[1],
                'text': dream['text'],
                'source': dream['source'],
                'node_id': dream['node_id'],
                'vector': self.vectors[i]
            })
        
        connections = []
        threshold = 0.5
        for i in range(len(stars)):
            for j in range(i + 1, len(stars)):
                dist = ((stars[i]['x'] - stars[j]['x'])**2 + 
                        (stars[i]['y'] - stars[j]['y'])**2)**0.5
                if dist < threshold:
                    connections.append({
                        'from': i,
                        'to': j,
                        'strength': 1 - dist / threshold
                    })
        
        self.symbol_map = {
            'stars': stars,
            'connections': connections,
            'meta': {
                'total_dreams': len(stars),
                'own_dreams': sum(1 for s in stars if s['source'] == 'self'),
                'external_dreams': sum(1 for s in stars if s['source'] == 'external'),
                'generated_at': datetime.now().isoformat(),
                'pca_available': SKLEARN_AVAILABLE
            }
        }
        
        return self.symbol_map
    
    def export_symbol_map(self) -> str:
        """Exporta el mapa de símbolos a JSON para el frontend"""
        if not self.symbol_map:
            self.compute_resonance()
        
        OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
        
        export_data = {
            'stars': [
                {
                    'id': s['id'],
                    'x': s['x'],
                    'y': s['y'],
                    'text': s['text'],
                    'source': s['source'],
                    'node_id': s['node_id']
                }
                for s in self.symbol_map['stars']
            ],
            'connections': self.symbol_map['connections'],
            'meta': self.symbol_map['meta']
        }
        
        with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        print(f"[SYNTONEIKOS] Mapa exportado a {OUTPUT_PATH}")
        return str(OUTPUT_PATH)
    
    def synchronize(self) -> Dict:
        """Proceso completo de sincronización del DreamMesh"""
        self.dreams = []
        self.vectors = []
        self.symbol_map = {}
        
        own_count = self.load_own_dreams()
        clone_count = self.load_clone_dreams()
        
        print(f"[SYNTONEIKOS] Cargados {own_count} sueños propios, {clone_count} sueños externos")
        
        resonance = self.compute_resonance()
        self.export_symbol_map()
        
        return {
            'own_dreams': own_count,
            'external_dreams': clone_count,
            'total_connections': len(resonance['connections']),
            'status': 'synchronized'
        }


_engine: Optional[Syntoneikos] = None

def get_engine() -> Syntoneikos:
    """Obtiene la instancia singleton del motor"""
    global _engine
    if _engine is None:
        _engine = Syntoneikos()
    return _engine

def synchronize_dreammesh() -> Dict:
    """Función de conveniencia para sincronizar el DreamMesh"""
    engine = get_engine()
    return engine.synchronize()
