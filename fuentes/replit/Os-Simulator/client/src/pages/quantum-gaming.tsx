import { useState, useEffect, useRef, useCallback } from "react";
import { Link } from "wouter";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { ArrowLeft, Atom, Gamepad2, Trophy, Zap, Brain, Dice6 } from "lucide-react";

interface QuantumState {
  alpha: number;
  beta: number;
}

function QuantumCoinGame() {
  const [coin, setCoin] = useState<QuantumState>({ alpha: 0.707, beta: 0.707 });
  const [measured, setMeasured] = useState<"heads" | "tails" | null>(null);
  const [score, setScore] = useState({ heads: 0, tails: 0 });
  const [isSpinning, setIsSpinning] = useState(false);

  const applyHadamard = () => {
    setIsSpinning(true);
    setMeasured(null);
    setCoin({ alpha: 0.707, beta: 0.707 });
    setTimeout(() => setIsSpinning(false), 500);
  };

  const measure = () => {
    const prob = coin.alpha * coin.alpha;
    const result = Math.random() < prob ? "heads" : "tails";
    setMeasured(result);
    setCoin(result === "heads" ? { alpha: 1, beta: 0 } : { alpha: 0, beta: 1 });
    setScore(prev => ({ ...prev, [result]: prev[result] + 1 }));
  };

  return (
    <div className="space-y-4">
      <div className="flex justify-center">
        <div className={`w-32 h-32 rounded-full border-4 flex items-center justify-center text-2xl font-bold transition-all duration-500 ${
          isSpinning ? "animate-spin border-purple-500 bg-purple-500/20" :
          measured === "heads" ? "border-green-500 bg-green-500/20 text-green-400" :
          measured === "tails" ? "border-red-500 bg-red-500/20 text-red-400" :
          "border-primary/50 bg-primary/10"
        }`}>
          {isSpinning ? "⟨ψ⟩" : measured ? (measured === "heads" ? "|0⟩" : "|1⟩") : "|ψ⟩"}
        </div>
      </div>
      
      <div className="text-center text-sm font-mono text-muted-foreground">
        α² = {(coin.alpha * coin.alpha * 100).toFixed(1)}% | β² = {(coin.beta * coin.beta * 100).toFixed(1)}%
      </div>
      
      <div className="flex justify-center gap-2">
        <Button onClick={applyHadamard} variant="outline" className="gap-2" data-testid="btn-hadamard">
          <Zap className="w-4 h-4" />
          Hadamard
        </Button>
        <Button onClick={measure} disabled={isSpinning} className="gap-2" data-testid="btn-measure">
          <Atom className="w-4 h-4" />
          Medir
        </Button>
      </div>
      
      <div className="flex justify-center gap-4 text-sm font-mono">
        <span className="text-green-400">Heads: {score.heads}</span>
        <span className="text-red-400">Tails: {score.tails}</span>
      </div>
    </div>
  );
}

function EntanglementPuzzle() {
  const [particles, setParticles] = useState([
    { id: 1, spin: null as "up" | "down" | null, entangledWith: 2 },
    { id: 2, spin: null as "up" | "down" | null, entangledWith: 1 },
  ]);
  const [moves, setMoves] = useState(0);
  const [wins, setWins] = useState(0);

  const entangle = () => {
    setParticles([
      { id: 1, spin: null, entangledWith: 2 },
      { id: 2, spin: null, entangledWith: 1 },
    ]);
    setMoves(0);
  };

  const measureParticle = (id: number) => {
    if (particles.find(p => p.id === id)?.spin !== null) return;
    
    const spin = Math.random() < 0.5 ? "up" : "down";
    const oppositeSpin = spin === "up" ? "down" : "up";
    
    setParticles(prev => prev.map(p => {
      if (p.id === id) return { ...p, spin };
      if (p.entangledWith === id) return { ...p, spin: oppositeSpin };
      return p;
    }));
    
    setMoves(m => m + 1);
    if (spin === "up") setWins(w => w + 1);
  };

  return (
    <div className="space-y-4">
      <div className="flex justify-center gap-8">
        {particles.map(p => (
          <div
            key={p.id}
            onClick={() => measureParticle(p.id)}
            className={`w-20 h-20 rounded-full border-2 flex items-center justify-center cursor-pointer transition-all ${
              p.spin === "up" ? "border-green-500 bg-green-500/20 text-green-400" :
              p.spin === "down" ? "border-red-500 bg-red-500/20 text-red-400" :
              "border-purple-500 bg-purple-500/20 text-purple-400 animate-pulse"
            }`}
            data-testid={`particle-${p.id}`}
          >
            {p.spin === "up" ? "↑" : p.spin === "down" ? "↓" : "⟨Ψ⟩"}
          </div>
        ))}
      </div>
      
      {particles[0].spin === null && (
        <div className="text-center text-sm text-purple-400 font-mono animate-pulse">
          ╍╍╍ Entrelazamiento Cuántico ╍╍╍
        </div>
      )}
      
      <div className="text-center text-sm font-mono text-muted-foreground">
        Mide una partícula y observa el colapso instantáneo de su pareja
      </div>
      
      <div className="flex justify-center gap-2">
        <Button onClick={entangle} variant="outline" className="gap-2" data-testid="btn-entangle">
          <Brain className="w-4 h-4" />
          Re-Entrelazar
        </Button>
      </div>
      
      <div className="flex justify-center gap-4 text-sm font-mono">
        <span>Mediciones: {moves}</span>
        <span className="text-green-400">Spin Up: {wins}</span>
      </div>
    </div>
  );
}

