"""
MISSION SYSTEM - Sistema de Misiones Fractales
===============================================
8 tipos de misiones con 3 niveles de dificultad.
Recompensas escalables basadas en progresión.

AXIOMAS RESPETADOS:
- V. Datos Vivos: Misiones tienen ciclo de vida
- VI. BioSimbiosis: Misiones promueven crecimiento orgánico
"""

import time
import random
import hashlib
from decimal import Decimal
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum

from .fractal_economy import FractalFinancialSystem


class MissionType(Enum):
    GENERACION_AIR = "generacion_air"
    CREACION_NFT = "creacion_nft"
    ALIANZAS = "alianzas"
    MERCADO = "mercado"
    INVESTIGACION = "investigacion"
    ARTE = "arte"
    INFRAESTRUCTURA = "infraestructura"
    DIPLOMACIA = "diplomacia"


class Difficulty(Enum):
    FACIL = "facil"
    MEDIA = "media"
    DIFICIL = "dificil"


MISSION_OBJECTIVES = {
    MissionType.GENERACION_AIR: {
        Difficulty.FACIL: {"description": "Generar 10 AIR", "target": 10},
        Difficulty.MEDIA: {"description": "Generar 100 AIR sin activar Ego Rule", "target": 100},
        Difficulty.DIFICIL: {"description": "Generar 1000 AIR en modo no-anónimo", "target": 1000}
    },
    MissionType.CREACION_NFT: {
        Difficulty.FACIL: {"description": "Crear 1 NFT", "target": 1},
        Difficulty.MEDIA: {"description": "Crear 3 NFTs con consciencia > 0.5", "target": 3},
        Difficulty.DIFICIL: {"description": "Crear 1 NFT con consciencia > 2.0", "target": 1}
    },
    MissionType.ALIANZAS: {
        Difficulty.FACIL: {"description": "Formar 1 alianza comercial", "target": 1},
        Difficulty.MEDIA: {"description": "Formar 3 alianzas de tipos diferentes", "target": 3},
        Difficulty.DIFICIL: {"description": "Resolver 1 conflicto entre regiones", "target": 1}
    },
    MissionType.MERCADO: {
        Difficulty.FACIL: {"description": "Crear 1 oferta en mercado", "target": 1},
        Difficulty.MEDIA: {"description": "Completar 5 transacciones", "target": 5},
        Difficulty.DIFICIL: {"description": "Alcanzar resonancia > 0.9 en match", "target": 1}
    },
    MissionType.INVESTIGACION: {
        Difficulty.FACIL: {"description": "Convertir 10 AIR a GLOW", "target": 10},
        Difficulty.MEDIA: {"description": "Acumular 50 GLOW", "target": 50},
        Difficulty.DIFICIL: {"description": "Alcanzar GLOW > 200", "target": 200}
    },
    MissionType.ARTE: {
        Difficulty.FACIL: {"description": "Crear 1 NFT artístico", "target": 1},
        Difficulty.MEDIA: {"description": "Interactuar con 5 NFTs diferentes", "target": 5},
        Difficulty.DIFICIL: {"description": "Crear NFT con consciencia inicial > 1.0", "target": 1}
    },
    MissionType.INFRAESTRUCTURA: {
        Difficulty.FACIL: {"description": "Mantener cuenta activa 24h", "target": 1},
        Difficulty.MEDIA: {"description": "Participar en 3 regiones", "target": 3},
        Difficulty.DIFICIL: {"description": "Contribuir 100 AIR al fondo común", "target": 100}
    },
    MissionType.DIPLOMACIA: {
        Difficulty.FACIL: {"description": "Hacer 1 transacción anónima", "target": 1},
        Difficulty.MEDIA: {"description": "Mantener karma > 0.7", "target": 1},
        Difficulty.DIFICIL: {"description": "Alcanzar karma = 1.0", "target": 1}
    }
}

REWARDS = {
    Difficulty.FACIL: {"air": Decimal('5'), "glow": Decimal('1'), "karma": Decimal('0.02')},
    Difficulty.MEDIA: {"air": Decimal('25'), "glow": Decimal('5'), "karma": Decimal('0.05')},
    Difficulty.DIFICIL: {"air": Decimal('100'), "glow": Decimal('20'), "karma": Decimal('0.1')}
}


