import { useState, useEffect } from 'react';
import { Switch } from "@/components/ui/switch";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { 
  Play, Pause, FastForward, RotateCcw, Zap, Eye, 
  Calendar, User, Wallet, X, Atom, Gamepad2, BarChart3, GraduationCap
} from "lucide-react";
import { Link } from "wouter";
import { EntropyIndicator } from "./EntropyIndicator";

interface TopBarProps {
  kernel: any;
  isRunning: boolean;
  onToggleRunning: () => void;
  onTick: () => void;
  onReset: () => void;
  onToggleArchitecture: (checked: boolean) => void;
  onRunE2E?: () => void;
  onRunSystem?: () => void;
  onRunStress?: () => void;
  walletBalance?: number;
  onOpenTours?: () => void;
  toursCompleted?: number;
  toursTotalCount?: number;
}

function generateNaturalName(base: number, tick: number): string {
  const prefixes = [
    'Void', 'Arch', 'Nexus', 'Shadow', 'Quantum', 'Zero', 
    'Prime', 'Echo', 'Flux', 'Node', 'Core', 'Pulse'
  ];
  const suffixes = [
    'Walker', 'Weaver', 'Keeper', 'Seeker', 'Drifter', 
    'Watcher', 'Architect', 'Phantom', 'Oracle', 'Cipher'
  ];
  
  const hash = (base * 17 + tick) % 144;
  const prefixIdx = hash % prefixes.length;
  const suffixIdx = Math.floor(hash / prefixes.length) % suffixes.length;
  
  return `${prefixes[prefixIdx]}_${suffixes[suffixIdx]}`;
}

function getDodecahedralDate(tick: number): { cycle: number; face: number; vertex: number } {
  const cycle = Math.floor(tick / 144) + 1;
  const face = (Math.floor(tick / 12) % 12) + 1;
  const vertex = (tick % 12) + 1;
  return { cycle, face, vertex };
}

