"""
HYPERNAV - Motor de Navegación Multidimensional
Explora espacios de datos cuánticos en múltiples dimensiones
Proyecta datos N-dimensionales a 2D/3D con controles interactivos
"""

import json
import math
import hashlib
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from datetime import datetime

OUTPUT_PATH = Path(__file__).parent.parent.parent / "client" / "public" / "hypernav_state.json"

try:
    from sklearn.decomposition import PCA
    from sklearn.manifold import TSNE
    from sklearn.preprocessing import StandardScaler
    import numpy as np
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False


class HyperNavEngine:
    """Motor de navegación en espacios de datos multidimensionales"""
    
    def __init__(self):
        self.data_points: List[Dict] = []
        self.raw_vectors: List[List[float]] = []
        self.projections: Dict[str, List[Tuple[float, ...]]] = {}
        self.current_dimension = 3
        self.rotation = [0.0, 0.0, 0.0, 0.0]
        self.zoom = 1.0
        self.selected_axes = [0, 1, 2]
        
    def add_data_point(self, vector: List[float], metadata: Dict = None) -> int:
        """Añade un punto de datos al espacio"""
        point_id = len(self.data_points)
        self.data_points.append({
            'id': point_id,
            'vector': vector,
            'dimensions': len(vector),
            'metadata': metadata or {},
            'hash': hashlib.md5(str(vector).encode()).hexdigest()[:8]
        })
        self.raw_vectors.append(vector)
        return point_id
    
    def _normalize_vectors(self, vectors: List[List[float]]) -> List[List[float]]:
        """Normaliza los vectores para proyección"""
        if not vectors:
            return []
        
        max_dim = max(len(v) for v in vectors)
        padded = []
        for v in vectors:
            if len(v) < max_dim:
                v = v + [0.0] * (max_dim - len(v))
            padded.append(v)
        
        if SKLEARN_AVAILABLE:
            arr = np.array(padded)
            scaler = StandardScaler()
            return scaler.fit_transform(arr).tolist()
        
        result = []
        for v in padded:
            magnitude = math.sqrt(sum(x*x for x in v)) or 1
            result.append([x / magnitude for x in v])
        return result
    
    def project_to_2d(self, method: str = 'pca') -> List[Tuple[float, float]]:
        """Proyecta los datos a 2D"""
        if not self.raw_vectors:
            return []
        
        normalized = self._normalize_vectors(self.raw_vectors)
        
        if SKLEARN_AVAILABLE and len(normalized) >= 2:
            try:
                arr = np.array(normalized)
                if method == 'tsne' and len(normalized) >= 5:
                    reducer = TSNE(n_components=2, perplexity=min(30, len(normalized)-1), random_state=42)
                else:
                    reducer = PCA(n_components=2)
                reduced = reducer.fit_transform(arr)
                
                x_min, x_max = reduced[:, 0].min(), reduced[:, 0].max()
                y_min, y_max = reduced[:, 1].min(), reduced[:, 1].max()
                x_range = (x_max - x_min) or 1
                y_range = (y_max - y_min) or 1
                
                return [
                    ((r[0] - x_min) / x_range * 2 - 1, (r[1] - y_min) / y_range * 2 - 1)
                    for r in reduced
                ]
            except Exception:
                pass
        
        return [(v[0] if len(v) > 0 else 0, v[1] if len(v) > 1 else 0) for v in normalized]
    
    def project_to_3d(self, method: str = 'pca') -> List[Tuple[float, float, float]]:
        """Proyecta los datos a 3D"""
        if not self.raw_vectors:
            return []
        
        normalized = self._normalize_vectors(self.raw_vectors)
        
        if SKLEARN_AVAILABLE and len(normalized) >= 3:
            try:
                arr = np.array(normalized)
                n_components = min(3, arr.shape[1], len(normalized))
                reducer = PCA(n_components=n_components)
                reduced = reducer.fit_transform(arr)
                
                if reduced.shape[1] < 3:
                    padding = np.zeros((reduced.shape[0], 3 - reduced.shape[1]))
                    reduced = np.hstack([reduced, padding])
                
                for i in range(3):
                    col = reduced[:, i]
                    min_val, max_val = col.min(), col.max()
                    range_val = (max_val - min_val) or 1
                    reduced[:, i] = (col - min_val) / range_val * 2 - 1
                
                return [(r[0], r[1], r[2]) for r in reduced]
            except Exception:
                pass
        
        return [
            (v[0] if len(v) > 0 else 0, 
             v[1] if len(v) > 1 else 0, 
             v[2] if len(v) > 2 else 0) 
            for v in normalized
        ]
    
    def project_to_4d(self) -> List[Tuple[float, float, float, float]]:
        """Proyecta los datos a 4D (para visualización con tiempo/color)"""
        if not self.raw_vectors:
            return []
        
        normalized = self._normalize_vectors(self.raw_vectors)
        
        if SKLEARN_AVAILABLE and len(normalized) >= 4:
            try:
                arr = np.array(normalized)
                n_components = min(4, arr.shape[1], len(normalized))
                reducer = PCA(n_components=n_components)
                reduced = reducer.fit_transform(arr)
                
                if reduced.shape[1] < 4:
                    padding = np.zeros((reduced.shape[0], 4 - reduced.shape[1]))
                    reduced = np.hstack([reduced, padding])
                
                for i in range(4):
                    col = reduced[:, i]
                    min_val, max_val = col.min(), col.max()
                    range_val = (max_val - min_val) or 1
                    reduced[:, i] = (col - min_val) / range_val * 2 - 1
                
                return [(r[0], r[1], r[2], r[3]) for r in reduced]
            except Exception:
                pass
        
        return [
            (v[0] if len(v) > 0 else 0, 
             v[1] if len(v) > 1 else 0, 
             v[2] if len(v) > 2 else 0,
             v[3] if len(v) > 3 else 0) 
            for v in normalized
        ]
    
    def rotate_4d(self, point: Tuple[float, float, float, float], 
                  angle_xw: float, angle_yw: float, angle_zw: float) -> Tuple[float, float, float, float]:
        """Rota un punto 4D en los planos XW, YW, ZW"""
        x, y, z, w = point
        
        cos_xw, sin_xw = math.cos(angle_xw), math.sin(angle_xw)
        x_new = x * cos_xw - w * sin_xw
        w_new = x * sin_xw + w * cos_xw
        x, w = x_new, w_new
        
        cos_yw, sin_yw = math.cos(angle_yw), math.sin(angle_yw)
        y_new = y * cos_yw - w * sin_yw
        w_new = y * sin_yw + w * cos_yw
        y, w = y_new, w_new
        
        cos_zw, sin_zw = math.cos(angle_zw), math.sin(angle_zw)
        z_new = z * cos_zw - w * sin_zw
        w_new = z * sin_zw + w * cos_zw
        z, w = z_new, w_new
        
        return (x, y, z, w)
    
    def project_4d_to_3d(self, point_4d: Tuple[float, float, float, float], 
                         distance: float = 2.0) -> Tuple[float, float, float]:
        """Proyecta un punto 4D a 3D usando proyección estereográfica"""
        x, y, z, w = point_4d
        
        factor = distance / (distance - w) if distance != w else 1.0
        factor = max(0.1, min(5.0, factor))
        
        return (x * factor, y * factor, z * factor)
    
    def load_system_data(self) -> int:
        """Carga datos del sistema para navegación"""
        try:
            state_file = Path(__file__).parent.parent / "data" / "system_state.json"
            if state_file.exists():
                with open(state_file, 'r') as f:
                    state = json.load(f)
                
                s0 = state.get('s0', {})
                symbols = s0.get('symbols', [])
                resonance = s0.get('resonance', 0)
                stress = state.get('stress', 0)
                
                vector = [
                    resonance,
                    stress,
                    symbols.count('+1') / max(len(symbols), 1),
                    symbols.count('-1') / max(len(symbols), 1),
                    symbols.count('Ø') / max(len(symbols), 1),
                    len(symbols) / 100.0,
                    s0.get('autopoiesis', {}).get('creation_rate', 0),
                    s0.get('autopoiesis', {}).get('decay_rate', 0)
                ]
                
                self.add_data_point(vector, {
                    'type': 'system_state',
                    'timestamp': datetime.now().isoformat(),
                    'resonance': resonance,
                    'stress': stress
                })
                return 1
        except Exception as e:
            print(f"[HYPERNAV] Error cargando datos del sistema: {e}")
        return 0
    
    def load_memory_vectors(self) -> int:
        """Carga vectores de la memoria del sistema"""
        count = 0
        try:
            memory_file = Path(__file__).parent.parent / "data" / "memoria.db"
            import sqlite3
            if memory_file.exists():
                conn = sqlite3.connect(str(memory_file))
                cursor = conn.cursor()
                cursor.execute("SELECT hash, token, resonance FROM crystal_memory ORDER BY id DESC LIMIT 50")
                for row in cursor.fetchall():
                    hash_val, token, resonance = row
                    vector = [
                        resonance or 0,
                        len(token) / 100.0 if token else 0,
                        hash(hash_val) % 1000 / 1000.0 if hash_val else 0,
                        0.5, 0.5, 0.5, 0.5, 0.5
                    ]
                    self.add_data_point(vector, {
                        'type': 'memory',
                        'hash': hash_val,
                        'token': token[:30] if token else ''
                    })
                    count += 1
                conn.close()
        except Exception as e:
            print(f"[HYPERNAV] Error cargando memorias: {e}")
        return count
    
    def generate_sample_data(self, count: int = 30) -> int:
        """Genera datos de muestra para demostración"""
        import random
        for i in range(count):
            t = i / count * math.pi * 2
            
            x = math.sin(t * 2) * 0.8
            y = math.cos(t * 3) * 0.7
            z = math.sin(t * 1.5) * math.cos(t) * 0.6
            w = math.cos(t * 2.5) * 0.5
            
            noise = [random.uniform(-0.1, 0.1) for _ in range(4)]
            
            vector = [
                x + noise[0],
                y + noise[1],
                z + noise[2],
                w + noise[3],
                math.sin(t * 4) * 0.4,
                math.cos(t * 5) * 0.3,
                random.uniform(-0.5, 0.5),
                random.uniform(-0.5, 0.5)
            ]
            
            self.add_data_point(vector, {
                'type': 'sample',
                'index': i,
                'phase': t
            })
        
        return count
    
    def get_navigation_state(self) -> Dict:
        """Obtiene el estado actual de navegación"""
        proj_2d = self.project_to_2d()
        proj_3d = self.project_to_3d()
        proj_4d = self.project_to_4d()
        
        rotated_4d = [
            self.rotate_4d(p, self.rotation[0], self.rotation[1], self.rotation[2])
            for p in proj_4d
        ]
        proj_4d_to_3d = [self.project_4d_to_3d(p) for p in rotated_4d]
        
        return {
            'points': [{
                'id': p['id'],
                'metadata': p['metadata'],
                'dimensions': p['dimensions'],
                'proj_2d': proj_2d[i] if i < len(proj_2d) else (0, 0),
                'proj_3d': proj_3d[i] if i < len(proj_3d) else (0, 0, 0),
                'proj_4d': proj_4d[i] if i < len(proj_4d) else (0, 0, 0, 0),
                'proj_4d_to_3d': proj_4d_to_3d[i] if i < len(proj_4d_to_3d) else (0, 0, 0)
            } for i, p in enumerate(self.data_points)],
            'rotation': self.rotation,
            'zoom': self.zoom,
            'current_dimension': self.current_dimension,
            'total_points': len(self.data_points),
            'sklearn_available': SKLEARN_AVAILABLE,
            'timestamp': datetime.now().isoformat()
        }
    
    def export_state(self) -> str:
        """Exporta el estado de navegación a JSON"""
        state = self.get_navigation_state()
        
        OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(OUTPUT_PATH, 'w') as f:
            json.dump(state, f, indent=2)
        
        return str(OUTPUT_PATH)
    
    def set_rotation(self, xw: float = None, yw: float = None, zw: float = None, xy: float = None):
        """Establece los ángulos de rotación"""
        if xw is not None:
            self.rotation[0] = xw
        if yw is not None:
            self.rotation[1] = yw
        if zw is not None:
            self.rotation[2] = zw
        if xy is not None:
            self.rotation[3] = xy


_engine: Optional[HyperNavEngine] = None

def get_engine() -> HyperNavEngine:
    """Obtiene la instancia singleton del motor"""
    global _engine
    if _engine is None:
        _engine = HyperNavEngine()
    return _engine

def initialize_navigation() -> Dict:
    """Inicializa la navegación con datos del sistema"""
    engine = get_engine()
    engine.data_points = []
    engine.raw_vectors = []
    engine.projections = {}
    engine.rotation = [0.0, 0.0, 0.0, 0.0]
    engine.zoom = 1.0
    engine.selected_axes = [0, 1, 2]
    engine.current_dimension = 3
    
    system_count = engine.load_system_data()
    memory_count = engine.load_memory_vectors()
    
    if len(engine.data_points) < 10:
        sample_count = engine.generate_sample_data(30 - len(engine.data_points))
    else:
        sample_count = 0
    
    engine.export_state()
    
    return {
        'system_points': system_count,
        'memory_points': memory_count,
        'sample_points': sample_count,
        'total_points': len(engine.data_points),
        'status': 'initialized'
    }