@dataclass
class Mission:
    """Misión fractal con ciclo de vida"""
    id: str
    user_id: str
    mission_type: MissionType
    difficulty: Difficulty
    objective: Dict
    reward: Dict
    progress: float = 0.0
    completed: bool = False
    claimed: bool = False
    created_at: float = field(default_factory=time.time)
    expires_at: float = 0.0
    completed_at: float = 0.0
    
    def __post_init__(self):
        expiry_hours = {
            Difficulty.FACIL: 24,
            Difficulty.MEDIA: 72,
            Difficulty.DIFICIL: 168
        }
        if self.expires_at == 0.0:
            self.expires_at = self.created_at + expiry_hours[self.difficulty] * 3600
    
    def is_expired(self) -> bool:
        return not self.completed and time.time() > self.expires_at
    
    def time_remaining(self) -> float:
        return max(0, self.expires_at - time.time())


@dataclass
class Achievement:
    """Logro desbloqueado"""
    id: str
    name: str
    description: str
    unlocked_at: float = field(default_factory=time.time)
    rarity: str = "common"


class MissionSystem:
    """
    Sistema de misiones fractales.
    """
    
    def __init__(self, financial_system: FractalFinancialSystem):
        self.fs = financial_system
        self.active_missions: List[Mission] = []
        self.completed_missions: List[Mission] = []
        self.achievements: Dict[str, List[Achievement]] = {}
        
        print("[MISSIONS] Sistema de misiones inicializado")
    
    def generate_mission(self, user_id: str, 
                         difficulty: Difficulty = Difficulty.MEDIA,
                         mission_type: Optional[MissionType] = None) -> Mission:
        """Genera una misión para el usuario"""
        if mission_type is None:
            mission_type = random.choice(list(MissionType))
        
        objective = MISSION_OBJECTIVES[mission_type][difficulty]
        reward = REWARDS[difficulty]
        
        mission = Mission(
            id=hashlib.sha256(f"{user_id}{mission_type.value}{time.time()}".encode()).hexdigest()[:12],
            user_id=user_id,
            mission_type=mission_type,
            difficulty=difficulty,
            objective=objective,
            reward=dict(reward)
        )
        
        self.active_missions.append(mission)
        
        print(f"🎯 NUEVA MISIÓN: {mission_type.value} ({difficulty.value})")
        print(f"   Objetivo: {objective['description']}")
        print(f"   Recompensa: {reward['air']} AIR, {reward['glow']} GLOW")
        
        return mission
    
    def update_progress(self, mission_id: str, progress: float) -> bool:
        """Actualiza el progreso de una misión"""
        for mission in self.active_missions:
            if mission.id == mission_id and not mission.completed:
                mission.progress = min(1.0, progress)
                
                if mission.progress >= 1.0:
                    mission.completed = True
                    mission.completed_at = time.time()
                    print(f"✅ MISIÓN COMPLETADA: {mission.mission_type.value}")
                    self._check_achievements(mission)
                
                return True
        return False
    
    def claim_reward(self, mission_id: str) -> Optional[Dict]:
        """Reclama la recompensa de una misión completada"""
        for mission in self.active_missions:
            if mission.id == mission_id and mission.completed and not mission.claimed:
                account = self.fs.create_account(mission.user_id)
                
                account.air += mission.reward['air']
                account.glow += mission.reward['glow']
                account.karma += mission.reward['karma']
                account.karma = min(Decimal('1.0'), account.karma)
                
                mission.claimed = True
                
                self.active_missions.remove(mission)
                self.completed_missions.append(mission)
                
                print(f"🎁 RECOMPENSA RECLAMADA: {mission.reward}")
                
                return {
                    'mission_id': mission_id,
                    'rewards': mission.reward,
                    'new_balances': {
                        'air': float(account.air),
                        'glow': float(account.glow),
                        'karma': float(account.karma)
                    }
                }
        
        return None
    
    def _check_achievements(self, mission: Mission):
        """Verifica si se desbloquean logros"""
        user_id = mission.user_id
        if user_id not in self.achievements:
            self.achievements[user_id] = []
        
        user_completed = [m for m in self.completed_missions if m.user_id == user_id]
        
        if len(user_completed) == 1:
            self._grant_achievement(user_id, "first_mission", "Primera Misión", "Completa tu primera misión")
        
        if len(user_completed) == 10:
            self._grant_achievement(user_id, "dedicated", "Dedicado", "Completa 10 misiones", "rare")
        
        if mission.difficulty == Difficulty.DIFICIL:
            self._grant_achievement(user_id, "challenger", "Desafiante", "Completa una misión difícil", "rare")
        
        type_count = {}
        for m in user_completed:
            type_count[m.mission_type] = type_count.get(m.mission_type, 0) + 1
        
        if len([t for t, c in type_count.items() if c >= 1]) >= 5:
            self._grant_achievement(user_id, "versatile", "Versátil", "Completa misiones de 5 tipos diferentes", "epic")
    
    def _grant_achievement(self, user_id: str, achievement_id: str, 
                          name: str, description: str, rarity: str = "common"):
        """Otorga un logro al usuario"""
        if user_id not in self.achievements:
            self.achievements[user_id] = []
        
        existing = [a for a in self.achievements[user_id] if a.id == achievement_id]
        if existing:
            return
        
        achievement = Achievement(
            id=achievement_id,
            name=name,
            description=description,
            rarity=rarity
        )
        self.achievements[user_id].append(achievement)
        print(f"🏆 LOGRO DESBLOQUEADO: {name} ({rarity})")
    
    def cleanup_expired(self):
        """Limpia misiones expiradas (Axioma V)"""
        expired = [m for m in self.active_missions if m.is_expired()]
        for mission in expired:
            self.active_missions.remove(mission)
        return len(expired)
    
    def get_user_missions(self, user_id: str) -> Dict:
        """Obtiene misiones de un usuario"""
        active = [m for m in self.active_missions if m.user_id == user_id]
        completed = [m for m in self.completed_missions if m.user_id == user_id]
        achievements = self.achievements.get(user_id, [])
        
        return {
            'active': [
                {
                    'id': m.id,
                    'type': m.mission_type.value,
                    'difficulty': m.difficulty.value,
                    'objective': m.objective['description'],
                    'progress': m.progress,
                    'time_remaining_hours': m.time_remaining() / 3600
                }
                for m in active
            ],
            'completed_count': len(completed),
            'achievements': [
                {'name': a.name, 'rarity': a.rarity}
                for a in achievements
            ]
        }
    
    def get_status(self) -> Dict:
        """Estado del sistema de misiones"""
        return {
            'total_active': len(self.active_missions),
            'total_completed': len(self.completed_missions),
            'total_achievements': sum(len(a) for a in self.achievements.values()),
            'by_type': {
                t.value: len([m for m in self.active_missions if m.mission_type == t])
                for t in MissionType
            }
        }


