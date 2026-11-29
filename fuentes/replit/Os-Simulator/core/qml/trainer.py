"""
Quantum Machine Learning Trainer
Entrena circuitos cuánticos usando datos simulados
Pure Python implementation (no numpy dependency)
"""
import random
import math
from typing import List, Dict, Any, Callable, Tuple
from .quantum_circuit import QuantumCircuit


class QuantumDataset:
    """
    Dataset para entrenamiento cuántico
    Genera patrones ternarios sintéticos
    """
    @staticmethod
    def generate_classification(n_samples: int, n_features: int, n_classes: int = 3) -> Tuple[List[List[int]], List[int]]:
        """
        Generar dataset de clasificación ternaria
        
        Returns:
            (X, y) donde X son features ternarias y y son labels
        """
        X = []
        y = []
        
        for _ in range(n_samples):
            # Clase aleatoria: -1, 0, 1
            label = random.choice([-1, 0, 1])
            
            # Features con sesgo hacia la clase
            features = []
            for _ in range(n_features):
                if random.random() < 0.7:  # 70% correlación con label
                    features.append(label)
                else:
                    features.append(random.choice([-1, 0, 1]))
            
            X.append(features)
            y.append(label)
        
        return X, y
    
    @staticmethod
    def generate_regression(n_samples: int, n_features: int) -> Tuple[List[List[int]], List[int]]:
        """
        Generar dataset de regresión ternaria
        
        Returns:
            (X, y) donde y es una combinación lineal de features
        """
        X = []
        y = []
        weights = [random.uniform(-1, 1) for _ in range(n_features)]
        
        for _ in range(n_samples):
            features = [random.choice([-1, 0, 1]) for _ in range(n_features)]
            target = sum(f * w for f, w in zip(features, weights))
            
            # Convertir a ternario
            if target > 0.3:
                y_ternary = 1
            elif target < -0.3:
                y_ternary = -1
            else:
                y_ternary = 0
            
            X.append(features)
            y.append(y_ternary)
        
        return X, y


class QuantumTrainer:
    """
    Trainer para algoritmos de Quantum Machine Learning
    Usa variational quantum circuits
    """
    def __init__(self, num_qutrits: int, num_layers: int = 3):
        self.num_qutrits = num_qutrits
        self.num_layers = num_layers
        self.parameters = self._initialize_parameters()
        self.training_history = []
    
    def _initialize_parameters(self) -> List[float]:
        """Inicializar parámetros del circuito variacional"""
        # Cada layer tiene: RY, RZ por qutrit
        params_per_layer = self.num_qutrits * 2
        total_params = self.num_layers * params_per_layer
        return [random.uniform(0, 2 * math.pi) for _ in range(total_params)]
    
    def _build_variational_circuit(self, input_data: List[int]) -> QuantumCircuit:
        """
        Construir circuito variacional con datos de entrada
        
        Args:
            input_data: Features de entrada (valores ternarios)
        """
        circuit = QuantumCircuit(self.num_qutrits)
        
        # Codificación de entrada: Rotaciones basadas en data
        for i, value in enumerate(input_data[:self.num_qutrits]):
            angle = value * math.pi / 2  # Mapeo: -1→-π/2, 0→0, 1→π/2
            circuit.add_gate('RY', i, {'angle': angle})
        
        # Layers variacionales
        param_idx = 0
        for layer in range(self.num_layers):
            # Rotaciones parametrizadas
            for q in range(self.num_qutrits):
                circuit.add_gate('RY', q, {'angle': self.parameters[param_idx]})
                param_idx += 1
                circuit.add_gate('RZ', q, {'angle': self.parameters[param_idx]})
                param_idx += 1
            
            # Capa de entanglement (Hadamard en todos)
            for q in range(self.num_qutrits):
                circuit.add_gate('H', q)
        
        return circuit
    
    def predict(self, input_data: List[int]) -> int:
        """
        Hacer predicción usando el circuito variacional
        
        Returns:
            Predicción ternaria: -1, 0, 1
        """
        circuit = self._build_variational_circuit(input_data)
        measurements = circuit.execute()
        
        # Votación mayoritaria de las mediciones
        total = sum(measurements)
        if total > 0:
            return 1
        elif total < 0:
            return -1
        else:
            return 0
    
    def loss_function(self, X: List[List[int]], y: List[int]) -> float:
        """
        Calcular pérdida (mean squared error ternario)
        """
        predictions = [self.predict(x) for x in X]
        mse = sum((pred - target) ** 2 for pred, target in zip(predictions, y)) / len(y)
        return mse
    
    def train_step(self, X: List[List[int]], y: List[int], learning_rate: float = 0.01) -> float:
        """
        Un paso de entrenamiento usando gradient descent numérico
        
        Returns:
            Loss actual
        """
        current_loss = self.loss_function(X, y)
        
        # Gradient descent numérico (parameter shift rule)
        epsilon = 0.1
        gradients = []
        
        for i in range(len(self.parameters)):
            # Shift positivo
            self.parameters[i] += epsilon
            loss_plus = self.loss_function(X, y)
            
            # Shift negativo
            self.parameters[i] -= 2 * epsilon
            loss_minus = self.loss_function(X, y)
            
            # Restaurar parámetro
            self.parameters[i] += epsilon
            
            # Gradiente numérico
            grad = (loss_plus - loss_minus) / (2 * epsilon)
            gradients.append(grad)
        
        # Actualizar parámetros
        for i in range(len(self.parameters)):
            self.parameters[i] -= learning_rate * gradients[i]
        
        return current_loss
    
    def train(self, X: List[List[int]], y: List[int], epochs: int = 10, learning_rate: float = 0.01) -> List[float]:
        """
        Entrenar modelo QML
        
        Returns:
            Historia de loss por época
        """
        history = []
        
        for epoch in range(epochs):
            loss = self.train_step(X, y, learning_rate)
            history.append(loss)
            self.training_history.append({
                'epoch': epoch,
                'loss': loss,
                'parameters': self.parameters.copy()
            })
        
        return history
    
    def evaluate(self, X: List[List[int]], y: List[int]) -> Dict[str, float]:
        """
        Evaluar modelo en conjunto de test
        
        Returns:
            Métricas: accuracy, loss
        """
        predictions = [self.predict(x) for x in X]
        correct = sum(1 for pred, target in zip(predictions, y) if pred == target)
        accuracy = correct / len(y) if len(y) > 0 else 0
        loss = self.loss_function(X, y)
        
        return {
            'accuracy': accuracy,
            'loss': loss,
            'num_samples': len(X)
        }
    
    def get_state(self) -> Dict[str, Any]:
        """Obtener estado completo del trainer"""
        return {
            'num_qutrits': self.num_qutrits,
            'num_layers': self.num_layers,
            'parameters': self.parameters,
            'training_history': self.training_history
        }
