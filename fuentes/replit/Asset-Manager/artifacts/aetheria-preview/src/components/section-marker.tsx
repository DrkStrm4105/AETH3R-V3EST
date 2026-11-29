import { cn } from "@/lib/utils";

export function ArcMarker({ className }: { className?: string }) {
  return (
    <span 
      className={cn("inline-flex items-center px-1.5 py-0.5 border border-primary/30 text-primary/80 bg-primary/5 rounded font-mono text-[10px] uppercase tracking-wider select-none", className)} 
      title="Registro Archival (Archival Record)"
      aria-label="Registro Archival (Archival Record)"
    >
      ARC
    </span>
  );
}

export function IntMarker({ className }: { className?: string }) {
  return (
    <span 
      className={cn("inline-flex items-center px-1.5 py-0.5 border border-dashed border-accent/50 text-accent/80 bg-accent/5 rounded font-mono text-[10px] uppercase tracking-wider select-none", className)} 
      title="Capa Didáctica (Didactic Layer)"
      aria-label="Capa Didáctica (Didactic Layer)"
    >
      INT
    </span>
  );
}
