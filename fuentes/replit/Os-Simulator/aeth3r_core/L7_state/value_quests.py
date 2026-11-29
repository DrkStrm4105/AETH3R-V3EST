"""
ÆTH3R VALUE QUESTS v7.0
=======================
Sistema de Misiones de Valor
Proof of Purpose > Proof of Work

Las misiones generan AIR y aumentan el valor del portfolio
cuando se completan, creando un ciclo virtuoso de creación de valor.
"""

from enum import Enum
from decimal import Decimal
from datetime import datetime, timedelta
import random
import hashlib

PHI = Decimal('1.618033988749895')
RESONANCE_THRESHOLD = Decimal('0.588')

class QuestType(Enum):
    SOBERANIA = "soberania"       # Recuperar datos, proteger privacidad
    CREATIVIDAD = "creatividad"   # Crear arte, música, código
    EXPANSION = "expansion"       # Invitar nuevos usuarios
    PRACTICA = "practica"         # Usar activos conscientemente
    MEDITACION = "meditacion"     # Mindfulness digital
    CONOCIMIENTO = "conocimiento" # Aprender, enseñar, documentar
    SANACION = "sanacion"         # Cuidado personal, bienestar
    INTERCAMBIO = "intercambio"   # Transacciones justas, valor compartido

class QuestDifficulty(Enum):
    INICIANTE = 1
    APRENDIZ = 3
    PRACTICANTE = 5
    EXPERTO = 7
    MAESTRO = 10

