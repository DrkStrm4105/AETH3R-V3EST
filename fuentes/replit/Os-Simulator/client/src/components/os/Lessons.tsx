import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Button } from "@/components/ui/button";
import { BookOpen, Binary } from "lucide-react";

export function Lessons() {
  return (
    <Dialog>
      <DialogTrigger asChild>
        <Button variant="outline" size="sm" className="h-6 text-[9px] font-mono gap-0.5 px-1.5">
          <BookOpen className="w-2.5 h-2.5" />
          LEC
        </Button>
      </DialogTrigger>
      <DialogContent className="max-w-4xl h-[80vh] bg-background/95 backdrop-blur border-primary/20">
        <DialogHeader>
          <DialogTitle className="font-mono text-primary flex items-center gap-2">
            <Binary className="w-5 h-5" />
            Arquitectura S0: Documentación Clasificada
          </DialogTitle>
        </DialogHeader>
        <ScrollArea className="h-full pr-4">
          <div className="space-y-8 p-4 font-mono text-sm">
            
            {/* Intro */}
            <section>
              <h3 className="text-lg font-bold text-foreground mb-2 flex items-center gap-2">
                 1. El Paradigma Ternario
              </h3>
              <p className="text-muted-foreground mb-4">
                A diferencia de los sistemas binarios (0, 1), la arquitectura S0 utiliza 
                <strong> Lógica Ternaria Balanceada</strong> (-1, 0, +1). Esto permite estados de "Desconocido", "Falso" y "Verdadero", 
                o físicamente "Carga Negativa", "Neutra" y "Positiva".
              </p>
              <div className="grid grid-cols-3 gap-4 text-center">
                 <div className="p-4 bg-destructive/10 border border-destructive/20 rounded">
                    <div className="text-2xl font-bold text-destructive mb-1">-1</div>
                    <div className="text-xs uppercase">Sombra / False</div>
                 </div>
                 <div className="p-4 bg-muted/10 border border-muted/20 rounded">
                    <div className="text-2xl font-bold text-muted-foreground mb-1">0</div>
                    <div className="text-xs uppercase">Vacío / Unknown</div>
                 </div>
                 <div className="p-4 bg-primary/10 border border-primary/20 rounded">
                    <div className="text-2xl font-bold text-primary mb-1">+1</div>
                    <div className="text-xs uppercase">Luz / True</div>
                 </div>
              </div>
            </section>

            {/* Mapeo */}
            <section>
               <h3 className="text-lg font-bold text-foreground mb-2">2. Puente Binario-Ternario</h3>
               <p className="text-muted-foreground mb-4">
                 Para mantener compatibilidad, el S0 utiliza conversores de impedancia que traducen bits a trits.
               </p>
               <div className="bg-black/40 p-4 rounded border border-border">
                  <h4 className="text-xs uppercase text-primary mb-2">Tabla de Conversión (2 Bits &rarr; 1 Trit)</h4>
                  <div className="grid grid-cols-4 gap-2 text-center text-xs">
                     <div className="bg-muted/20 p-2 rounded">00 &rarr; 0</div>
                     <div className="bg-muted/20 p-2 rounded">01 &rarr; +1</div>
                     <div className="bg-muted/20 p-2 rounded">10 &rarr; -1</div>
                     <div className="bg-muted/20 p-2 rounded opacity-50">11 &rarr; NULL</div>
                  </div>
               </div>
            </section>

            {/* Quantum Spin */}
            <section>
               <h3 className="text-lg font-bold text-foreground mb-2">3. Procesos Cuánticos (Spin)</h3>
               <p className="text-muted-foreground mb-4">
                 Los procesos en S0 no son estáticos. Poseen un <strong>Spin Cuántico</strong> que determina su afinidad con la memoria.
                 El spin puede estar definido (+/-) o en superposición (0).
               </p>
               <ul className="list-disc list-inside space-y-2 text-muted-foreground">
                  <li><span className="text-foreground">Spin +1 (Up):</span> Prioriza operaciones lógicas positivas (AND, OR).</li>
                  <li><span className="text-foreground">Spin -1 (Down):</span> Genera entropía y "Sombra" (residuo) en el canal secundario.</li>
                  <li><span className="text-foreground">Superposición:</span> Puede colapsar en cualquier estado al ser medido (MEASURE).</li>
               </ul>
            </section>

            {/* Architecture Flow */}
            <section>
               <h3 className="text-lg font-bold text-foreground mb-2">4. Flujo Arquitectónico Full-Stack</h3>
               <p className="text-muted-foreground mb-4">
                 SistemaGPT ahora opera como una aplicación híbrida con backend Python Flask.
               </p>
               <div className="bg-black/40 p-4 rounded border border-border space-y-2 text-xs">
                  <div className="flex items-center gap-2">
                     <div className="w-2 h-2 bg-green-500 rounded-full"/>
                     <span className="text-primary">1. Terminal UI</span>
                     <span className="text-muted-foreground">→ Usuario escribe comando</span>
                  </div>
                  <div className="flex items-center gap-2">
                     <div className="w-2 h-2 bg-blue-500 rounded-full"/>
                     <span className="text-primary">2. POST /api/cmd</span>
                     <span className="text-muted-foreground">→ HTTP request a Flask</span>
                  </div>
                  <div className="flex items-center gap-2">
                     <div className="w-2 h-2 bg-orange-500 rounded-full"/>
                     <span className="text-primary">3. KernelAgent</span>
                     <span className="text-muted-foreground">→ Núcleo procesa comando</span>
                  </div>
                  <div className="flex items-center gap-2">
                     <div className="w-2 h-2 bg-purple-500 rounded-full"/>
                     <span className="text-primary">4. SQLite eventos</span>
                     <span className="text-muted-foreground">→ Memoria persiste transición</span>
                  </div>
                  <div className="flex items-center gap-2">
                     <div className="w-2 h-2 bg-yellow-500 rounded-full"/>
                     <span className="text-primary">5. JSON Response</span>
                     <span className="text-muted-foreground">→ quantumState, glitch, logs</span>
                  </div>
                  <div className="flex items-center gap-2">
                     <div className="w-2 h-2 bg-green-500 rounded-full"/>
                     <span className="text-primary">6. UI Update</span>
                     <span className="text-muted-foreground">→ Bus lights, spin, entropy viz</span>
                  </div>
               </div>
               <div className="mt-4 p-3 bg-primary/10 border border-primary/30 rounded text-xs">
                  <div className="font-bold mb-1">Agente Activo: NUCLEO_DETERMINISTA</div>
                  <div className="text-muted-foreground">No requiere claves API. Procesamiento local deterministico.</div>
               </div>
            </section>

            {/* Roadmap */}
            <section className="border-t border-border pt-8">
               <h3 className="text-lg font-bold text-foreground mb-4">Plan de Desarrollo S0</h3>
               <div className="space-y-4">
                  <div className="flex gap-4 opacity-50">
                     <div className="w-8 h-8 rounded-full bg-primary flex items-center justify-center text-black font-bold text-xs">✓</div>
                     <div>
                        <div className="font-bold">Fase 1: Núcleo Ternario</div>
                        <div className="text-xs">Implementación de aritmética balanceada y registros.</div>
                     </div>
                  </div>
                  <div className="flex gap-4 opacity-50">
                     <div className="w-8 h-8 rounded-full bg-primary flex items-center justify-center text-black font-bold text-xs">✓</div>
                     <div>
                        <div className="font-bold">Fase 2: Terminal Extendida</div>
                        <div className="text-xs">Comandos set, sym, gate y persistencia.</div>
                     </div>
                  </div>
                  <div className="flex gap-4 opacity-50">
                     <div className="w-8 h-8 rounded-full bg-primary flex items-center justify-center text-black font-bold text-xs">✓</div>
                     <div>
                        <div className="font-bold">Fase 3: Transductor Semántico</div>
                        <div className="text-xs">Visualización de entropía y cognición del sistema.</div>
                     </div>
                  </div>
                  <div className="flex gap-4">
                     <div className="w-8 h-8 rounded-full bg-primary flex items-center justify-center text-black font-bold text-xs animate-pulse">4</div>
                     <div>
                        <div className="font-bold text-primary">Fase 4: Arquitectura Híbrida & Quantum</div>
                        <div className="text-xs text-muted-foreground">Implementación actual: Bus Ternario, Spin de Procesos, Memoria Polarizada.</div>
                     </div>
                  </div>
                  <div className="flex gap-4 opacity-50">
                     <div className="w-8 h-8 rounded-full border border-primary flex items-center justify-center text-primary font-bold text-xs">5</div>
                     <div>
                        <div className="font-bold">Fase 5: Red Neural S0</div>
                        <div className="text-xs">Auto-programación y evolución del kernel.</div>
                     </div>
                  </div>
               </div>
            </section>

          </div>
        </ScrollArea>
      </DialogContent>
    </Dialog>
  );
}