function SuperpositionMaze() {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [position, setPosition] = useState({ x: 50, y: 250 });
  const [superpositions, setSuperpositions] = useState<Array<{x: number, y: number}>>([]);
  const [collapsed, setCollapsed] = useState(false);
  const [score, setScore] = useState(0);
  const goal = { x: 450, y: 250 };

  const split = () => {
    if (superpositions.length >= 4) return;
    const newPositions = [
      { x: position.x, y: position.y - 30 },
      { x: position.x, y: position.y + 30 },
    ];
    setSuperpositions(prev => [...prev, ...newPositions]);
  };

  const collapse = () => {
    if (superpositions.length === 0) return;
    const random = superpositions[Math.floor(Math.random() * superpositions.length)];
    setPosition(random);
    setSuperpositions([]);
    setCollapsed(true);
    setTimeout(() => setCollapsed(false), 300);
    
    const dist = Math.sqrt(Math.pow(random.x - goal.x, 2) + Math.pow(random.y - goal.y, 2));
    if (dist < 30) {
      setScore(s => s + 100);
    }
  };

  const move = (dx: number, dy: number) => {
    if (superpositions.length > 0) {
      setSuperpositions(prev => prev.map(p => ({
        x: Math.max(10, Math.min(490, p.x + dx)),
        y: Math.max(10, Math.min(490, p.y + dy))
      })));
    } else {
      setPosition(prev => ({
        x: Math.max(10, Math.min(490, prev.x + dx)),
        y: Math.max(10, Math.min(490, prev.y + dy))
      }));
    }
  };

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    ctx.fillStyle = "#000";
    ctx.fillRect(0, 0, 500, 500);
    
    ctx.strokeStyle = "#0f03";
    for (let i = 0; i < 500; i += 20) {
      ctx.beginPath();
      ctx.moveTo(i, 0);
      ctx.lineTo(i, 500);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(0, i);
      ctx.lineTo(500, i);
      ctx.stroke();
    }

    ctx.fillStyle = "#0f0";
    ctx.beginPath();
    ctx.arc(goal.x, goal.y, 20, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#000";
    ctx.font = "12px monospace";
    ctx.textAlign = "center";
    ctx.fillText("GOAL", goal.x, goal.y + 4);

    superpositions.forEach((p, i) => {
      ctx.fillStyle = `rgba(128, 0, 255, ${0.5 - i * 0.1})`;
      ctx.beginPath();
      ctx.arc(p.x, p.y, 15, 0, Math.PI * 2);
      ctx.fill();
    });

    ctx.fillStyle = collapsed ? "#fff" : "#0ff";
    ctx.beginPath();
    ctx.arc(position.x, position.y, 12, 0, Math.PI * 2);
    ctx.fill();
  }, [position, superpositions, collapsed]);

  return (
    <div className="space-y-4">
      <canvas
        ref={canvasRef}
        width={500}
        height={500}
        className="border border-primary/30 rounded mx-auto"
        style={{ maxWidth: "100%", height: "auto" }}
      />
      
      <div className="flex justify-center gap-2 flex-wrap">
        <Button onClick={() => move(-20, 0)} variant="outline" size="sm" data-testid="btn-move-left">←</Button>
        <Button onClick={() => move(0, -20)} variant="outline" size="sm" data-testid="btn-move-up">↑</Button>
        <Button onClick={() => move(0, 20)} variant="outline" size="sm" data-testid="btn-move-down">↓</Button>
        <Button onClick={() => move(20, 0)} variant="outline" size="sm" data-testid="btn-move-right">→</Button>
        <Button onClick={split} variant="outline" size="sm" className="text-purple-400" data-testid="btn-split">
          Split
        </Button>
        <Button onClick={collapse} variant="outline" size="sm" className="text-cyan-400" data-testid="btn-collapse">
          Collapse
        </Button>
      </div>
      
      <div className="text-center font-mono text-sm">
        <span className="text-primary">Superposiciones: {superpositions.length}</span>
        {" | "}
        <span className="text-green-400">Puntos: {score}</span>
      </div>
    </div>
  );
}

