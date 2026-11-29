import { KernelState } from "@/lib/os/types";
import { formatTrit, Trit } from "@/lib/os/ternary";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Cpu, Activity } from "lucide-react";
import { useEffect, useRef } from "react";

export function TernaryBus({ kernel }: { kernel: KernelState }) {
  if (kernel.architecture !== 'TERNARY') return null;

  const { registers, bus } = kernel.cpu;
  const canvasRef = useRef<HTMLCanvasElement>(null);

  // Draw Bus History on Canvas
  useEffect(() => {
      if (!canvasRef.current) return;
      const ctx = canvasRef.current.getContext('2d');
      if (!ctx) return;

      const w = canvasRef.current.width;
      const h = canvasRef.current.height;
      const step = w / 20; // 20 ticks history

      ctx.clearRect(0, 0, w, h);
      
      // Draw 4 lines (3 data + 1 status)
      const lineY = [h * 0.2, h * 0.4, h * 0.6, h * 0.8];
      
      bus?.history.forEach((snapshot, i) => {
         const x = i * step;
         
         snapshot.lines.forEach((trit, lineIdx) => {
             if (lineIdx >= 4) return;
             
             ctx.beginPath();
             ctx.strokeStyle = trit === 1 ? '#22c55e' : (trit === -1 ? '#ef4444' : '#64748b');
             ctx.lineWidth = 2;
             
             // Draw a little pulse or flat line
             const y = lineY[lineIdx];
             const offset = trit === 1 ? -5 : (trit === -1 ? 5 : 0);
             
             ctx.moveTo(x, y);
             ctx.lineTo(x + step, y + offset);
             ctx.stroke();
             
             // Draw connecting vertical if value changed? Too complex for this simple viz.
             // Just draw points.
             ctx.fillStyle = ctx.strokeStyle;
             ctx.fillRect(x + step - 2, y + offset - 2, 4, 4);
         });
      });

  }, [kernel.tick, bus]);

  const renderTryte = (trits: Trit[]) => (
    <div className="flex gap-1">
      {trits.map((t, i) => (
        <div 
          key={i} 
          className={`
            w-8 h-8 flex items-center justify-center border rounded font-bold text-lg transition-colors duration-200
            ${t === 1 ? 'bg-primary/20 border-primary text-primary shadow-[0_0_10px_rgba(34,197,94,0.3)]' : ''}
            ${t === -1 ? 'bg-destructive/20 border-destructive text-destructive shadow-[0_0_10px_rgba(239,68,68,0.3)]' : ''}
            ${t === 0 ? 'bg-muted/20 border-muted text-muted-foreground' : ''}
          `}
        >
          {formatTrit(t)}
        </div>
      ))}
    </div>
  );

  return (
    <Card className="flex flex-col bg-card/50 backdrop-blur-sm border-primary/30">
      <CardHeader className="py-2 px-4 border-b border-border/50">
        <CardTitle className="text-sm font-mono uppercase tracking-wider flex items-center justify-between text-primary">
          <div className="flex items-center gap-2">
            <Cpu className="w-4 h-4" />
            Balanced Ternary Bus (3-Trit)
          </div>
          <Activity className="w-3 h-3 animate-pulse" />
        </CardTitle>
      </CardHeader>
      <CardContent className="p-4 grid grid-cols-2 gap-4">
        
        {/* Registers Left */}
        <div className="space-y-4">
            <div className="space-y-1">
            <div className="text-[10px] text-muted-foreground uppercase tracking-widest">Register A (Accumulator)</div>
            {renderTryte(registers.A)}
            </div>

            <div className="space-y-1">
            <div className="text-[10px] text-muted-foreground uppercase tracking-widest">Register B (General)</div>
            {renderTryte(registers.B)}
            </div>
            
            <div className="pt-2 border-t border-border/20 flex justify-between items-center">
                <div className="text-xs text-muted-foreground font-mono">
                    S Flag: <span className={registers.S[0] === -1 ? "text-destructive font-bold" : "text-primary"}>{formatTrit(registers.S[0])}</span>
                </div>
            </div>
        </div>

        {/* Bus Visualization Right */}
        <div className="bg-black/40 border border-border/20 rounded p-2 relative">
            <div className="text-[9px] uppercase text-muted-foreground absolute top-1 left-2">Bus Signal Trace</div>
            <canvas ref={canvasRef} width={200} height={120} className="w-full h-full opacity-80" />
            
            <div className="absolute bottom-1 right-2 flex gap-2 text-[8px] text-muted-foreground">
                <span className="text-green-500 flex items-center gap-1"><div className="w-1 h-1 bg-green-500 rounded-full"/> +1</span>
                <span className="text-slate-500 flex items-center gap-1"><div className="w-1 h-1 bg-slate-500 rounded-full"/> 0</span>
                <span className="text-red-500 flex items-center gap-1"><div className="w-1 h-1 bg-red-500 rounded-full"/> -1</span>
            </div>
        </div>

      </CardContent>
    </Card>
  );
}