export function TopBar({
  kernel,
  isRunning,
  onToggleRunning,
  onTick,
  onReset,
  onToggleArchitecture,
  onRunE2E,
  onRunSystem,
  onRunStress,
  walletBalance = 0,
  onOpenTours,
  toursCompleted = 0,
  toursTotalCount = 6,
}: TopBarProps) {
  const [realTime, setRealTime] = useState(new Date());
  const [showCalendar, setShowCalendar] = useState(false);
  const [showInventory, setShowInventory] = useState(false);
  const [coordinates, setCoordinates] = useState({ lat: 19.4326, lng: -99.1332 });

  useEffect(() => {
    const interval = setInterval(() => setRealTime(new Date()), 1000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (pos) => setCoordinates({ lat: pos.coords.latitude, lng: pos.coords.longitude }),
        () => {}
      );
    }
  }, []);

  const formatTime = (d: Date) => d.toLocaleTimeString('es-MX', { hour12: false });
  const dodDate = getDodecahedralDate(kernel.tick || 0);
  const userName = generateNaturalName(kernel.base || 17, kernel.tick || 0);
  const isTernary = kernel.architecture === 'TERNARY';

  return (
    <>
      <header 
        className="fixed top-0 left-0 right-0 z-[9998] flex items-center justify-between bg-black/80 backdrop-blur-md border-b border-cyan-500/30 p-2 px-4 shadow-lg"
        data-testid="topbar"
      >
        {/* LEFT: Reality Selector */}
        <div className="flex items-center gap-4" data-testid="reality-selector">
          <div className="flex items-center gap-2 bg-black/50 rounded-lg px-3 py-1 border border-cyan-500/20">
            <Label htmlFor="reality-mode" className={`text-xs font-mono ${!isTernary ? 'text-green-400 font-bold' : 'text-gray-500'}`}>
              BINARY
            </Label>
            <Switch 
              id="reality-mode"
              checked={isTernary}
              onCheckedChange={onToggleArchitecture}
              className="data-[state=checked]:bg-cyan-500"
            />
            <Label htmlFor="reality-mode" className={`text-xs font-mono ${isTernary ? 'text-cyan-400 font-bold' : 'text-gray-500'}`}>
              TERNARY
            </Label>
          </div>
          <div className={`w-2 h-2 rounded-full animate-pulse ${isTernary ? 'bg-cyan-500 shadow-[0_0_8px_rgba(0,255,255,0.5)]' : 'bg-green-500 shadow-[0_0_8px_rgba(0,255,0,0.5)]'}`} />
          <EntropyIndicator />
        </div>

        {/* CENTER: Eye of Chronos */}
        <div 
          className="flex items-center gap-3 cursor-pointer group"
          onClick={() => setShowCalendar(!showCalendar)}
          data-testid="eye-of-chronos"
        >
          <Eye className="w-5 h-5 text-cyan-400 group-hover:text-cyan-300 transition-colors" />
          <div className="flex items-center gap-2 font-mono text-xs">
            <span className="text-gray-500">TICK:</span>
            <span className="text-cyan-400 font-bold">{kernel.tick || 0}</span>
            <span className="text-gray-600">|</span>
            <span className="text-gray-500">BASE:</span>
            <span className="text-purple-400 font-bold">{kernel.base || 17}</span>
          </div>
          <div className="h-4 w-px bg-cyan-500/30" />
          {/* Time Block: Date + Clock + Location */}
          <div className="flex flex-col items-center font-mono leading-tight">
            <span className="text-[9px] text-gray-500">
              {String(realTime.getDate()).padStart(2, '0')}·{String(realTime.getMonth() + 1).padStart(2, '0')}
            </span>
            <span className="text-green-400 text-xs">{formatTime(realTime)}</span>
            <span className="text-[8px] text-gray-600">
              {coordinates.lat.toFixed(2)}°, {coordinates.lng.toFixed(2)}°
            </span>
          </div>
        </div>

        {/* RIGHT: Identity & Controls */}
        <div className="flex items-center gap-4">
          {/* Kernel Controls */}
          <div className="flex items-center gap-1">
            <Button 
              variant="outline" 
              size="sm"
              onClick={onToggleRunning}
              className={`h-6 w-6 p-0 ${isRunning ? "text-cyan-400 border-cyan-400/50 bg-cyan-400/10" : ""}`}
              data-testid="button-toggle-running"
            >
              {isRunning ? <Pause className="w-3 h-3" /> : <Play className="w-3 h-3" />}
            </Button>
            <Button 
              variant="outline" 
              size="sm"
              onClick={onTick}
              disabled={isRunning}
              className="h-6 w-6 p-0"
              data-testid="button-tick"
            >
              <FastForward className="w-3 h-3" />
            </Button>
            <Button 
              variant="outline" 
              size="sm"
              onClick={onReset}
              className="h-6 w-6 p-0"
              data-testid="button-reset"
            >
              <RotateCcw className="w-3 h-3" />
            </Button>
          </div>

          <div className="h-6 w-px bg-cyan-500/20" />

          {/* Test Buttons */}
          {onRunE2E && (
            <Button 
              variant="outline"
              size="sm"
              onClick={onRunE2E}
              className="h-6 text-[9px] font-mono px-1.5 text-orange-400 border-orange-400/30 hover:bg-orange-400/10"
              data-testid="button-e2e"
            >
              <Zap className="w-2.5 h-2.5 mr-0.5" />
              E2E
            </Button>
          )}
          {onRunSystem && (
            <Button 
              variant="outline"
              size="sm"
              onClick={onRunSystem}
              className="h-6 text-[9px] font-mono px-1.5 text-cyan-400 border-cyan-400/30 hover:bg-cyan-400/10"
              data-testid="button-system"
            >
              <Zap className="w-2.5 h-2.5 mr-0.5" />
              SYS
            </Button>
          )}
          {onRunStress && (
            <Button 
              variant="outline"
              size="sm"
              onClick={onRunStress}
              className="h-6 text-[9px] font-mono px-1.5 text-red-400 border-red-400/30 hover:bg-red-400/10"
              data-testid="button-stress"
            >
              <Zap className="w-2.5 h-2.5 mr-0.5" />
              STRESS
            </Button>
          )}

          <div className="h-6 w-px bg-cyan-500/20" />

          {/* Tours Button */}
          {onOpenTours && (
            <button
              onClick={onOpenTours}
              className="flex items-center gap-1 h-6 px-2 rounded border border-green-600/40 bg-green-900/20 hover:bg-green-900/40 text-green-400 hover:text-green-300 transition-all font-mono text-[9px]"
              data-testid="button-tours-topbar"
              title="Tours Guiados"
            >
              <GraduationCap className="w-2.5 h-2.5" />
              TOURS
              {toursCompleted > 0 && (
                <span className="text-[8px] text-green-600">{toursCompleted}/{toursTotalCount}</span>
              )}
            </button>
          )}

          <div className="h-6 w-px bg-cyan-500/20" />

          {/* Navigation Links */}
          <div className="flex items-center gap-1">
            <Link href="/marketplace">
              <Button 
                variant="outline"
                size="sm"
                className="h-6 text-[9px] font-mono px-1.5 text-green-400 border-green-400/30 hover:bg-green-400/10"
                data-testid="button-marketplace"
              >
                <Atom className="w-2.5 h-2.5 mr-0.5" />
                QM
              </Button>
            </Link>
            <Link href="/gaming">
              <Button 
                variant="outline"
                size="sm"
                className="h-6 text-[9px] font-mono px-1.5 text-yellow-400 border-yellow-400/30 hover:bg-yellow-400/10"
                data-testid="button-gaming"
              >
                <Gamepad2 className="w-2.5 h-2.5 mr-0.5" />
                GAM
              </Button>
            </Link>
            <Link href="/visualizer">
              <Button 
                variant="outline"
                size="sm"
                className="h-6 text-[9px] font-mono px-1.5 text-pink-400 border-pink-400/30 hover:bg-pink-400/10"
                data-testid="button-visualizer"
              >
                <BarChart3 className="w-2.5 h-2.5 mr-0.5" />
                VIZ
              </Button>
            </Link>
            <Link href="/observatory">
              <Button 
                variant="outline"
                size="sm"
                className="h-6 text-[9px] font-mono px-1.5 text-cyan-400 border-cyan-400/30 hover:bg-cyan-400/10 animate-pulse"
                data-testid="button-observatory"
              >
                <Eye className="w-2.5 h-2.5 mr-0.5" />
                Templo D Kristal
              </Button>
            </Link>
            <Link href="/help">
              <Button 
                variant="outline"
                size="sm"
                className="h-6 text-[9px] font-mono px-1.5 text-amber-400 border-amber-400/30 hover:bg-amber-400/10"
                data-testid="button-help"
              >
                ?
              </Button>
            </Link>
          </div>

          <div className="h-6 w-px bg-cyan-500/20" />

          {/* Identity */}
          <div 
            className="flex items-center gap-2 cursor-pointer group bg-black/50 rounded-lg px-3 py-1 border border-purple-500/20 hover:border-purple-500/40 transition-colors"
            onClick={() => setShowInventory(!showInventory)}
            data-testid="identity-panel"
          >
            <User className="w-4 h-4 text-purple-400" />
            <span className="font-mono text-xs text-purple-300">{userName}</span>
            <Badge variant="outline" className="text-[9px] px-1 py-0 text-amber-400 border-amber-400/30">
              Æ{walletBalance.toFixed(2)}
            </Badge>
          </div>
        </div>
      </header>

      {/* Dodecahedral Calendar Modal */}
      {showCalendar && (
        <div 
          className="fixed top-14 left-1/2 -translate-x-1/2 z-[9999] bg-black/95 border border-cyan-500/40 rounded-lg p-4 shadow-xl backdrop-blur-md min-w-[280px]"
          data-testid="calendar-modal"
        >
          <div className="flex justify-between items-center mb-3">
            <h3 className="font-mono text-sm text-cyan-400 flex items-center gap-2">
              <Calendar className="w-4 h-4" />
              CALENDARIO DODECAÉDRICO
            </h3>
            <Button variant="ghost" size="sm" onClick={() => setShowCalendar(false)} className="h-5 w-5 p-0">
              <X className="w-3 h-3" />
            </Button>
          </div>
          <div className="grid grid-cols-3 gap-3 text-center font-mono">
            <div className="bg-purple-500/10 rounded p-2 border border-purple-500/30">
              <div className="text-[10px] text-gray-500">CICLO</div>
              <div className="text-lg text-purple-400 font-bold">{dodDate.cycle}</div>
            </div>
            <div className="bg-cyan-500/10 rounded p-2 border border-cyan-500/30">
              <div className="text-[10px] text-gray-500">CARA</div>
              <div className="text-lg text-cyan-400 font-bold">{dodDate.face}/12</div>
            </div>
            <div className="bg-amber-500/10 rounded p-2 border border-amber-500/30">
              <div className="text-[10px] text-gray-500">VÉRTICE</div>
              <div className="text-lg text-amber-400 font-bold">{dodDate.vertex}</div>
            </div>
          </div>
          <div className="mt-3 text-[10px] text-gray-500 text-center font-mono">
            φ = 1.6180339887... | Golden Ratio Encoding
          </div>
          <div className="mt-2 flex justify-center">
            <svg viewBox="0 0 100 100" className="w-20 h-20 opacity-50">
              {[...Array(12)].map((_, i) => {
                const angle = (i * 30 - 90) * Math.PI / 180;
                const x = 50 + 35 * Math.cos(angle);
                const y = 50 + 35 * Math.sin(angle);
                const isActive = i + 1 === dodDate.face;
                return (
                  <circle 
                    key={i} 
                    cx={x} 
                    cy={y} 
                    r={isActive ? 6 : 4} 
                    fill={isActive ? '#22d3ee' : '#374151'}
                    className={isActive ? 'animate-pulse' : ''}
                  />
                );
              })}
              <circle cx="50" cy="50" r="3" fill="#a855f7" />
            </svg>
          </div>
        </div>
      )}

      {/* Inventory Modal */}
      {showInventory && (
        <div 
          className="fixed top-14 right-4 z-[9999] bg-black/95 border border-purple-500/40 rounded-lg p-4 shadow-xl backdrop-blur-md min-w-[250px]"
          data-testid="inventory-modal"
        >
          <div className="flex justify-between items-center mb-3">
            <h3 className="font-mono text-sm text-purple-400 flex items-center gap-2">
              <Wallet className="w-4 h-4" />
              INVENTARIO
            </h3>
            <Button variant="ghost" size="sm" onClick={() => setShowInventory(false)} className="h-5 w-5 p-0">
              <X className="w-3 h-3" />
            </Button>
          </div>
          <div className="space-y-2 font-mono text-xs">
            <div className="flex justify-between items-center p-2 bg-amber-500/10 rounded border border-amber-500/20">
              <span className="text-gray-400">Ænérgy</span>
              <span className="text-amber-400 font-bold">Æ{walletBalance.toFixed(4)}</span>
            </div>
            <div className="flex justify-between items-center p-2 bg-cyan-500/10 rounded border border-cyan-500/20">
              <span className="text-gray-400">Resonance Keys</span>
              <span className="text-cyan-400 font-bold">{Math.floor(kernel.tick / 100)}</span>
            </div>
            <div className="flex justify-between items-center p-2 bg-purple-500/10 rounded border border-purple-500/20">
              <span className="text-gray-400">Base Hash</span>
              <span className="text-purple-400 font-mono text-[10px]">
                0x{((kernel.base || 17) * 0xCAFE).toString(16).toUpperCase()}
              </span>
            </div>
          </div>
          <div className="mt-3 pt-2 border-t border-gray-700">
            <div className="text-[10px] text-gray-500 text-center">
              Identity: <span className="text-purple-300">{userName}</span>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