class ValueQuest:
    """Misión individual de valor"""
    
    def __init__(self, citizen_id: str, quest_type: QuestType, difficulty: int):
        self.id = self._generate_quest_id()
        self.citizen_id = citizen_id
        self.quest_type = quest_type
        self.difficulty = min(max(difficulty, 1), 10)
        self.created = datetime.now()
        self.completed = None
        self.rewards = self._calculate_rewards()
        self.objectives = self._generate_objectives()
        self.progress = {obj: 0 for obj in self.objectives}
        self.resonance_required = float(RESONANCE_THRESHOLD)
        self.resonance_achieved = 0.0
        
    def _generate_quest_id(self) -> str:
        """Generar ID único para la misión"""
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        random_part = hashlib.sha256(str(random.random()).encode()).hexdigest()[:8]
        return f"QUEST-{timestamp}-{random_part}"
    
    def _calculate_rewards(self) -> dict:
        """Calcular recompensas basadas en tipo y dificultad"""
        base_rewards = {
            QuestType.SOBERANIA: {'air': Decimal('5'), 'sovereignty': 10, 'resonance': Decimal('0.1')},
            QuestType.CREATIVIDAD: {'air': Decimal('8'), 'creativity_score': 15, 'resonance': Decimal('0.15')},
            QuestType.EXPANSION: {'air': Decimal('12'), 'network_value': 20, 'resonance': Decimal('0.2')},
            QuestType.PRACTICA: {'air': Decimal('4'), 'air3_bonus': 5, 'resonance': Decimal('0.08')},
            QuestType.MEDITACION: {'air': Decimal('3'), 'wellness': 12, 'resonance': Decimal('0.12')},
            QuestType.CONOCIMIENTO: {'air': Decimal('6'), 'wisdom': 10, 'resonance': Decimal('0.1')},
            QuestType.SANACION: {'air': Decimal('4'), 'wellness': 15, 'resonance': Decimal('0.1')},
            QuestType.INTERCAMBIO: {'air': Decimal('10'), 'trading_skill': 8, 'resonance': Decimal('0.12')}
        }
        
        rewards = base_rewards.get(self.quest_type, {'air': Decimal('5'), 'resonance': Decimal('0.1')})
        
        difficulty_multiplier = Decimal(str(self.difficulty)) / Decimal('5')
        for key in rewards:
            if isinstance(rewards[key], Decimal):
                rewards[key] = rewards[key] * difficulty_multiplier
            elif isinstance(rewards[key], (int, float)):
                rewards[key] = int(rewards[key] * float(difficulty_multiplier))
        
        if self.difficulty >= 8:
            rewards['special'] = f"SSB_Access_{self.difficulty*0.1}%"
        
        if self.difficulty >= 10:
            rewards['ip_share'] = 0.001
            
        return rewards
    
    def _generate_objectives(self) -> list:
        """Generar objetivos específicos para la misión"""
        objectives_templates = {
            QuestType.SOBERANIA: [
                "Recuperar 5 cookies de trackers",
                "Cifrar tu bóveda de datos personal",
                "Completar entrenamiento DATAKAI",
                "Eliminar 3 cuentas de data brokers",
                "Configurar ITISD en modo autoconsciente"
            ],
            QuestType.CREATIVIDAD: [
                "Crear audio armónico 432Hz (30min+)",
                "Programar una visualización fractal",
                "Escribir un poema usando mantras fonémicos",
                "Diseñar arte inspirado en ÆTH3R",
                "Componer usando SONOVOX"
            ],
            QuestType.EXPANSION: [
                "Invitar 1 nuevo ciudadano verificado",
                "Organizar un taller de soberanía",
                "Compartir principios ÆTH3R en redes sociales",
                "Mentorear a un nuevo ciudadano por 1 semana"
            ],
            QuestType.PRACTICA: [
                "Usar un activo conscientemente por 30 minutos",
                "Documentar sesión de práctica en Akashic Memory",
                "Alcanzar estado de flow durante práctica",
                "Generar AIR³ mediante uso de activo"
            ],
            QuestType.MEDITACION: [
                "Practicar 20min de mindfulness digital",
                "Completar sesión de Dream Mode",
                "Realizar ritual de bienestar personal",
                "Establecer límites saludables con tecnología"
            ],
            QuestType.CONOCIMIENTO: [
                "Documentar aprendizaje en Akashic Memory",
                "Enseñar sobre economía cuántica",
                "Completar estudio temporal Kr0noSync",
                "Investigar y reportar sobre derechos digitales"
            ],
            QuestType.SANACION: [
                "Practicar 20min de desconexión consciente",
                "Crear ritual de wellness personal",
                "Ayudar a alguien con detox digital",
                "Establecer límites saludables"
            ],
            QuestType.INTERCAMBIO: [
                "Ejecutar 3 intercambios de valor justo",
                "Proveer liquidez a un nuevo ciudadano",
                "Completar tutorial Hermes Fiat Bridge",
                "Mentorear en básicos de trading"
            ]
        }
        
        template = objectives_templates.get(self.quest_type, ["Completar la misión"])
        num_objectives = min(self.difficulty, len(template))
        
        return random.sample(template, max(1, num_objectives // 2))
    
    def update_progress(self, objective: str, amount: int = 1) -> dict:
        """Actualizar progreso de un objetivo"""
        if objective in self.progress:
            self.progress[objective] = min(self.progress[objective] + amount, 1)
            
            completed_count = sum(1 for p in self.progress.values() if p >= 1)
            total_count = len(self.progress)
            
            self.resonance_achieved = completed_count / total_count
            
            if all(progress >= 1 for progress in self.progress.values()):
                return self.complete_quest()
            
            return {
                'status': 'IN_PROGRESS',
                'objective': objective,
                'progress': self.progress,
                'resonance_achieved': self.resonance_achieved,
                'completed': f'{completed_count}/{total_count}'
            }
        
        return {'status': 'OBJECTIVE_NOT_FOUND', 'objective': objective}
    
    def complete_quest(self) -> dict:
        """Marcar misión como completada y calcular recompensas"""
        if self.resonance_achieved < float(RESONANCE_THRESHOLD):
            return {
                'status': 'INSUFFICIENT_RESONANCE',
                'resonance_achieved': self.resonance_achieved,
                'resonance_required': float(RESONANCE_THRESHOLD)
            }
        
        self.completed = datetime.now()
        
        time_taken = (self.completed - self.created).total_seconds() / 3600
        
        speed_bonus = Decimal('1.0')
        if time_taken < 6:
            speed_bonus = Decimal('2.0')
        elif time_taken < 24:
            speed_bonus = Decimal('1.5')
        
        resonance_bonus = Decimal(str(self.resonance_achieved)) * PHI
        
        final_rewards = {}
        for key, value in self.rewards.items():
            if isinstance(value, Decimal):
                final_rewards[key] = float(value * speed_bonus * resonance_bonus)
            else:
                final_rewards[key] = value
        
        return {
            'status': 'COMPLETED',
            'quest_id': self.id,
            'quest_type': self.quest_type.value,
            'difficulty': self.difficulty,
            'completion_time': self.completed.isoformat(),
            'time_taken_hours': round(time_taken, 2),
            'speed_bonus': float(speed_bonus),
            'resonance_bonus': float(resonance_bonus),
            'rewards': final_rewards,
            'objectives_completed': self.progress
        }
    
    def to_dict(self) -> dict:
        """Convertir a diccionario"""
        return {
            'id': self.id,
            'citizen_id': self.citizen_id,
            'quest_type': self.quest_type.value,
            'difficulty': self.difficulty,
            'created': self.created.isoformat(),
            'completed': self.completed.isoformat() if self.completed else None,
            'objectives': self.objectives,
            'progress': self.progress,
            'resonance_achieved': self.resonance_achieved,
            'resonance_required': self.resonance_required,
            'rewards': {k: float(v) if isinstance(v, Decimal) else v for k, v in self.rewards.items()}
        }

class QuestBoard:
    """Tablero de misiones disponible para ciudadanos"""
    
    def __init__(self, digital_state=None):
        self.state = digital_state
        self.active_quests = []
        self.completed_quests = []
        self.daily_quests = self._generate_daily_quests()
        self.total_air_distributed = Decimal('0')
        self.total_resonance_generated = Decimal('0')
        
    def _generate_daily_quests(self) -> list:
        """Generar misiones diarias para todos los ciudadanos"""
        daily = []
        
        base_quests = [
            {
                'type': QuestType.SOBERANIA,
                'difficulty': 3,
                'title': 'Auditoría de Soberanía Diaria',
                'description': 'Revisa y limpia tu huella digital'
            },
            {
                'type': QuestType.CREATIVIDAD,
                'difficulty': 4,
                'title': 'Flujo Creativo Matutino',
                'description': 'Crea algo significativo antes del mediodía'
            },
            {
                'type': QuestType.MEDITACION,
                'difficulty': 2,
                'title': 'Pausa de Mindfulness Digital',
                'description': '15 minutos de uso consciente de tecnología'
            },
            {
                'type': QuestType.PRACTICA,
                'difficulty': 3,
                'title': 'Sesión de Práctica Consciente',
                'description': 'Usa un activo con intención plena'
            },
            {
                'type': QuestType.CONOCIMIENTO,
                'difficulty': 5,
                'title': 'Exploración del Conocimiento',
                'description': 'Aprende algo nuevo y documéntalo'
            }
        ]
        
        for quest_data in base_quests:
            for i in range(3):
                quest = ValueQuest(
                    citizen_id=None,
                    quest_type=quest_data['type'],
                    difficulty=quest_data['difficulty'] + i
                )
                daily.append({
                    'quest': quest,
                    'title': quest_data['title'],
                    'description': quest_data['description'],
                    'available': True,
                    'difficulty_tier': i + 1
                })
        
        return daily
    
    def accept_quest(self, citizen_id: str, quest_index: int) -> dict:
        """Un ciudadano acepta una misión"""
        if 0 <= quest_index < len(self.daily_quests):
            quest_data = self.daily_quests[quest_index]
            
            if not quest_data['available']:
                return {'status': 'ALREADY_TAKEN', 'message': 'Misión ya fue aceptada'}
            
            quest = quest_data['quest']
            quest.citizen_id = citizen_id
            
            self.active_quests.append(quest)
            self.daily_quests[quest_index]['available'] = False
            
            return {
                'status': 'ACCEPTED',
                'quest_id': quest.id,
                'title': quest_data['title'],
                'description': quest_data['description'],
                'objectives': quest.objectives,
                'difficulty': quest.difficulty,
                'potential_rewards': {k: float(v) if isinstance(v, Decimal) else v 
                                     for k, v in quest.rewards.items()},
                'resonance_required': quest.resonance_required
            }
        
        return {'status': 'INVALID_INDEX', 'message': 'Índice de misión inválido'}
    
    def complete_objective(self, quest_id: str, objective: str) -> dict:
        """Completar un objetivo de una misión activa"""
        for quest in self.active_quests:
            if quest.id == quest_id:
                result = quest.update_progress(objective)
                
                if result.get('status') == 'COMPLETED':
                    self.active_quests.remove(quest)
                    self.completed_quests.append(quest)
                    
                    air_earned = Decimal(str(result['rewards'].get('air', 0)))
                    resonance_earned = Decimal(str(result['rewards'].get('resonance', 0)))
                    
                    self.total_air_distributed += air_earned
                    self.total_resonance_generated += resonance_earned
                    
                    if self.state and quest.citizen_id:
                        self.state.add_air_to_citizen(quest.citizen_id, air_earned)
                        self.state.update_citizen_resonance(quest.citizen_id, resonance_earned)
                
                return result
        
        return {'status': 'QUEST_NOT_FOUND', 'quest_id': quest_id}
    
    def get_citizen_quests(self, citizen_id: str) -> list:
        """Obtener misiones activas de un ciudadano"""
        return [
            quest.to_dict() 
            for quest in self.active_quests 
            if quest.citizen_id == citizen_id
        ]
    
    def get_available_quests(self) -> list:
        """Obtener misiones disponibles"""
        return [
            {
                'index': i,
                'title': q['title'],
                'description': q['description'],
                'type': q['quest'].quest_type.value,
                'difficulty': q['quest'].difficulty,
                'difficulty_tier': q['difficulty_tier'],
                'available': q['available'],
                'potential_air': float(q['quest'].rewards.get('air', 0))
            }
            for i, q in enumerate(self.daily_quests)
        ]
    
    def regenerate_daily_quests(self):
        """Regenerar misiones diarias (llamar cada 24h)"""
        self.daily_quests = self._generate_daily_quests()
        return {'status': 'REGENERATED', 'quests_count': len(self.daily_quests)}
    
    def get_status(self) -> dict:
        """Obtener estado del tablero de misiones"""
        return {
            'active_quests': len(self.active_quests),
            'completed_quests': len(self.completed_quests),
            'available_daily_quests': sum(1 for q in self.daily_quests if q['available']),
            'total_daily_quests': len(self.daily_quests),
            'total_air_distributed': float(self.total_air_distributed),
            'total_resonance_generated': float(self.total_resonance_generated),
            'quest_types_available': list(set(q['quest'].quest_type.value for q in self.daily_quests))
        }

_quest_board_instance = None

def get_quest_board(digital_state=None):
    """Singleton para obtener instancia del tablero de misiones"""
    global _quest_board_instance
    if _quest_board_instance is None:
        _quest_board_instance = QuestBoard(digital_state)
    return _quest_board_instance
