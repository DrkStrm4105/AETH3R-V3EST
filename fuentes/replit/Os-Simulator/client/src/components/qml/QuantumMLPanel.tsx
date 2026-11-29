import { useState } from 'react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Progress } from '@/components/ui/progress';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';

interface QMLPanelProps {
  className?: string;
}

interface TrainingMetrics {
  accuracy: number;
  loss: number;
  num_samples: number;
}

interface TrainingHistory {
  history: number[];
  metrics: TrainingMetrics;
  final_loss: number;
}

export function QuantumMLPanel({ className }: QMLPanelProps) {
  const [numQutrits, setNumQutrits] = useState(3);
  const [numLayers, setNumLayers] = useState(2);
  const [epochs, setEpochs] = useState(10);
  const [learningRate, setLearningRate] = useState(0.05);
  const [nSamples, setNSamples] = useState(50);
  const [nFeatures, setNFeatures] = useState(3);
  
  const [isTraining, setIsTraining] = useState(false);
  const [trainingResults, setTrainingResults] = useState<TrainingHistory | null>(null);
  const [status, setStatus] = useState('');

  const initializeTrainer = async () => {
    setStatus('Inicializando trainer...');
    try {
      await fetch('/api/qml/trainer/init', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ num_qutrits: numQutrits, num_layers: numLayers })
      });
      setStatus('✓ Trainer inicializado');
    } catch (error) {
      setStatus('✗ Error al inicializar trainer');
    }
  };

  const createDataset = async () => {
    setStatus('Generando dataset ternario...');
    try {
      await fetch('/api/qml/dataset', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          type: 'classification',
          n_samples: nSamples,
          n_features: nFeatures
        })
      });
      setStatus(`✓ Dataset creado: ${nSamples} muestras`);
    } catch (error) {
      setStatus('✗ Error al crear dataset');
    }
  };

  const trainModel = async () => {
    setIsTraining(true);
    setStatus('Entrenando modelo cuántico...');
    try {
      const response = await fetch('/api/qml/train', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ epochs, learning_rate: learningRate })
      });
      const data = await response.json();
      setTrainingResults(data);
      setStatus(`✓ Entrenamiento completo - Accuracy: ${(data.metrics.accuracy * 100).toFixed(1)}%`);
    } catch (error) {
      setStatus('✗ Error durante entrenamiento');
    } finally {
      setIsTraining(false);
    }
  };

  const runFullPipeline = async () => {
    await createDataset();
    await initializeTrainer();
    await trainModel();
  };

  const [isDreaming, setIsDreaming] = useState(false);
  
  const runDreamMode = async () => {
    setIsDreaming(true);
    setStatus('💤 Entrando en modo sueño...');
    try {
      const response = await fetch('/api/cmd', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ command: 'dream 5000' })
      });
      const data = await response.json();
      
      // Check both quantum and quantumState for compatibility
      if (data.quantumState?.dream_complete || data.quantum?.dream_complete) {
        setStatus('✓ Modo sueño completado. Entrenando con datos sintéticos...');
        // Auto-train with dream data
        await createDataset();
        await initializeTrainer();
        await trainModel();
      } else {
        setStatus('✓ Modo sueño completado.');
      }
    } catch (error) {
      setStatus('✗ Error en modo sueño');
    } finally {
      setIsDreaming(false);
    }
  };

  return (
    <div className={className}>
      <Tabs defaultValue="train" className="w-full">
        <TabsList className="grid w-full grid-cols-3" data-testid="tabs-qml">
          <TabsTrigger value="train" data-testid="tab-train">Entrenamiento</TabsTrigger>
          <TabsTrigger value="circuit" data-testid="tab-circuit">Circuito</TabsTrigger>
          <TabsTrigger value="results" data-testid="tab-results">Resultados</TabsTrigger>
        </TabsList>

        <TabsContent value="train" className="space-y-4">
          <Card className="p-4 bg-black/40 border-cyan-500/30">
            <h3 className="text-sm font-bold text-cyan-400 mb-3" data-testid="heading-qml">⚛️ Quantum Machine Learning</h3>
            
            <div className="grid grid-cols-2 gap-3 mb-4">
              <div>
                <Label className="text-xs text-gray-400">Qutrits</Label>
                <Input
                  type="number"
                  value={numQutrits}
                  onChange={(e) => setNumQutrits(parseInt(e.target.value))}
                  className="h-8 bg-black/50 border-cyan-500/30"
                  min={1}
                  max={5}
                  data-testid="input-qutrits"
                />
              </div>
              <div>
                <Label className="text-xs text-gray-400">Layers</Label>
                <Input
                  type="number"
                  value={numLayers}
                  onChange={(e) => setNumLayers(parseInt(e.target.value))}
                  className="h-8 bg-black/50 border-cyan-500/30"
                  min={1}
                  max={5}
                  data-testid="input-layers"
                />
              </div>
              <div>
                <Label className="text-xs text-gray-400">Muestras</Label>
                <Input
                  type="number"
                  value={nSamples}
                  onChange={(e) => setNSamples(parseInt(e.target.value))}
                  className="h-8 bg-black/50 border-cyan-500/30"
                  min={10}
                  max={200}
                  data-testid="input-samples"
                />
              </div>
              <div>
                <Label className="text-xs text-gray-400">Épocas</Label>
                <Input
                  type="number"
                  value={epochs}
                  onChange={(e) => setEpochs(parseInt(e.target.value))}
                  className="h-8 bg-black/50 border-cyan-500/30"
                  min={1}
                  max={50}
                  data-testid="input-epochs"
                />
              </div>
            </div>

            <div className="flex gap-2 mb-4">
              <Button 
                onClick={runFullPipeline} 
                disabled={isTraining || isDreaming}
                className="flex-1 bg-cyan-500/20 hover:bg-cyan-500/30 text-cyan-400 border border-cyan-500/50"
                data-testid="button-train-qml"
              >
                {isTraining ? 'Entrenando...' : '▶ Entrenar QML'}
              </Button>
              <Button 
                onClick={runDreamMode} 
                disabled={isTraining || isDreaming}
                className="flex-1 bg-purple-500/20 hover:bg-purple-500/30 text-purple-400 border border-purple-500/50"
                data-testid="button-dream-mode"
              >
                {isDreaming ? '💤 Soñando...' : '🌙 Modo Sueño'}
              </Button>
            </div>

            {status && (
              <div className="text-xs text-cyan-300 p-2 bg-cyan-500/10 rounded border border-cyan-500/20" data-testid="text-status">
                {status}
              </div>
            )}
          </Card>
        </TabsContent>

        <TabsContent value="circuit" className="space-y-4">
          <Card className="p-4 bg-black/40 border-purple-500/30">
            <h3 className="text-sm font-bold text-purple-400 mb-3" data-testid="heading-circuit">🔬 Circuito Cuántico</h3>
            
            <div className="space-y-2">
              <div className="font-mono text-xs text-purple-300 bg-black/50 p-3 rounded border border-purple-500/20" data-testid="text-circuit-formula">
                <div>Qutrit 0: |Ψ⟩ = α|−1⟩ + β|0⟩ + γ|+1⟩</div>
                <div className="mt-2 text-gray-400">
                  Gates: H (Hadamard) → RY(θ) → RZ(φ)
                </div>
              </div>

              <div className="text-xs text-gray-500" data-testid="text-circuit-description">
                El circuito variacional aplica rotaciones parametrizadas seguidas de
                compuertas Hadamard para crear entrelazamiento ternario.
              </div>
            </div>
          </Card>
        </TabsContent>

        <TabsContent value="results" className="space-y-4">
          <Card className="p-4 bg-black/40 border-green-500/30">
            <h3 className="text-sm font-bold text-green-400 mb-3" data-testid="heading-results">📊 Resultados</h3>
            
            {trainingResults && trainingResults.metrics ? (
              <div className="space-y-3">
                <div>
                  <div className="flex justify-between text-xs mb-1">
                    <span className="text-gray-400">Accuracy</span>
                    <span className="text-green-400 font-bold" data-testid="text-accuracy">
                      {((trainingResults.metrics.accuracy ?? 0) * 100).toFixed(1)}%
                    </span>
                  </div>
                  <Progress 
                    value={(trainingResults.metrics.accuracy ?? 0) * 100} 
                    className="h-2"
                    data-testid="progress-accuracy"
                  />
                </div>

                <div className="grid grid-cols-2 gap-2 text-xs">
                  <div className="bg-black/50 p-2 rounded border border-green-500/20">
                    <div className="text-gray-400">Loss Final</div>
                    <div className="text-green-400 font-mono" data-testid="text-loss">
                      {(trainingResults.final_loss ?? 0).toFixed(3)}
                    </div>
                  </div>
                  <div className="bg-black/50 p-2 rounded border border-green-500/20">
                    <div className="text-gray-400">Muestras</div>
                    <div className="text-green-400 font-mono" data-testid="text-samples">
                      {trainingResults.metrics.num_samples ?? 0}
                    </div>
                  </div>
                </div>

                <ScrollArea className="h-24 bg-black/50 rounded border border-green-500/20 p-2" data-testid="scroll-history">
                  <div className="text-xs font-mono text-gray-400">
                    {trainingResults.history.map((loss, i) => (
                      <div key={i} className="flex justify-between" data-testid={`text-epoch-${i}`}>
                        <span>Época {i + 1}</span>
                        <span className="text-green-400">{loss.toFixed(3)}</span>
                      </div>
                    ))}
                  </div>
                </ScrollArea>
              </div>
            ) : (
              <div className="text-xs text-gray-500 text-center py-8" data-testid="text-no-results">
                No hay resultados. Entrena un modelo primero.
              </div>
            )}
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}
