"""
QUEST ENGINE - Sistema de Misiones de Valor
============================================
Proof of Purpose > Proof of Work
Genera misiones que recompensan con AIR y desarrollan el portfolio.
"""

from decimal import Decimal, getcontext
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
import random
import hashlib

getcontext().prec = 28

PHI = Decimal('1.618033988749895')


class QuestType(Enum):
    SOVEREIGNTY = "sovereignty"
    CREATIVITY = "creativity"
    EXPANSION = "expansion"
    KNOWLEDGE = "knowledge"
    HEALING = "healing"
    TRADING = "trading"
    DEVELOPMENT = "development"


class QuestStatus(Enum):
    AVAILABLE = "available"
    ACTIVE = "active"
    COMPLETED = "completed"
    EXPIRED = "expired"
    CANCELLED = "cancelled"


@dataclass
class Quest:
    """Una misión de valor en el sistema"""
    id: str
    type: QuestType
    title: str
    description: str
    difficulty: int
    objectives: List[str]
    rewards: Dict[str, Decimal]
    citizen_id: Optional[str] = None
    status: QuestStatus = QuestStatus.AVAILABLE
    progress: Dict[str, int] = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    completed_at: Optional[str] = None
    expires_at: Optional[str] = None
    related_asset_id: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'type': self.type.value,
            'title': self.title,
            'description': self.description,
            'difficulty': self.difficulty,
            'objectives': self.objectives,
            'rewards': {k: float(v) for k, v in self.rewards.items()},
            'citizen_id': self.citizen_id,
            'status': self.status.value,
            'progress': self.progress,
            'created_at': self.created_at,
            'completed_at': self.completed_at,
            'related_asset_id': self.related_asset_id
        }


