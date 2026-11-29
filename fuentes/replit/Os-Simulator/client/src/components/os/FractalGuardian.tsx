import { useState, useEffect, useCallback, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Shield, Zap, Heart, Trophy, RotateCcw } from "lucide-react";
import { Button } from "@/components/ui/button";

interface Position {
  x: number;
  y: number;
}

interface FractalCell {
  type: "wall" | "path" | "core" | "player" | "threat" | "powerup";
  fractalDepth: number;
}

export function FractalGuardian() {
  const [gameState, setGameState] = useState<"menu" | "playing" | "won" | "lost">("menu");
  const [level, setLevel] = useState(1);
  const [score, setScore] = useState(0);
  const [lives, setLives] = useState(3);
  const [playerPos, setPlayerPos] = useState<Position>({ x: 1, y: 1 });
  const [threats, setThreats] = useState<Position[]>([]);
  const [powerups, setPowerups] = useState<Position[]>([]);
  const [shieldActive, setShieldActive] = useState(false);
  const gridSize = 11;
  const gameRef = useRef<HTMLDivElement>(null);

  const generateFractalMaze = useCallback((size: number, depth: number): FractalCell[][] => {
    const grid: FractalCell[][] = Array(size).fill(null).map(() =>
      Array(size).fill(null).map(() => ({ type: "path" as const, fractalDepth: 0 }))
    );

    const generateFractal = (x: number, y: number, w: number, h: number, d: number) => {
      if (d > depth || w < 3 || h < 3) return;

      for (let i = x; i < x + w && i < size; i++) {
        if (i >= 0 && i < size) {
          if (y >= 0 && y < size) grid[y][i] = { type: "wall", fractalDepth: d };
          if (y + h - 1 >= 0 && y + h - 1 < size) grid[y + h - 1][i] = { type: "wall", fractalDepth: d };
        }
      }
      for (let j = y; j < y + h && j < size; j++) {
        if (j >= 0 && j < size) {
          if (x >= 0 && x < size) grid[j][x] = { type: "wall", fractalDepth: d };
          if (x + w - 1 >= 0 && x + w - 1 < size) grid[j][x + w - 1] = { type: "wall", fractalDepth: d };
        }
      }

      const gapY = y + Math.floor(h / 2);
      const gapX = x + Math.floor(w / 2);
      if (gapX > 0 && gapX < size && gapY > 0 && gapY < size) {
        grid[gapY][x] = { type: "path", fractalDepth: 0 };
        grid[gapY][x + w - 1] = { type: "path", fractalDepth: 0 };
        grid[y][gapX] = { type: "path", fractalDepth: 0 };
        grid[y + h - 1][gapX] = { type: "path", fractalDepth: 0 };
      }

      const nw = Math.floor(w / 2);
      const nh = Math.floor(h / 2);
      generateFractal(x + 1, y + 1, nw - 1, nh - 1, d + 1);
      generateFractal(x + nw, y + 1, nw - 1, nh - 1, d + 1);
      generateFractal(x + 1, y + nh, nw - 1, nh - 1, d + 1);
      generateFractal(x + nw, y + nh, nw - 1, nh - 1, d + 1);
    };

    generateFractal(0, 0, size, size, 1);

    const center = Math.floor(size / 2);
    grid[center][center] = { type: "core", fractalDepth: 0 };
    grid[1][1] = { type: "path", fractalDepth: 0 };

    return grid;
  }, []);

  const [maze, setMaze] = useState<FractalCell[][]>(() => generateFractalMaze(gridSize, level + 1));

  const startGame = () => {
    setGameState("playing");
    setScore(0);
    setLives(3);
    setLevel(1);
    setPlayerPos({ x: 1, y: 1 });
    setMaze(generateFractalMaze(gridSize, 2));
    setThreats([{ x: gridSize - 2, y: gridSize - 2 }]);
    setPowerups([{ x: 3, y: 3 }, { x: gridSize - 4, y: 3 }]);
    setShieldActive(false);
    gameRef.current?.focus();
  };

  const movePlayer = useCallback((dx: number, dy: number) => {
    if (gameState !== "playing") return;
    
    setPlayerPos(prev => {
      const newX = prev.x + dx;
      const newY = prev.y + dy;
      
      if (newX < 0 || newX >= gridSize || newY < 0 || newY >= gridSize) return prev;
      if (maze[newY][newX].type === "wall") return prev;
      
      if (maze[newY][newX].type === "core") {
        setScore(s => s + 100 * level);
        setLevel(l => {
          const newLevel = l + 1;
          if (newLevel > 5) {
            setGameState("won");
          } else {
            setMaze(generateFractalMaze(gridSize, newLevel + 1));
            setThreats(Array(newLevel).fill(null).map(() => ({
              x: Math.floor(Math.random() * (gridSize - 4)) + 2,
              y: Math.floor(Math.random() * (gridSize - 4)) + 2,
            })));
          }
          return newLevel;
        });
        return { x: 1, y: 1 };
      }
      
      return { x: newX, y: newY };
    });
  }, [gameState, maze, level, generateFractalMaze]);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (gameState !== "playing") return;
      
      switch (e.key) {
        case "ArrowUp": case "w": movePlayer(0, -1); break;
        case "ArrowDown": case "s": movePlayer(0, 1); break;
        case "ArrowLeft": case "a": movePlayer(-1, 0); break;
        case "ArrowRight": case "d": movePlayer(1, 0); break;
      }
    };
    
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [movePlayer, gameState]);

  useEffect(() => {
    if (gameState !== "playing") return;
    
    const interval = setInterval(() => {
      setThreats(prev => prev.map(t => {
        const dx = Math.sign(playerPos.x - t.x);
        const dy = Math.sign(playerPos.y - t.y);
        const newX = t.x + (Math.random() > 0.5 ? dx : 0);
        const newY = t.y + (Math.random() > 0.5 ? dy : 0);
        
        if (newX >= 0 && newX < gridSize && newY >= 0 && newY < gridSize) {
          if (maze[newY][newX].type !== "wall") {
            return { x: newX, y: newY };
          }
        }
        return t;
      }));
    }, 500);
    
    return () => clearInterval(interval);
  }, [gameState, playerPos, maze]);

  useEffect(() => {
    if (gameState !== "playing") return;
    
    threats.forEach(t => {
      if (t.x === playerPos.x && t.y === playerPos.y) {
        if (shieldActive) {
          setShieldActive(false);
        } else {
          setLives(l => {
            const newLives = l - 1;
            if (newLives <= 0) {
              setGameState("lost");
            }
            return newLives;
          });
          setPlayerPos({ x: 1, y: 1 });
        }
      }
    });
    
    setPowerups(prev => prev.filter(p => {
      if (p.x === playerPos.x && p.y === playerPos.y) {
        setShieldActive(true);
        setScore(s => s + 25);
        return false;
      }
      return true;
    }));
  }, [playerPos, threats, shieldActive, gameState]);

  const getCellColor = (cell: FractalCell, x: number, y: number) => {
    if (playerPos.x === x && playerPos.y === y) return shieldActive ? "#00ffff" : "#00ff88";
    if (threats.some(t => t.x === x && t.y === y)) return "#ff0044";
    if (powerups.some(p => p.x === x && p.y === y)) return "#ffd700";
    if (cell.type === "core") return "#ff00ff";
    if (cell.type === "wall") {
      const intensity = 0.3 + (cell.fractalDepth * 0.15);
      return `rgba(0, 100, 100, ${intensity})`;
    }
    return "rgba(0, 20, 20, 0.5)";
  };

  return (
    <motion.div 
      ref={gameRef}
      className="bg-gray-900/90 rounded-lg border border-purple-800 p-4 outline-none"
      tabIndex={0}
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      data-testid="fractal-guardian"
    >
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <Shield className="w-5 h-5 text-purple-400" />
          <span className="text-sm font-bold text-purple-400">FRACTAL GUARDIAN</span>
        </div>
        <div className="flex items-center gap-3 text-xs">
          <span className="text-yellow-400 flex items-center gap-1">
            <Trophy className="w-3 h-3" /> {score}
          </span>
          <span className="text-red-400 flex items-center gap-1">
            <Heart className="w-3 h-3" /> {lives}
          </span>
          <span className="text-cyan-400">Lv.{level}</span>
        </div>
      </div>

      <AnimatePresence mode="wait">
        {gameState === "menu" && (
          <motion.div
            key="menu"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="text-center py-8"
          >
            <p className="text-gray-400 text-sm mb-4">
              Navega el laberinto fractal auto-similar.<br/>
              Protege el núcleo. Evita las amenazas.
            </p>
            <Button onClick={startGame} className="bg-purple-700 hover:bg-purple-600" data-testid="btn-start-game">
              <Zap className="w-4 h-4 mr-2" />
              Iniciar Misión
            </Button>
          </motion.div>
        )}

        {gameState === "playing" && (
          <motion.div
            key="game"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="space-y-2"
          >
            <div 
              className="grid gap-0.5 mx-auto"
              style={{ 
                gridTemplateColumns: `repeat(${gridSize}, 1fr)`,
                maxWidth: "300px"
              }}
            >
              {maze.map((row, y) =>
                row.map((cell, x) => (
                  <motion.div
                    key={`${x}-${y}`}
                    className="aspect-square rounded-sm"
                    style={{ backgroundColor: getCellColor(cell, x, y) }}
                    animate={{
                      scale: playerPos.x === x && playerPos.y === y ? [1, 1.2, 1] : 1,
                    }}
                    transition={{ duration: 0.2 }}
                  />
                ))
              )}
            </div>
            <p className="text-xs text-gray-500 text-center">
              Usa ↑↓←→ o WASD para moverte
            </p>
          </motion.div>
        )}

        {(gameState === "won" || gameState === "lost") && (
          <motion.div
            key="end"
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            className="text-center py-8"
          >
            <h3 className={`text-xl font-bold mb-2 ${gameState === "won" ? "text-green-400" : "text-red-400"}`}>
              {gameState === "won" ? "¡VICTORIA!" : "GAME OVER"}
            </h3>
            <p className="text-yellow-400 mb-4">Puntuación: {score}</p>
            <Button onClick={startGame} variant="outline" className="border-purple-700" data-testid="btn-restart">
              <RotateCcw className="w-4 h-4 mr-2" />
              Reintentar
            </Button>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
