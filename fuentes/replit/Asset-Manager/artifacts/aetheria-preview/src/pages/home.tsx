import snapshot from "@/data/snapshot.json";
import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { ThemeToggle } from "@/components/theme-toggle";
import { GuidedTour } from "@/components/guided-tour";
import { UILegend } from "@/components/ui-legend";
import { ArcMarker, IntMarker } from "@/components/section-marker";
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@/components/ui/collapsible";
import { ChevronDown } from "lucide-react";
import { ResidueAtlas, type AtlasBase } from "@/components/residue-atlas";
import { SphericalAtlas } from "@/components/spherical-atlas";

export default function Home() {
  const { identidad, regla_0, axiomas, teorema, metricas, sellos, protocolos, glosario, frases_muro } = snapshot;

  const bases: AtlasBase[] = teorema.bases;

  return (
    <div className="min-h-screen bg-background relative overflow-hidden transition-colors duration-500">
      <ThemeToggle />
      <GuidedTour />
      <UILegend />
      
      {/* Decorative lines */}
      <div className="fixed left-4 md:left-12 top-0 bottom-0 w-px bg-border/50 z-0" />
      <div className="fixed right-4 md:right-12 top-0 bottom-0 w-px bg-border/50 z-0" />

      <main className="max-w-4xl mx-auto px-6 md:px-16 py-24 relative z-10 space-y-32">
        {/* Header / Identity */}
        <header id="tour-start" className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-1000 p-4 -m-4">
          <div className="space-y-2 relative">
            <div id="tour-leyenda" className="absolute -top-12 left-0"><ArcMarker /></div>
            <h1 className="text-5xl md:text-7xl font-serif font-semibold text-primary">{identidad.nombre}</h1>
            <p className="text-xl md:text-2xl text-muted-foreground font-serif italic">
              {identidad.subtitulo}
              <span className="block text-sm md:text-base font-sans not-italic mt-1 text-muted-foreground/70">
                ({identidad.subtitulo_en})
              </span>
            </p>
          </div>
          <a href="#atlas-esferico" className="inline-block font-mono text-xs uppercase tracking-widest text-primary border-b border-primary/40 hover:border-primary" data-testid="link-atlas-esferico">Ir al atlas esférico</a>
          <div className="p-6 border border-border bg-card/50 rounded-sm">
            <p className="font-mono text-sm uppercase tracking-widest text-muted-foreground mb-2">Principio Fundacional</p>
            <p className="text-lg font-serif">{identidad.principio}</p>
          </div>
          <a href="#atlas-espacial" className="inline-block text-sm font-mono text-primary underline underline-offset-4">
            Explorar el atlas espacial · B2–B17
          </a>
        </header>

        {/* Regla 0 */}
        <section id="tour-regla-0" className="space-y-6 p-4 -m-4 relative border-l-2 border-primary/20 pl-6">
          <div className="absolute -top-4 left-6"><ArcMarker /></div>
          <h2 className="text-2xl font-serif border-b border-border pb-2 inline-block">Regla 0</h2>
          <div className="space-y-4 text-sm md:text-base text-muted-foreground">
            <p className="leading-relaxed border-l-2 border-primary/30 pl-4">{regla_0.general}</p>
            <p className="leading-relaxed border-l-2 border-accent/30 pl-4 font-mono text-xs">{regla_0.lab}</p>
          </div>
        </section>

        {/* Axiomas */}
        <section id="tour-axiomas" className="space-y-8 p-4 -m-4 relative border-l-2 border-primary/20 pl-6">
          <div className="absolute -top-4 left-6"><ArcMarker /></div>
          <h2 className="text-3xl font-serif border-b border-border pb-2">Axiomas Verificados</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            {Object.entries(axiomas.textos).map(([id, axioma]) => (
              <div key={id} className="space-y-2 group">
                <div className="flex items-center gap-3">
                  <span className="font-mono text-sm font-bold text-primary">{id}</span>
                  <h3 className="font-serif text-xl">{axioma.titulo} <span className="text-muted-foreground italic text-sm">({axioma.ingles})</span></h3>
                  {axiomas.verificados[id as keyof typeof axiomas.verificados] && (
                    <span className="text-green-700/70 text-xs font-mono px-1 border border-green-700/20 rounded">VERIFICADO</span>
                  )}
                </div>
                <p className="text-muted-foreground leading-relaxed text-sm group-hover:text-foreground transition-colors">
                  {axioma.texto}
                </p>
              </div>
            ))}
          </div>
        </section>

        {/* Teorema Central */}
        <section id="tour-teorema" className="space-y-8 p-4 -m-4 relative border-l-2 border-primary/20 pl-6">
          <div className="absolute -top-4 left-6"><ArcMarker /></div>
          <div className="text-center mb-12">
            <p className="font-mono text-xs tracking-widest text-muted-foreground uppercase mb-4">{frases_muro[0]}</p>
            <h2 className="text-4xl font-serif">Teorema Antipodal</h2>
          </div>
          
          <Card className="p-8 border-border bg-card/30 backdrop-blur-sm shadow-sm space-y-8">
            <div className="text-center space-y-4">
              <div className="inline-block p-4 border border-border/50 bg-background/50 font-mono text-lg md:text-xl text-primary">
                {teorema.formula}
              </div>
              <p className="text-xs text-muted-foreground italic">Predicción para primos impares, contrastada por base; no es una ley universal demostrada. B2 pertenece a otro régimen: la negación fija todos sus estados. Consulta los resultados y las clases observadas de cada base.</p>
              <p className="font-mono text-sm text-muted-foreground">Operador: {teorema.operador} | Dimensión: {teorema.dimension}</p>
            </div>

            <Separator />

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
              {bases.map(base => {
                const aplica = base.formula_aplicable ?? base.base !== 2;
                return (
                <div key={base.base} className="space-y-4">
                  <h4 className="font-mono font-bold text-primary border-b border-border pb-1">Base {base.base}</h4>
                  <ul className="space-y-2 font-mono text-xs md:text-sm text-muted-foreground">
                    <li className="flex justify-between"><span>Clases totales:</span> <span className="text-foreground">{base.n_clases_total}</span></li>
                    <li className="flex justify-between"><span>Esperado:</span> <span>{base.esperado ?? "n/a"}</span></li>
                    <li className="flex justify-between"><span>Pares antipodales:</span> <span>{base.pares_antipodales ?? "—"}</span></li>
                    <li className="flex justify-between items-center">
                      <span>H_a confirmada:</span> 
                      {!aplica ? <Badge variant="outline" className="text-muted-foreground">NO APLICA</Badge> : base.H_a_confirmada ? <Badge variant="outline" className="text-green-700 bg-green-50 border-green-200">SI</Badge> : <Badge variant="destructive">NO</Badge>}
                    </li>
                  </ul>
                </div>
              );})}
            </div>

            <Separator />
            <div className="space-y-3">
              <h3 className="font-serif text-2xl">Atlas espacial de residuos</h3>
              <ResidueAtlas bases={bases} />
            </div>

            <Separator />
            <div id="atlas-esferico" className="space-y-3 scroll-mt-24">
              <h3 className="font-serif text-2xl">Atlas esférico de residuos</h3>
              <SphericalAtlas bases={bases} />
            </div>

            {/* Capa Didáctica in Teorema */}
            <div className="mt-12 relative border border-dashed border-accent/40 rounded-lg p-6 bg-accent/5">
              <div className="absolute -top-3 left-4"><IntMarker /></div>
              <Collapsible>
                <CollapsibleTrigger className="flex w-full items-center justify-between font-serif text-lg font-bold text-accent hover:text-accent/80 transition-colors group">
                  <span className="flex items-center gap-2">Explorar Inversión (SHARPIZA) <span className="text-xs font-sans italic font-normal text-muted-foreground opacity-70">(Explore Inversion)</span></span>
                  <ChevronDown className="h-5 w-5 transition-transform duration-300 group-data-[state=open]:rotate-180" />
                </CollapsibleTrigger>
                <CollapsibleContent className="pt-4 space-y-4 animate-in fade-in slide-in-from-top-2">
                  <p className="font-mono text-sm">Base: {teorema.inversion.base} | Clases enriquecida: {teorema.inversion.clases_enriquecida} → reducida: {teorema.inversion.clases_reducida}</p>
                  <p className="text-sm leading-relaxed"><strong className="font-serif">Interpretación:</strong> {teorema.inversion.interpretacion}</p>
                  <p className="text-sm leading-relaxed italic text-muted-foreground"><strong className="font-serif not-italic">Lección:</strong> {teorema.inversion.leccion}</p>
                </CollapsibleContent>
              </Collapsible>
            </div>
          </Card>
        </section>

        {/* Sellos */}
        <section id="tour-sellos" className="space-y-8 p-4 -m-4 relative border-l-2 border-primary/20 pl-6">
          <div className="absolute -top-4 left-6"><ArcMarker /></div>
          <h2 className="text-3xl font-serif border-b border-border pb-2">Vitrina de Sellos</h2>
          <div className="space-y-6">
            {sellos.map(sello => {
              const isInk = sello.nivel.includes("tinta");
              const isFirm = sello.nivel === "tinta firme";
              const isDemoted = sello.nivel.includes("demotado");
              
              return (
                <div key={sello.id} className={`p-6 border transition-all duration-500 relative
                  ${isFirm ? 'border-primary bg-primary/5 shadow-sm' : ''}
                  ${!isFirm && isInk ? 'border-primary/40 bg-card' : ''}
                  ${!isInk && !isDemoted ? 'border-dashed border-border text-muted-foreground' : ''}
                  ${isDemoted ? 'border-destructive/30 bg-destructive/5 opacity-75' : ''}
                `}>
                  <div className="flex flex-col md:flex-row md:items-start justify-between gap-4 mb-4">
                    <div>
                      <span className="font-mono text-xs uppercase tracking-wider text-muted-foreground">{sello.id}</span>
                      <h3 className={`font-serif text-xl mt-1 ${isFirm ? 'text-primary' : ''} ${isDemoted ? 'text-destructive line-through' : ''}`}>
                        {sello.enunciado}
                      </h3>
                    </div>
                    <Badge variant="outline" className={`
                      font-serif capitalize whitespace-nowrap
                      ${isFirm ? 'border-primary text-primary bg-primary/10' : ''}
                      ${!isFirm && isInk ? 'border-primary/50 text-primary/80' : ''}
                      ${!isInk && !isDemoted ? 'border-muted-foreground/30 text-muted-foreground' : ''}
                      ${isDemoted ? 'border-destructive/50 text-destructive' : ''}
                    `}>
                      {sello.nivel}
                    </Badge>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm font-mono mt-6">
                    {sello.seed && (
                      <div><span className="text-muted-foreground">Seed:</span> <span className="break-all">{sello.seed}</span></div>
                    )}
                    {sello.revisable_bajo && (
                      <div><span className="text-muted-foreground">Revisable bajo:</span> {sello.revisable_bajo}</div>
                    )}
                    {sello.tiene_falsador && (
                      <div className={`col-span-full p-2 border ${sello.falsador_disparado ? 'border-destructive/50 bg-destructive/10 text-destructive' : 'border-border/50'}`}>
                        <span className="text-muted-foreground">Falsador:</span> {sello.falsador_descripcion}
                        {sello.falsador_disparado && <span className="ml-2 font-bold uppercase">[DISPARADO]</span>}
                      </div>
                    )}
                  </div>

                  {sello.verificaciones.length > 0 && (
                    <div className="mt-4 pt-4 border-t border-border/50">
                      <p className="font-mono text-xs text-muted-foreground mb-2 uppercase tracking-wider">Verificaciones</p>
                      <ul className="space-y-1 font-mono text-xs">
                        {sello.verificaciones.map((v, i) => <li key={i} className="flex gap-2"><span>•</span> <span>{v}</span></li>)}
                      </ul>
                    </div>
                  )}
                </div>
              )
            })}
          </div>
        </section>

        {/* Protocolos & Metricas */}
        <div id="tour-protocolos" className="grid grid-cols-1 lg:grid-cols-2 gap-16 p-4 -m-4 relative border-l-2 border-primary/20 pl-6">
          <div className="absolute -top-4 left-6"><ArcMarker /></div>
          <section className="space-y-6">
            <h2 className="text-2xl font-serif border-b border-border pb-2">Protocolos Formales</h2>
            <div className="space-y-4">
              {protocolos.map(p => (
                <div key={p.simbolo} className="group">
                  <div className="flex gap-4">
                    <div className="font-serif text-2xl text-primary/40 group-hover:text-primary transition-colors w-8 flex-shrink-0 text-center">{p.simbolo}</div>
                    <div>
                      <h4 className="font-serif font-bold">{p.nombre} <span className="text-sm font-normal italic text-muted-foreground">({p.ingles})</span></h4>
                      <p className="text-sm text-muted-foreground mt-1">{p.descripcion}</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </section>

          <section className="space-y-6">
            <h2 className="text-2xl font-serif border-b border-border pb-2">Métricas de Evaluación ({metricas.protocolo})</h2>
            <div className="bg-card border border-border p-6 font-mono text-sm space-y-6">
              <div className="flex justify-between items-center pb-4 border-b border-border">
                <div className="space-y-1">
                  <p className="text-muted-foreground">Media Global</p>
                  <p className="text-2xl text-primary">{metricas.media.toFixed(3)}</p>
                </div>
                <div className="text-right space-y-1">
                  <p className="text-muted-foreground">Clasificación</p>
                  <Badge variant="outline" className="border-primary/50 text-primary">{metricas.clasificacion}</Badge>
                </div>
              </div>

              <div className="space-y-6">
                {metricas.grupos.map(grupo => (
                  <div key={grupo.nombre} className="space-y-2">
                    <p className="text-xs uppercase tracking-widest text-muted-foreground">{grupo.nombre}</p>
                    <div className="grid grid-cols-1 gap-2">
                      {grupo.items.map(item => (
                        <div key={item.clave} className="flex items-center gap-4 text-xs">
                          <span className="w-8 text-muted-foreground/70">{item.clave}</span>
                          <span className="flex-1 truncate">{item.etiqueta}</span>
                          <div className="w-24 h-1 bg-muted rounded-full overflow-hidden">
                            <div className="h-full bg-primary/60" style={{ width: `${item.valor * 100}%` }} />
                          </div>
                          <span className="w-8 text-right">{item.valor.toFixed(2)}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </section>
        </div>

        {/* Glosario */}
        <section id="tour-glosario" className="space-y-6 p-4 -m-4 relative border-l-2 border-primary/20 pl-6">
          <div className="absolute -top-4 left-6"><ArcMarker /></div>
          <h2 className="text-2xl font-serif border-b border-border pb-2">Glosario Epistemológico</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-x-8 gap-y-4">
            {glosario.map(term => (
              <div key={term.castellano} className="text-sm hover:bg-primary/5 p-1 rounded transition-colors group cursor-default">
                <span className="font-bold text-foreground">{term.castellano}</span>
                <span className="text-muted-foreground italic ml-1">({term.ingles})</span>
                <span className="text-muted-foreground mx-2 group-hover:text-primary">—</span>
                <span className="text-muted-foreground/80 group-hover:text-foreground">{term.justificacion}</span>
              </div>
            ))}
          </div>
        </section>

        {/* Footer / Frases */}
        <footer className="pt-16 pb-24 text-center space-y-8 border-t border-border">
          <div className="space-y-4">
            {frases_muro.map((frase, i) => (
              <p key={i} className="font-serif italic text-muted-foreground text-lg">{frase}</p>
            ))}
          </div>
          <p className="font-mono text-xs text-muted-foreground/50 uppercase tracking-widest pt-8">
            Æth3RÍA v{snapshot.version} • {new Date(snapshot.generado).toLocaleDateString()}
          </p>
        </footer>
      </main>
    </div>
  );
}