function QuantumDice() {
  const [dice, setDice] = useState<number[]>([1, 1]);
  const [isRolling, setIsRolling] = useState(false);
  const [entangled, setEntangled] = useState(false);
  const [history, setHistory] = useState<number[]>([]);

  const roll = () => {
    setIsRolling(true);
    
    setTimeout(() => {
      let d1 = Math.floor(Math.random() * 6) + 1;
      let d2: number;
      
      if (entangled) {
        d2 = 7 - d1;
      } else {
        d2 = Math.floor(Math.random() * 6) + 1;
      }
      
      setDice([d1, d2]);
      setHistory(prev => [...prev.slice(-9), d1 + d2]);
      setIsRolling(false);
    }, 800);
  };

  return (
    <div className="space-y-4">
      <div className="flex justify-center gap-8">
        {dice.map((d, i) => (
          <div
            key={i}
            className={`w-20 h-20 rounded-lg border-2 flex items-center justify-center text-3xl font-bold transition-all ${
              isRolling ? "animate-bounce border-purple-500 bg-purple-500/20" :
              entangled ? "border-cyan-500 bg-cyan-500/20 text-cyan-400" :
              "border-primary/50 bg-primary/10"
            }`}
          >
            {isRolling ? "?" : d}
          </div>
        ))}
      </div>
      
      {entangled && (
        <div className="text-center text-sm text-cyan-400 font-mono">
          ⟨ Dados Entrelazados: siempre suman 7 ⟩
        </div>
      )}
      
      <div className="flex justify-center gap-2">
        <Button onClick={roll} disabled={isRolling} className="gap-2" data-testid="btn-roll">
          <Dice6 className="w-4 h-4" />
          Lanzar
        </Button>
        <Button 
          onClick={() => setEntangled(!entangled)} 
          variant={entangled ? "default" : "outline"}
          className="gap-2"
          data-testid="btn-entangle-dice"
        >
          <Atom className="w-4 h-4" />
          {entangled ? "Desenredar" : "Entrelazar"}
        </Button>
      </div>
      
      <div className="text-center text-sm font-mono text-muted-foreground">
        Historial: [{history.join(", ")}]
      </div>
    </div>
  );
}

export default function QuantumGamingPage() {
  return (
    <div className="min-h-screen bg-background p-4">
      <header className="mb-6">
        <div className="flex items-center gap-4 mb-4">
          <Link href="/">
            <Button variant="outline" size="sm" className="gap-2" data-testid="btn-back">
              <ArrowLeft className="w-4 h-4" />
              Volver
            </Button>
          </Link>
          <div className="flex items-center gap-2">
            <Gamepad2 className="w-6 h-6 text-primary" />
            <h1 className="text-2xl font-bold font-mono text-primary">Quantum Gaming Arena</h1>
          </div>
          <Badge variant="outline" className="ml-auto">
            <Trophy className="w-3 h-3 mr-1" />
            Juegos Cuánticos
          </Badge>
        </div>
        <p className="text-sm text-muted-foreground font-mono">
          Explora los principios de la mecánica cuántica a través de juegos interactivos
        </p>
      </header>

      <Tabs defaultValue="coin" className="space-y-4">
        <TabsList className="grid grid-cols-4 w-full max-w-2xl mx-auto">
          <TabsTrigger value="coin" className="font-mono text-xs" data-testid="tab-coin">
            Moneda Cuántica
          </TabsTrigger>
          <TabsTrigger value="entangle" className="font-mono text-xs" data-testid="tab-entangle">
            Entrelazamiento
          </TabsTrigger>
          <TabsTrigger value="maze" className="font-mono text-xs" data-testid="tab-maze">
            Laberinto
          </TabsTrigger>
          <TabsTrigger value="dice" className="font-mono text-xs" data-testid="tab-dice">
            Dados Cuánticos
          </TabsTrigger>
        </TabsList>

        <TabsContent value="coin">
          <Card className="max-w-lg mx-auto border-primary/20">
            <CardHeader>
              <CardTitle className="font-mono text-primary flex items-center gap-2">
                <Atom className="w-5 h-5" />
                Moneda Cuántica
              </CardTitle>
              <CardDescription>
                Una moneda en superposición. Aplica Hadamard para ponerla en superposición, 
                luego mide para colapsar su estado.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <QuantumCoinGame />
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="entangle">
          <Card className="max-w-lg mx-auto border-purple-500/20">
            <CardHeader>
              <CardTitle className="font-mono text-purple-400 flex items-center gap-2">
                <Brain className="w-5 h-5" />
                Puzzle de Entrelazamiento
              </CardTitle>
              <CardDescription>
                Dos partículas entrelazadas. Al medir una, la otra colapsa instantáneamente 
                al estado opuesto - sin importar la distancia.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <EntanglementPuzzle />
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="maze">
          <Card className="max-w-xl mx-auto border-cyan-500/20">
            <CardHeader>
              <CardTitle className="font-mono text-cyan-400 flex items-center gap-2">
                <Zap className="w-5 h-5" />
                Laberinto de Superposición
              </CardTitle>
              <CardDescription>
                Navega usando superposición cuántica. Divide tu posición en múltiples 
                estados y colapsa en el momento correcto para llegar a la meta.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <SuperpositionMaze />
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="dice">
          <Card className="max-w-lg mx-auto border-green-500/20">
            <CardHeader>
              <CardTitle className="font-mono text-green-400 flex items-center gap-2">
                <Dice6 className="w-5 h-5" />
                Dados Cuánticos
              </CardTitle>
              <CardDescription>
                Dados que pueden entrelazarse. Cuando están entrelazados, sus resultados 
                siempre suman 7 - una correlación perfecta.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <QuantumDice />
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}