class QuestEngine:
    """
    Motor de misiones que genera y gestiona quests.
    Integrado con QuantumMarket para desarrollo de activos.
    """
    
    VERSION = "1.0.0"
    
    QUEST_TEMPLATES = {
        QuestType.SOVEREIGNTY: {
            'titles': [
                'Auditoría de Soberanía Diaria',
                'Limpieza de Huella Digital',
                'Fortaleza de Datos'
            ],
            'descriptions': [
                'Verifica y mejora tu puntuación de soberanía de datos',
                'Elimina rastros digitales innecesarios',
                'Protege tus datos personales contra trackers'
            ],
            'objectives': [
                'Ejecutar auditoría DATAKAI',
                'Limpiar 5 cookies de rastreo',
                'Encriptar datos en bóveda personal',
                'Verificar integridad de identidad'
            ],
            'base_air': Decimal('5'),
            'base_sovereignty': Decimal('10')
        },
        QuestType.CREATIVITY: {
            'titles': [
                'Flujo Creativo Matutino',
                'Síntesis Armónica',
                'Diseño Fractal'
            ],
            'descriptions': [
                'Crea algo significativo antes del mediodía',
                'Genera audio con frecuencias 432Hz',
                'Diseña un patrón visual inspirado en ÆTH3R'
            ],
            'objectives': [
                'Crear audio armónico (30min+)',
                'Programar visualización fractal',
                'Escribir poema con mantras fonémicos',
                'Diseñar arte ÆTH3R'
            ],
            'base_air': Decimal('8'),
            'base_creativity': Decimal('15')
        },
        QuestType.KNOWLEDGE: {
            'titles': [
                'Estudio Temporal Kr0noSync',
                'Documentación Akáshica',
                'Enseñanza Cuántica'
            ],
            'descriptions': [
                'Aprende sobre los ciclos temporales fractales',
                'Documenta tu viaje de aprendizaje en memoria Akáshica',
                'Enseña conceptos de economía cuántica'
            ],
            'objectives': [
                'Completar módulo de estudio',
                'Documentar aprendizaje',
                'Enseñar a nuevo ciudadano',
                'Investigar derechos digitales'
            ],
            'base_air': Decimal('6'),
            'base_wisdom': Decimal('10')
        },
        QuestType.TRADING: {
            'titles': [
                'Comercio Justo',
                'Puente Hermes',
                'Liquidez Ciudadana'
            ],
            'descriptions': [
                'Ejecuta intercambios de valor justo',
                'Completa tutorial del puente FIAT-AIR',
                'Proporciona liquidez a nuevos ciudadanos'
            ],
            'objectives': [
                'Ejecutar 3 trades de valor justo',
                'Completar tutorial Hermes',
                'Proveer liquidez inicial',
                'Mentorizar en trading básico'
            ],
            'base_air': Decimal('10'),
            'base_trading_skill': Decimal('8')
        },
        QuestType.DEVELOPMENT: {
            'titles': [
                'Desarrollo de Activo IP',
                'Mejora del Metakernel',
                'Evolución del Sistema'
            ],
            'descriptions': [
                'Contribuye al desarrollo de un activo del Quantum Market',
                'Mejora componentes del ÆTH3R Core',
                'Ayuda a evolucionar el ecosistema'
            ],
            'objectives': [
                'Reportar bug o mejora',
                'Contribuir documentación',
                'Probar nueva característica',
                'Proponer innovación'
            ],
            'base_air': Decimal('12'),
            'base_development': Decimal('5')
        }
    }
    
    def __init__(self, quantum_market=None):
        self.quantum_market = quantum_market
        self.quests: Dict[str, Quest] = {}
        self.completed_quests: List[Quest] = []
        self.daily_quests: List[Quest] = []
        self.total_air_distributed = Decimal('0')
        self.last_daily_refresh = None
        
        self._generate_daily_quests()
    
    def _generate_quest_id(self) -> str:
        """Generar ID único para quest"""
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        random_part = hashlib.sha256(str(random.random()).encode()).hexdigest()[:6].upper()
        return f"QUEST-{timestamp}-{random_part}"
    
    def _generate_daily_quests(self):
        """Generar misiones diarias disponibles"""
        self.daily_quests = []
        
        for quest_type in [QuestType.SOVEREIGNTY, QuestType.CREATIVITY, 
                          QuestType.KNOWLEDGE, QuestType.TRADING]:
            for difficulty in [2, 4, 6]:
                template = self.QUEST_TEMPLATES[quest_type]
                
                title_idx = random.randint(0, len(template['titles']) - 1)
                desc_idx = random.randint(0, len(template['descriptions']) - 1)
                
                num_objectives = min(difficulty, len(template['objectives']))
                objectives = random.sample(template['objectives'], num_objectives)
                
                rewards = {
                    'air': template['base_air'] * Decimal(str(difficulty)) / Decimal('3')
                }
                
                for key, value in template.items():
                    if key.startswith('base_') and key != 'base_air':
                        reward_name = key.replace('base_', '')
                        rewards[reward_name] = value * Decimal(str(difficulty)) / Decimal('3')
                
                if difficulty >= 6:
                    rewards['portfolio_development'] = Decimal('0.5')
                
                quest = Quest(
                    id=self._generate_quest_id(),
                    type=quest_type,
                    title=template['titles'][title_idx],
                    description=template['descriptions'][desc_idx],
                    difficulty=difficulty,
                    objectives=objectives,
                    rewards=rewards,
                    progress={obj: 0 for obj in objectives},
                    expires_at=(datetime.now() + timedelta(hours=24)).isoformat()
                )
                
                self.quests[quest.id] = quest
                self.daily_quests.append(quest)
        
        self.last_daily_refresh = datetime.now()
    
    def get_available_quests(self) -> List[Dict]:
        """Obtener todas las misiones disponibles"""
        return [q.to_dict() for q in self.quests.values() 
                if q.status == QuestStatus.AVAILABLE]
    
    def get_citizen_quests(self, citizen_id: str) -> List[Dict]:
        """Obtener misiones activas de un ciudadano"""
        return [q.to_dict() for q in self.quests.values() 
                if q.citizen_id == citizen_id and q.status == QuestStatus.ACTIVE]
    
    def accept_quest(self, quest_id: str, citizen_id: str) -> Dict:
        """Un ciudadano acepta una misión"""
        if quest_id not in self.quests:
            return {'success': False, 'error': 'Quest not found'}
        
        quest = self.quests[quest_id]
        
        if quest.status != QuestStatus.AVAILABLE:
            return {'success': False, 'error': 'Quest not available'}
        
        quest.citizen_id = citizen_id
        quest.status = QuestStatus.ACTIVE
        
        return {
            'success': True,
            'quest': quest.to_dict(),
            'message': f'Quest "{quest.title}" accepted!'
        }
    
    def update_progress(self, quest_id: str, objective: str, amount: int = 1) -> Dict:
        """Actualizar progreso de un objetivo"""
        if quest_id not in self.quests:
            return {'success': False, 'error': 'Quest not found'}
        
        quest = self.quests[quest_id]
        
        if quest.status != QuestStatus.ACTIVE:
            return {'success': False, 'error': 'Quest not active'}
        
        if objective not in quest.progress:
            return {'success': False, 'error': 'Objective not found'}
        
        quest.progress[objective] = min(1, quest.progress[objective] + amount)
        
        all_complete = all(p >= 1 for p in quest.progress.values())
        
        if all_complete:
            return self.complete_quest(quest_id)
        
        return {
            'success': True,
            'quest': quest.to_dict(),
            'objectives_remaining': sum(1 for p in quest.progress.values() if p < 1)
        }
    
    def complete_quest(self, quest_id: str) -> Dict:
        """Completar una misión y distribuir recompensas"""
        if quest_id not in self.quests:
            return {'success': False, 'error': 'Quest not found'}
        
        quest = self.quests[quest_id]
        quest.status = QuestStatus.COMPLETED
        quest.completed_at = datetime.now().isoformat()
        
        created = datetime.fromisoformat(quest.created_at)
        completed = datetime.fromisoformat(quest.completed_at)
        time_taken = (completed - created).total_seconds() / 3600
        
        speed_bonus = Decimal('1.0')
        if time_taken < 6:
            speed_bonus = Decimal('2.0')
        elif time_taken < 12:
            speed_bonus = Decimal('1.5')
        elif time_taken < 24:
            speed_bonus = Decimal('1.2')
        
        final_rewards = {}
        for key, value in quest.rewards.items():
            if isinstance(value, Decimal):
                final_rewards[key] = value * speed_bonus
            else:
                final_rewards[key] = value
        
        air_earned = final_rewards.get('air', Decimal('0'))
        self.total_air_distributed += air_earned
        
        if self.quantum_market and quest.related_asset_id:
            dev_progress = final_rewards.get('portfolio_development', Decimal('0.1'))
            self.quantum_market.develop_asset(
                quest.related_asset_id,
                dev_progress,
                air_earned * Decimal('0.1')
            )
        
        self.completed_quests.append(quest)
        del self.quests[quest_id]
        
        return {
            'success': True,
            'quest_completed': quest.to_dict(),
            'time_taken_hours': round(time_taken, 2),
            'speed_bonus': float(speed_bonus),
            'final_rewards': {k: float(v) if isinstance(v, Decimal) else v 
                            for k, v in final_rewards.items()},
            'message': f'Quest "{quest.title}" completed! Earned {float(air_earned):.2f} AIR'
        }
    
    def get_statistics(self) -> Dict:
        """Obtener estadísticas del motor de misiones"""
        type_counts = {}
        for quest in self.completed_quests:
            qtype = quest.type.value
            if qtype not in type_counts:
                type_counts[qtype] = 0
            type_counts[qtype] += 1
        
        return {
            'version': self.VERSION,
            'total_quests_available': len([q for q in self.quests.values() 
                                          if q.status == QuestStatus.AVAILABLE]),
            'total_quests_active': len([q for q in self.quests.values() 
                                       if q.status == QuestStatus.ACTIVE]),
            'total_quests_completed': len(self.completed_quests),
            'total_air_distributed': float(self.total_air_distributed),
            'quests_by_type': type_counts,
            'last_daily_refresh': self.last_daily_refresh.isoformat() if self.last_daily_refresh else None
        }
    
    def refresh_daily_quests(self) -> Dict:
        """Refrescar misiones diarias si es necesario"""
        if self.last_daily_refresh:
            hours_since = (datetime.now() - self.last_daily_refresh).total_seconds() / 3600
            if hours_since < 24:
                return {
                    'success': False,
                    'message': f'Next refresh in {24 - hours_since:.1f} hours',
                    'hours_remaining': 24 - hours_since
                }
        
        self._generate_daily_quests()
        return {
            'success': True,
            'message': 'Daily quests refreshed!',
            'new_quests_count': len(self.daily_quests)
        }


_quest_engine_instance = None

def get_quest_engine(quantum_market=None) -> QuestEngine:
    """Obtener instancia singleton del QuestEngine"""
    global _quest_engine_instance
    if _quest_engine_instance is None:
        _quest_engine_instance = QuestEngine(quantum_market)
    return _quest_engine_instance