if __name__ == "__main__":
    print("\n🎯 MISSION SYSTEM - Misiones Fractales")
    print("=" * 50)
    
    economy = FractalFinancialSystem()
    economy.create_account("player1")
    economy.generate_air("player1", Decimal('100'))
    
    missions = MissionSystem(economy)
    
    print("\n📋 Generando misiones:")
    m1 = missions.generate_mission("player1", Difficulty.FACIL)
    m2 = missions.generate_mission("player1", Difficulty.MEDIA)
    m3 = missions.generate_mission("player1", Difficulty.DIFICIL, MissionType.INVESTIGACION)
    
    print("\n📈 Actualizando progreso:")
    missions.update_progress(m1.id, 0.5)
    print(f"   Misión 1: {m1.progress*100:.0f}%")
    
    missions.update_progress(m1.id, 1.0)
    
    print("\n🎁 Reclamando recompensa:")
    result = missions.claim_reward(m1.id)
    if result:
        print(f"   AIR: {result['new_balances']['air']}")
        print(f"   GLOW: {result['new_balances']['glow']}")
    
    print("\n📊 Estado del usuario:")
    user_status = missions.get_user_missions("player1")
    print(f"   Misiones activas: {len(user_status['active'])}")
    print(f"   Completadas: {user_status['completed_count']}")
    print(f"   Logros: {len(user_status['achievements'])}")
