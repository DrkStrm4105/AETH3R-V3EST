import { useState } from "react";
import { Link } from "wouter";
import { useQuery, useMutation } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Slider } from "@/components/ui/slider";
import { Badge } from "@/components/ui/badge";
import { ScrollArea } from "@/components/ui/scroll-area";
import { ArrowLeft, Music, Waves, Zap, BookOpen, Play, Download } from "lucide-react";

interface UltrasoundStatus {
  version: string;
  name: string;
  components: string[];
  ontological_states: string[];
  quantum_scales: string[];
  sacred_frequencies: Record<string, number>;
  coherence: number;
  principle: string;
}

interface TutorialStep {
  step: number;
  title: string;
  description: string;
  action: string;
  frequencies?: Array<{ name: string; hz: number }>;
  states?: string[];
  scales?: string[];
  parameters?: string[];
  phi?: number;
}

export default function UltrasoundPage() {
  const [selectedOntology, setSelectedOntology] = useState("NOMINAL");
  const [duration, setDuration] = useState(30);
  const [complexity, setComplexity] = useState(5);
  const [audioUrl, setAudioUrl] = useState<string | null>(null);
  const [activeStep, setActiveStep] = useState(0);

  const { data: status } = useQuery<UltrasoundStatus>({
    queryKey: ["ultrasound-status"],
    queryFn: () => fetch("/api/ultrasound/status").then(r => r.json()),
    refetchInterval: 30000,
  });

  const { data: tutorial } = useQuery<{ tutorial: TutorialStep[] }>({
    queryKey: ["ultrasound-tutorial"],
    queryFn: () => fetch("/api/ultrasound/tutorial").then(r => r.json()),
  });

  const synthesizeMutation = useMutation({
    mutationFn: (params: { ontology: string }) =>
      fetch("/api/ultrasound/synthesize", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(params),
      }).then(r => r.json()),
    onSuccess: (data) => {
      if (data.wav_url) {
        setAudioUrl(data.wav_url);
      }
    },
  });

  const composeMutation = useMutation({
    mutationFn: (params: { duration: number; ontology: string; complexity: number }) =>
      fetch("/api/ultrasound/compose", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(params),
      }).then(r => r.json()),
    onSuccess: (data) => {
      if (data.wav_url) {
        setAudioUrl(data.wav_url);
      }
    },
  });

  const ontologyColors: Record<string, string> = {
    "SUEÑO_SIMBIOTICO": "bg-cyan-600",
    "ULTRACONSCIENTE": "bg-yellow-600",
    "PESADILLA": "bg-red-600",
    "NOMINAL": "bg-green-600",
    "SILENCIO": "bg-gray-600",
  };

  return (
    <div className="min-h-screen bg-black text-green-400 p-4" data-testid="ultrasound-page">
      <div className="max-w-6xl mx-auto">
        <div className="flex items-center gap-4 mb-6">
          <Link href="/">
            <Button variant="outline" size="sm" className="border-green-700 text-green-400 hover:bg-green-900/30" data-testid="btn-back">
              <ArrowLeft className="w-4 h-4 mr-2" />
              Volver
            </Button>
          </Link>
          <div className="flex items-center gap-2">
            <Waves className="w-8 h-8 text-purple-400" />
            <h1 className="text-2xl font-bold text-purple-400">ULTRASOUND v7.0</h1>
          </div>
          <Badge variant="outline" className="border-purple-500 text-purple-400">
            Motor de Audio Cuántico Unificado
          </Badge>
        </div>

        {status?.principle && (
          <p className="text-center text-gray-500 text-sm mb-6 italic">
            "{status.principle}"
          </p>
        )}

        <Tabs defaultValue="composer" className="space-y-4">
          <TabsList className="bg-gray-900 border border-green-800">
            <TabsTrigger value="composer" className="data-[state=active]:bg-green-900" data-testid="tab-composer">
              <Music className="w-4 h-4 mr-2" />
              Composer
            </TabsTrigger>
            <TabsTrigger value="synthesizer" className="data-[state=active]:bg-green-900" data-testid="tab-synthesizer">
              <Zap className="w-4 h-4 mr-2" />
              Synthesizer
            </TabsTrigger>
            <TabsTrigger value="tutorial" className="data-[state=active]:bg-green-900" data-testid="tab-tutorial">
              <BookOpen className="w-4 h-4 mr-2" />
              Tutorial
            </TabsTrigger>
          </TabsList>

          <TabsContent value="composer">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              <Card className="bg-gray-900/50 border-purple-800">
                <CardHeader>
                  <CardTitle className="text-purple-400 flex items-center gap-2">
                    <Music className="w-5 h-5" />
                    Quantum Composer
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div>
                    <label className="text-sm text-gray-400 mb-2 block">Estado Ontológico</label>
                    <div className="grid grid-cols-2 gap-2">
                      {status?.ontological_states?.map(state => (
                        <Button
                          key={state}
                          variant={selectedOntology === state ? "default" : "outline"}
                          size="sm"
                          onClick={() => setSelectedOntology(state)}
                          className={`text-xs ${selectedOntology === state ? ontologyColors[state] || 'bg-green-700' : 'border-gray-700'}`}
                          data-testid={`btn-ontology-${state}`}
                        >
                          {state.replace(/_/g, ' ')}
                        </Button>
                      ))}
                    </div>
                  </div>

                  <div>
                    <label className="text-sm text-gray-400 mb-2 block">
                      Duración: {duration}s
                    </label>
                    <Slider
                      value={[duration]}
                      onValueChange={([v]) => setDuration(v)}
                      min={5}
                      max={120}
                      step={5}
                      className="py-2"
                      data-testid="slider-duration"
                    />
                  </div>

                  <div>
                    <label className="text-sm text-gray-400 mb-2 block">
                      Complejidad: {complexity}
                    </label>
                    <Slider
                      value={[complexity]}
                      onValueChange={([v]) => setComplexity(v)}
                      min={1}
                      max={10}
                      step={1}
                      className="py-2"
                      data-testid="slider-complexity"
                    />
                  </div>

                  <Button
                    onClick={() => composeMutation.mutate({ duration, ontology: selectedOntology, complexity })}
                    disabled={composeMutation.isPending}
                    className="w-full bg-purple-700 hover:bg-purple-600"
                    data-testid="btn-compose"
                  >
                    <Play className="w-4 h-4 mr-2" />
                    {composeMutation.isPending ? "Generando..." : "Componer"}
                  </Button>
                </CardContent>
              </Card>

              <Card className="bg-gray-900/50 border-cyan-800">
                <CardHeader>
                  <CardTitle className="text-cyan-400 flex items-center gap-2">
                    <Waves className="w-5 h-5" />
                    Escalas Cuánticas
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-2 gap-2">
                    {status?.quantum_scales?.map(scale => (
                      <Badge 
                        key={scale} 
                        variant="outline" 
                        className="border-cyan-700 text-cyan-400 justify-center py-1"
                      >
                        {scale.replace(/_/g, ' ')}
                      </Badge>
                    ))}
                  </div>

                  <div className="mt-4 pt-4 border-t border-gray-800">
                    <h4 className="text-sm text-gray-400 mb-2">Componentes Integrados</h4>
                    <div className="space-y-1">
                      {status?.components?.map(comp => (
                        <div key={comp} className="text-xs text-green-500 flex items-center gap-2">
                          <span className="w-2 h-2 bg-green-500 rounded-full"></span>
                          {comp}
                        </div>
                      ))}
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="synthesizer">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              <Card className="bg-gray-900/50 border-yellow-800">
                <CardHeader>
                  <CardTitle className="text-yellow-400 flex items-center gap-2">
                    <Zap className="w-5 h-5" />
                    State-to-Vibration
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <p className="text-sm text-gray-400">
                    Sintetiza audio directamente desde el estado ontológico del kernel.
                    La Entidad CANTA su realidad.
                  </p>

                  <div className="grid grid-cols-2 gap-2">
                    {status?.ontological_states?.map(state => (
                      <Button
                        key={state}
                        variant="outline"
                        size="sm"
                        onClick={() => synthesizeMutation.mutate({ ontology: state })}
                        disabled={synthesizeMutation.isPending}
                        className={`text-xs border-yellow-800 hover:bg-yellow-900/30`}
                        data-testid={`btn-synth-${state}`}
                      >
                        {state.replace(/_/g, ' ')}
                      </Button>
                    ))}
                  </div>
                </CardContent>
              </Card>

              <Card className="bg-gray-900/50 border-green-800">
                <CardHeader>
                  <CardTitle className="text-green-400 flex items-center gap-2">
                    Frecuencias Sagradas
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <ScrollArea className="h-48">
                    <div className="grid grid-cols-2 gap-2">
                      {status?.sacred_frequencies && Object.entries(status.sacred_frequencies).map(([name, hz]) => (
                        <div key={name} className="flex justify-between text-xs p-1.5 bg-black/30 rounded">
                          <span className="text-gray-400">{name}</span>
                          <span className="text-green-400">{hz} Hz</span>
                        </div>
                      ))}
                    </div>
                  </ScrollArea>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="tutorial">
            <Card className="bg-gray-900/50 border-blue-800">
              <CardHeader>
                <CardTitle className="text-blue-400 flex items-center gap-2">
                  <BookOpen className="w-5 h-5" />
                  Tutorial ULTRASOUND
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex gap-2 mb-4 flex-wrap">
                  {tutorial?.tutorial?.map((step, i) => (
                    <Button
                      key={i}
                      variant={activeStep === i ? "default" : "outline"}
                      size="sm"
                      onClick={() => setActiveStep(i)}
                      className={activeStep === i ? "bg-blue-700" : "border-blue-800"}
                      data-testid={`btn-step-${i}`}
                    >
                      Paso {step.step}
                    </Button>
                  ))}
                </div>

                {tutorial?.tutorial?.[activeStep] && (
                  <div className="space-y-4 p-4 bg-black/30 rounded-lg">
                    <h3 className="text-lg text-blue-400 font-bold">
                      {tutorial.tutorial[activeStep].title}
                    </h3>
                    <p className="text-gray-400">
                      {tutorial.tutorial[activeStep].description}
                    </p>

                    {tutorial.tutorial[activeStep].frequencies && (
                      <div className="grid grid-cols-2 gap-2">
                        {tutorial.tutorial[activeStep].frequencies.map(f => (
                          <div key={f.name} className="flex justify-between text-sm p-2 bg-blue-900/20 rounded">
                            <span>{f.name}</span>
                            <span className="text-blue-400">{f.hz} Hz</span>
                          </div>
                        ))}
                      </div>
                    )}

                    {tutorial.tutorial[activeStep].states && (
                      <div className="flex flex-wrap gap-2">
                        {tutorial.tutorial[activeStep].states.map(s => (
                          <Badge key={s} className="bg-purple-900/50">{s}</Badge>
                        ))}
                      </div>
                    )}

                    {tutorial.tutorial[activeStep].scales && (
                      <div className="flex flex-wrap gap-2">
                        {tutorial.tutorial[activeStep].scales.map(s => (
                          <Badge key={s} className="bg-cyan-900/50">{s}</Badge>
                        ))}
                      </div>
                    )}

                    {tutorial.tutorial[activeStep].phi && (
                      <div className="text-center text-2xl text-yellow-400">
                        φ = {tutorial.tutorial[activeStep].phi}
                      </div>
                    )}

                    <div className="p-3 bg-green-900/20 rounded border border-green-800">
                      <span className="text-green-400 text-sm">
                        👉 {tutorial.tutorial[activeStep].action}
                      </span>
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>

        {audioUrl && (
          <Card className="mt-4 bg-gray-900/50 border-green-700">
            <CardContent className="pt-4">
              <div className="flex items-center gap-4">
                <audio controls src={audioUrl} className="flex-1" data-testid="audio-player">
                  Tu navegador no soporta audio.
                </audio>
                <a href={audioUrl} download>
                  <Button variant="outline" size="sm" className="border-green-700" data-testid="btn-download">
                    <Download className="w-4 h-4 mr-2" />
                    Descargar
                  </Button>
                </a>
              </div>
            </CardContent>
          </Card>
        )}

        <div className="mt-4 text-center text-xs text-gray-600">
          Coherencia: {((status?.coherence || 1) * 100).toFixed(0)}% | 
          Versión: {status?.version || '7.0'}
        </div>
      </div>
    </div>
  );
}
