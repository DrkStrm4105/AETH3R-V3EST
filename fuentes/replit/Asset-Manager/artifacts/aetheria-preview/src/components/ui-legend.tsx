import { BookOpen, Info } from "lucide-react";
import { Card } from "./ui/card";
import { Button } from "./ui/button";
import { useState } from "react";
import { ArcMarker, IntMarker } from "./section-marker";

export function UILegend() {
  const [isOpen, setIsOpen] = useState(() => window.matchMedia("(min-width: 768px)").matches);

  if (!isOpen) {
    return (
      <Button
        variant="outline"
        size="icon"
        className="fixed bottom-6 left-6 z-40 rounded-full border-primary/20 bg-background/80 backdrop-blur-md hover:bg-primary/5 text-primary h-9 w-9 shadow-sm"
        onClick={() => setIsOpen(true)}
        aria-label="Abrir leyenda visual (Open visual legend)"
      >
        <Info className="h-4 w-4" />
      </Button>
    );
  }

  return (
    <Card className="fixed bottom-6 left-6 z-40 w-64 md:w-72 p-5 border-border bg-card/95 backdrop-blur-md shadow-lg animate-in fade-in slide-in-from-bottom-4">
      <div className="flex justify-between items-start mb-4">
        <div className="space-y-1">
          <h4 className="font-serif font-bold text-primary flex items-center gap-2 text-lg">
            <BookOpen className="h-4 w-4" /> Leyenda Visual
          </h4>
          <p className="font-serif italic text-muted-foreground text-xs">(Visual Legend)</p>
        </div>
        <Button
          variant="ghost"
          size="icon"
          className="h-6 w-6 rounded-full hover:bg-black/5 dark:hover:bg-white/5"
          onClick={() => setIsOpen(false)}
          aria-label="Cerrar leyenda (Close legend)"
        >
          <span className="text-xs">×</span>
        </Button>
      </div>
      
      <div className="space-y-4 font-mono text-xs">
        <div className="space-y-2 group">
          <div className="flex items-center gap-3">
            <ArcMarker />
            <span className="text-foreground font-bold">Registro Archival</span>
          </div>
          <p className="text-muted-foreground leading-relaxed pl-12 border-l border-primary/20">
            Datos inmutables leídos del snapshot.
            <span className="block italic mt-1">(Immutable data read from snapshot.)</span>
          </p>
        </div>
        
        <div className="space-y-2 group">
          <div className="flex items-center gap-3">
            <IntMarker />
            <span className="text-foreground font-bold">Capa Didáctica</span>
          </div>
          <p className="text-muted-foreground leading-relaxed pl-12 border-l border-dashed border-accent/30">
            Elementos interactivos de la interfaz.
            <span className="block italic mt-1">(Interactive interface elements.)</span>
          </p>
        </div>
      </div>
    </Card>
  );
}
