import { useState, useCallback } from 'react';

export interface TutorialStep {
  id: string;
  title: string;
  description: string;
  targetElement?: string;
  command?: string;
  waitForCommand?: boolean;
  highlight?: 'terminal' | 'processes' | 'memory' | 'resonance' | 'qml' | 'controls' | 'ternary-bus';
  position?: 'top' | 'bottom' | 'left' | 'right' | 'center';
}

const tutorialSteps: TutorialStep[] = [
  {
    id: 'welcome',
    title: '¡Bienvenido a SistemaGPT!',
    description: 'Este es un simulador de sistema operativo cuántico basado en lógica ternaria. Te guiaré a través de los conceptos básicos. Haz clic en "Siguiente" para continuar.',
    position: 'center'
  },
  {
    id: 'terminal',
    title: 'La Terminal',
    description: 'Este es tu punto de entrada al sistema. Aquí escribes comandos para interactuar con el kernel cuántico. Escribe "help" para ver los comandos disponibles.',
    highlight: 'terminal',
    command: 'help',
    waitForCommand: true,
    position: 'right'
  },
  {
    id: 'controls',
    title: 'Controles del Sistema',
    description: 'Usa estos botones para controlar el tiempo del sistema. "Play" inicia el reloj del kernel, "Pause" lo detiene, y "Reset" reinicia todo el estado.',
    highlight: 'controls',
    position: 'bottom'
  },
  {
    id: 'fork_process',
    title: 'Crear un Proceso',
    description: 'Vamos a crear tu primer proceso cuántico. Escribe "fork proceso1" en la terminal. Esto creará un proceso con un Return Node automático (Ley Zero-Sum).',
    highlight: 'terminal',
    command: 'fork',
    waitForCommand: true,
    position: 'right'
  },
  {
    id: 'processes',
    title: 'Visor de Procesos',
    description: '¡Excelente! Aquí puedes ver tus procesos activos. Cada proceso tiene un "spin" cuántico (+1, 0, -1) que afecta su comportamiento. Los procesos están entrelazados con sus Return Nodes.',
    highlight: 'processes',
    position: 'left'
  },
  {
    id: 'alloc_memory',
    title: 'Asignar Memoria',
    description: 'Ahora asignemos memoria ternaria. Escribe "alloc 5" para asignar 5 bloques de memoria con polaridad ternaria aleatoria.',
    highlight: 'terminal',
    command: 'alloc',
    waitForCommand: true,
    position: 'right'
  },
  {
    id: 'memory',
    title: 'Mapa de Memoria',
    description: 'El mapa muestra la memoria en 3 estados: Rojo (-1/Sombra), Gris (0/Vacío), Verde (+1/Luz). Las esferas doradas son Return Nodes - representan el balance energético Σ=0.',
    highlight: 'memory',
    position: 'left'
  },
  {
    id: 'ternary_bus',
    title: 'Bus Ternario',
    description: 'Este bus muestra los 3 canales de datos ternarios en tiempo real. Cada canal transporta valores -1, 0, o +1. La entropía del sistema se calcula desde estos valores.',
    highlight: 'ternary-bus',
    position: 'bottom'
  },
  {
    id: 'tick',
    title: 'Ejecutar Tick',
    description: 'Escribe "tick" para avanzar un ciclo del kernel. Esto actualiza el estado cuántico, la entropía, y puede generar eventos espontáneos como SPARK o DECAY.',
    highlight: 'terminal',
    command: 'tick',
    waitForCommand: true,
    position: 'right'
  },
  {
    id: 'base_mode',
    title: 'Cambiar Base Numérica',
    description: 'Escribe "base 3" para cambiar a modo ternario puro, o "base 2" para binario. Esto afecta cómo el sistema procesa la información.',
    highlight: 'terminal',
    command: 'base',
    waitForCommand: true,
    position: 'right'
  },
  {
    id: 'resonance',
    title: 'Resonancia Multivector',
    description: 'El radar muestra 4 dimensiones de salud del sistema: Bio, Social, Tech y Cosmic. Cuando todas están balanceadas y el estrés es bajo, el sistema entra en "respiración autopoiética".',
    highlight: 'resonance',
    position: 'left'
  },
  {
    id: 'qml',
    title: 'Quantum Machine Learning',
    description: 'El panel QML te permite entrenar algoritmos cuánticos con datos ternarios. Usa el botón "Modo Sueño" para generar datos sintéticos y entrenar el modelo automáticamente.',
    highlight: 'qml',
    position: 'left'
  },
  {
    id: 'complete',
    title: '¡Tutorial Completado!',
    description: 'Ahora conoces los conceptos básicos. Explora comandos como "dream" para entrenamiento pasivo, "release" para liberar procesos, o "mint paradox" para duplicación Banach-Tarski. ¡Buena suerte!',
    position: 'center'
  }
];

export function useTutorial() {
  const [isActive, setIsActive] = useState(false);
  const [currentStepIndex, setCurrentStepIndex] = useState(0);
  const [completedSteps, setCompletedSteps] = useState<Set<string>>(new Set());
  const [awaitingCommand, setAwaitingCommand] = useState(false);

  const currentStep = tutorialSteps[currentStepIndex];
  const totalSteps = tutorialSteps.length;
  const progress = ((currentStepIndex + 1) / totalSteps) * 100;

  const startTutorial = useCallback(() => {
    setIsActive(true);
    setCurrentStepIndex(0);
    setCompletedSteps(new Set());
    setAwaitingCommand(tutorialSteps[0]?.waitForCommand || false);
  }, []);

  const endTutorial = useCallback(() => {
    setIsActive(false);
    setCurrentStepIndex(0);
    setAwaitingCommand(false);
  }, []);

  const nextStep = useCallback(() => {
    if (currentStepIndex < tutorialSteps.length - 1) {
      setCompletedSteps(prev => new Set(Array.from(prev).concat(currentStep.id)));
      setCurrentStepIndex(prev => prev + 1);
      setAwaitingCommand(tutorialSteps[currentStepIndex + 1]?.waitForCommand || false);
    } else {
      endTutorial();
    }
  }, [currentStepIndex, currentStep, endTutorial]);

  const prevStep = useCallback(() => {
    if (currentStepIndex > 0) {
      setCurrentStepIndex(prev => prev - 1);
      setAwaitingCommand(false);
    }
  }, [currentStepIndex]);

  const skipToStep = useCallback((stepId: string) => {
    const index = tutorialSteps.findIndex(s => s.id === stepId);
    if (index !== -1) {
      setCurrentStepIndex(index);
      setAwaitingCommand(tutorialSteps[index]?.waitForCommand || false);
    }
  }, []);

  const onCommandExecuted = useCallback((command: string) => {
    if (!isActive || !currentStep?.waitForCommand) return;
    
    const cmdLower = command.toLowerCase().trim();
    const expectedCmd = currentStep.command?.toLowerCase();
    
    if (expectedCmd && cmdLower.startsWith(expectedCmd)) {
      setAwaitingCommand(false);
      setTimeout(() => {
        nextStep();
      }, 1500);
    }
  }, [isActive, currentStep, nextStep]);

  return {
    isActive,
    currentStep,
    currentStepIndex,
    totalSteps,
    progress,
    completedSteps,
    awaitingCommand,
    startTutorial,
    endTutorial,
    nextStep,
    prevStep,
    skipToStep,
    onCommandExecuted
  };
}
