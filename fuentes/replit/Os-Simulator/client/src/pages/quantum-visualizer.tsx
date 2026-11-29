import { useState, useEffect, useRef, useCallback } from "react";
import { Link } from "wouter";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Slider } from "@/components/ui/slider";
import { Badge } from "@/components/ui/badge";
import { ScrollArea } from "@/components/ui/scroll-area";
import { ArrowLeft, Upload, Download, BarChart3, Atom, Grid3X3, Box, FileSpreadsheet, RefreshCw, Calculator } from "lucide-react";
import * as XLSX from "xlsx";

interface DataPoint {
  x: number;
  y: number;
  z?: number;
  value: number;
  label?: string;
}

interface ExcelFormula {
  cell: string;
  formula: string;
  value: any;
}

function FractalVisualizer({ data }: { data: DataPoint[] }) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [iterations, setIterations] = useState(50);
  const [zoom, setZoom] = useState(1);
  const [colorScheme, setColorScheme] = useState<"quantum" | "heat" | "ocean">("quantum");

  const getColor = useCallback((i: number, max: number) => {
    const t = i / max;
    switch (colorScheme) {
      case "quantum":
        return `hsl(${280 - t * 200}, 100%, ${50 + t * 30}%)`;
      case "heat":
        return `hsl(${60 - t * 60}, 100%, ${50 + t * 20}%)`;
      case "ocean":
        return `hsl(${200 + t * 40}, 80%, ${30 + t * 40}%)`;
    }
  }, [colorScheme]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const width = canvas.width;
    const height = canvas.height;
    
    ctx.fillStyle = "#000";
    ctx.fillRect(0, 0, width, height);

    const xMin = -2.5 / zoom;
    const xMax = 1 / zoom;
    const yMin = -1.5 / zoom;
    const yMax = 1.5 / zoom;

    const imageData = ctx.createImageData(width, height);

    for (let px = 0; px < width; px++) {
      for (let py = 0; py < height; py++) {
        const x0 = xMin + (px / width) * (xMax - xMin);
        const y0 = yMin + (py / height) * (yMax - yMin);

        let x = 0, y = 0;
        let i = 0;

        while (x * x + y * y <= 4 && i < iterations) {
          const xtemp = x * x - y * y + x0;
          y = 2 * x * y + y0;
          x = xtemp;
          i++;
        }

        const idx = (py * width + px) * 4;
        if (i === iterations) {
          imageData.data[idx] = 0;
          imageData.data[idx + 1] = 0;
          imageData.data[idx + 2] = 0;
        } else {
          const color = getColor(i, iterations);
          const match = color.match(/hsl\((\d+),\s*(\d+)%,\s*(\d+)%\)/);
          if (match) {
            const h = parseInt(match[1]) / 360;
            const s = parseInt(match[2]) / 100;
            const l = parseInt(match[3]) / 100;
            const [r, g, b] = hslToRgb(h, s, l);
            imageData.data[idx] = r;
            imageData.data[idx + 1] = g;
            imageData.data[idx + 2] = b;
          }
        }
        imageData.data[idx + 3] = 255;
      }
    }

    ctx.putImageData(imageData, 0, 0);

    if (data.length > 0) {
      const maxVal = Math.max(...data.map(d => d.value));
      data.forEach(point => {
        const px = ((point.x - xMin) / (xMax - xMin)) * width;
        const py = ((point.y - yMin) / (yMax - yMin)) * height;
        const size = 5 + (point.value / maxVal) * 15;
        
        ctx.fillStyle = `rgba(0, 255, 0, ${0.5 + (point.value / maxVal) * 0.5})`;
        ctx.beginPath();
        ctx.arc(px, py, size, 0, Math.PI * 2);
        ctx.fill();
        
        if (point.label) {
          ctx.fillStyle = "#0f0";
          ctx.font = "10px monospace";
          ctx.fillText(point.label, px + size + 2, py + 3);
        }
      });
    }
  }, [iterations, zoom, colorScheme, data, getColor]);

  return (
    <div className="space-y-4">
      <canvas
        ref={canvasRef}
        width={600}
        height={400}
        className="border border-primary/30 rounded w-full"
      />
      
      <div className="grid grid-cols-3 gap-4">
        <div>
          <Label className="text-xs">Iteraciones: {iterations}</Label>
          <Slider
            value={[iterations]}
            onValueChange={([v]) => setIterations(v)}
            min={10}
            max={200}
            step={10}
            data-testid="slider-iterations"
          />
        </div>
        <div>
          <Label className="text-xs">Zoom: {zoom.toFixed(1)}x</Label>
          <Slider
            value={[zoom]}
            onValueChange={([v]) => setZoom(v)}
            min={0.5}
            max={10}
            step={0.5}
            data-testid="slider-zoom"
          />
        </div>
        <div>
          <Label className="text-xs">Esquema de Color</Label>
          <div className="flex gap-1 mt-1">
            {(["quantum", "heat", "ocean"] as const).map(scheme => (
              <Button
                key={scheme}
                size="sm"
                variant={colorScheme === scheme ? "default" : "outline"}
                onClick={() => setColorScheme(scheme)}
                className="text-xs px-2"
                data-testid={`btn-color-${scheme}`}
              >
                {scheme}
              </Button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

function TopologicalVisualizer({ data }: { data: DataPoint[] }) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [rotation, setRotation] = useState({ x: 0.5, y: 0.5 });
  const [shape, setShape] = useState<"torus" | "sphere" | "klein">("torus");
  const animationRef = useRef<number | null>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    let angle = 0;

    const draw = () => {
      ctx.fillStyle = "#000";
      ctx.fillRect(0, 0, 600, 400);

      const cx = 300;
      const cy = 200;
      const points: Array<{ x: number; y: number; z: number; color: string }> = [];

      if (shape === "torus") {
        for (let u = 0; u < Math.PI * 2; u += 0.1) {
          for (let v = 0; v < Math.PI * 2; v += 0.1) {
            const R = 100;
            const r = 40;
            const x = (R + r * Math.cos(v)) * Math.cos(u);
            const y = (R + r * Math.cos(v)) * Math.sin(u);
            const z = r * Math.sin(v);
            points.push({ x, y, z, color: `hsl(${(u / Math.PI) * 180 + 180}, 80%, 50%)` });
          }
        }
      } else if (shape === "sphere") {
        for (let phi = 0; phi < Math.PI; phi += 0.15) {
          for (let theta = 0; theta < Math.PI * 2; theta += 0.15) {
            const r = 100;
            const x = r * Math.sin(phi) * Math.cos(theta);
            const y = r * Math.sin(phi) * Math.sin(theta);
            const z = r * Math.cos(phi);
            points.push({ x, y, z, color: `hsl(${(phi / Math.PI) * 180}, 80%, 50%)` });
          }
        }
      } else if (shape === "klein") {
        for (let u = 0; u < Math.PI * 2; u += 0.1) {
          for (let v = 0; v < Math.PI * 2; v += 0.1) {
            const r = 4;
            const x = (r + Math.cos(u / 2) * Math.sin(v) - Math.sin(u / 2) * Math.sin(2 * v)) * Math.cos(u) * 20;
            const y = (r + Math.cos(u / 2) * Math.sin(v) - Math.sin(u / 2) * Math.sin(2 * v)) * Math.sin(u) * 20;
            const z = Math.sin(u / 2) * Math.sin(v) + Math.cos(u / 2) * Math.sin(2 * v) * 20;
            points.push({ x, y, z, color: `hsl(${(u / Math.PI) * 180 + 100}, 70%, 50%)` });
          }
        }
      }

      const cosA = Math.cos(angle + rotation.x);
      const sinA = Math.sin(angle + rotation.x);
      const cosB = Math.cos(rotation.y);
      const sinB = Math.sin(rotation.y);

      const transformed = points.map(p => {
        const x1 = p.x * cosA - p.z * sinA;
        const z1 = p.x * sinA + p.z * cosA;
        const y1 = p.y * cosB - z1 * sinB;
        const z2 = p.y * sinB + z1 * cosB;
        
        const scale = 300 / (300 + z2);
        return {
          x: cx + x1 * scale,
          y: cy + y1 * scale,
          z: z2,
          color: p.color,
          scale
        };
      });

      transformed.sort((a, b) => a.z - b.z);

      transformed.forEach(p => {
        ctx.fillStyle = p.color;
        ctx.globalAlpha = 0.3 + p.scale * 0.5;
        ctx.beginPath();
        ctx.arc(p.x, p.y, 2 + p.scale * 2, 0, Math.PI * 2);
        ctx.fill();
      });

      ctx.globalAlpha = 1;

      if (data.length > 0) {
        const maxVal = Math.max(...data.map(d => d.value));
        data.forEach(point => {
          const x = (point.x - 0.5) * 200;
          const y = (point.y - 0.5) * 200;
          const z = ((point.z || 0) - 0.5) * 200;
          
          const x1 = x * cosA - z * sinA;
          const z1 = x * sinA + z * cosA;
          const y1 = y * cosB - z1 * sinB;
          const z2 = y * sinB + z1 * cosB;
          
          const scale = 300 / (300 + z2);
          const px = cx + x1 * scale;
          const py = cy + y1 * scale;
          
          const size = 5 + (point.value / maxVal) * 15;
          ctx.fillStyle = `rgba(0, 255, 0, ${0.7})`;
          ctx.beginPath();
          ctx.arc(px, py, size * scale, 0, Math.PI * 2);
          ctx.fill();
        });
      }

      angle += 0.01;
      animationRef.current = requestAnimationFrame(draw);
    };

    draw();

    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [rotation, shape, data]);

  return (
    <div className="space-y-4">
      <canvas
        ref={canvasRef}
        width={600}
        height={400}
        className="border border-purple-500/30 rounded w-full cursor-move"
        onMouseMove={(e) => {
          if (e.buttons === 1) {
            setRotation(prev => ({
              x: prev.x + e.movementX * 0.01,
              y: prev.y + e.movementY * 0.01
            }));
          }
        }}
      />
      
      <div className="flex gap-2 justify-center">
        {(["torus", "sphere", "klein"] as const).map(s => (
          <Button
            key={s}
            variant={shape === s ? "default" : "outline"}
            onClick={() => setShape(s)}
            className="gap-2"
            data-testid={`btn-shape-${s}`}
          >
            <Box className="w-4 h-4" />
            {s === "torus" ? "Toro" : s === "sphere" ? "Esfera" : "Botella Klein"}
          </Button>
        ))}
      </div>
      
      <p className="text-xs text-center text-muted-foreground font-mono">
        Arrastra para rotar la figura. Los puntos de datos se proyectan sobre la superficie.
      </p>
    </div>
  );
}

function DataTable({ data, onDataChange }: { data: DataPoint[]; onDataChange: (data: DataPoint[]) => void }) {
  return (
    <div className="space-y-4">
      <ScrollArea className="h-64 border border-border rounded">
        <table className="w-full text-xs font-mono">
          <thead className="bg-muted/50 sticky top-0">
            <tr>
              <th className="p-2 text-left">X</th>
              <th className="p-2 text-left">Y</th>
              <th className="p-2 text-left">Z</th>
              <th className="p-2 text-left">Valor</th>
              <th className="p-2 text-left">Etiqueta</th>
            </tr>
          </thead>
          <tbody>
            {data.map((point, i) => (
              <tr key={i} className="border-b border-border/50 hover:bg-muted/30">
                <td className="p-2">{point.x.toFixed(3)}</td>
                <td className="p-2">{point.y.toFixed(3)}</td>
                <td className="p-2">{(point.z || 0).toFixed(3)}</td>
                <td className="p-2">{point.value.toFixed(2)}</td>
                <td className="p-2">{point.label || "-"}</td>
              </tr>
            ))}
            {data.length === 0 && (
              <tr>
                <td colSpan={5} className="p-4 text-center text-muted-foreground">
                  No hay datos. Importa un archivo Excel o genera datos de prueba.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </ScrollArea>
      
      <div className="flex gap-2">
        <Button
          variant="outline"
          size="sm"
          onClick={() => {
            const newData: DataPoint[] = [];
            for (let i = 0; i < 20; i++) {
              newData.push({
                x: Math.random() * 2 - 1,
                y: Math.random() * 2 - 1,
                z: Math.random(),
                value: Math.random() * 100,
                label: `P${i + 1}`
              });
            }
            onDataChange(newData);
          }}
          className="gap-2"
          data-testid="btn-generate-data"
        >
          <RefreshCw className="w-3 h-3" />
          Generar Datos
        </Button>
        <Button
          variant="outline"
          size="sm"
          onClick={() => onDataChange([])}
          data-testid="btn-clear-data"
        >
          Limpiar
        </Button>
      </div>
    </div>
  );
}

function hslToRgb(h: number, s: number, l: number): [number, number, number] {
  let r, g, b;
  if (s === 0) {
    r = g = b = l;
  } else {
    const hue2rgb = (p: number, q: number, t: number) => {
      if (t < 0) t += 1;
      if (t > 1) t -= 1;
      if (t < 1 / 6) return p + (q - p) * 6 * t;
      if (t < 1 / 2) return q;
      if (t < 2 / 3) return p + (q - p) * (2 / 3 - t) * 6;
      return p;
    };
    const q = l < 0.5 ? l * (1 + s) : l + s - l * s;
    const p = 2 * l - q;
    r = hue2rgb(p, q, h + 1 / 3);
    g = hue2rgb(p, q, h);
    b = hue2rgb(p, q, h - 1 / 3);
  }
  return [Math.round(r * 255), Math.round(g * 255), Math.round(b * 255)];
}

function FormulasPanel({ formulas }: { formulas: ExcelFormula[] }) {
  return (
    <div className="space-y-4">
      <ScrollArea className="h-64 border border-border rounded">
        <table className="w-full text-xs font-mono">
          <thead className="bg-muted/50 sticky top-0">
            <tr>
              <th className="p-2 text-left w-20">Celda</th>
              <th className="p-2 text-left">Fórmula</th>
              <th className="p-2 text-left w-32">Valor</th>
            </tr>
          </thead>
          <tbody>
            {formulas.map((f, i) => (
              <tr key={i} className="border-b border-border/50 hover:bg-muted/30">
                <td className="p-2 text-cyan-400">{f.cell}</td>
                <td className="p-2 text-yellow-400">={f.formula}</td>
                <td className="p-2">{String(f.value)}</td>
              </tr>
            ))}
            {formulas.length === 0 && (
              <tr>
                <td colSpan={3} className="p-4 text-center text-muted-foreground">
                  No se encontraron fórmulas en el archivo Excel.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </ScrollArea>
      <p className="text-xs text-muted-foreground text-center font-mono">
        Las fórmulas se extraen automáticamente de los archivos Excel importados.
        <br />
        Nota: Los gráficos de Excel no pueden ser extraídos directamente.
      </p>
    </div>
  );
}

export default function QuantumVisualizerPage() {
  const [data, setData] = useState<DataPoint[]>([]);
  const [formulas, setFormulas] = useState<ExcelFormula[]>([]);
  const [fileName, setFileName] = useState<string>("");
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setFileName(file.name);
    const reader = new FileReader();

    reader.onload = (event) => {
      try {
        const binaryStr = event.target?.result;
        const workbook = XLSX.read(binaryStr, { type: "binary", cellFormula: true });
        const sheetName = workbook.SheetNames[0];
        const sheet = workbook.Sheets[sheetName];
        
        const extractedFormulas: ExcelFormula[] = [];
        const range = XLSX.utils.decode_range(sheet['!ref'] || 'A1');
        
        for (let R = range.s.r; R <= range.e.r; ++R) {
          for (let C = range.s.c; C <= range.e.c; ++C) {
            const cellAddress = XLSX.utils.encode_cell({ r: R, c: C });
            const cell = sheet[cellAddress];
            if (cell && cell.f) {
              extractedFormulas.push({
                cell: cellAddress,
                formula: cell.f,
                value: cell.v !== undefined ? cell.v : ''
              });
            }
          }
        }
        setFormulas(extractedFormulas);
        
        const jsonData = XLSX.utils.sheet_to_json(sheet) as any[];

        const parsedData: DataPoint[] = jsonData.map((row, i) => ({
          x: parseFloat(row.x || row.X || row.col1 || Math.random() * 2 - 1),
          y: parseFloat(row.y || row.Y || row.col2 || Math.random() * 2 - 1),
          z: parseFloat(row.z || row.Z || row.col3 || Math.random()),
          value: parseFloat(row.value || row.Value || row.val || row.col4 || Math.random() * 100),
          label: row.label || row.Label || row.name || `Row${i + 1}`
        }));

        setData(parsedData);
      } catch (error) {
        console.error("Error parsing Excel:", error);
      }
    };

    reader.readAsBinaryString(file);
  };

  const exportToExcel = () => {
    const ws = XLSX.utils.json_to_sheet(data.map(d => ({
      x: d.x,
      y: d.y,
      z: d.z || 0,
      value: d.value,
      label: d.label || ""
    })));
    const wb = XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(wb, ws, "QuantumData");
    XLSX.writeFile(wb, "quantum_data_export.xlsx");
  };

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
            <BarChart3 className="w-6 h-6 text-purple-400" />
            <h1 className="text-2xl font-bold font-mono text-purple-400">Quantum Data Visualizer</h1>
          </div>
          <Badge variant="outline" className="ml-auto border-purple-500/30 text-purple-400">
            <Atom className="w-3 h-3 mr-1" />
            Fractales & Topología
          </Badge>
        </div>
        <p className="text-sm text-muted-foreground font-mono">
          Visualiza datos cuánticos en 2D (fractales) y 3D (formas topológicas). Importa desde Excel.
        </p>
      </header>

      <div className="mb-4 flex gap-2 items-center flex-wrap">
        <input
          type="file"
          ref={fileInputRef}
          onChange={handleFileUpload}
          accept=".xls,.xlsx,.csv"
          className="hidden"
        />
        <Button
          variant="outline"
          onClick={() => fileInputRef.current?.click()}
          className="gap-2"
          data-testid="btn-upload"
        >
          <Upload className="w-4 h-4" />
          Importar Excel
        </Button>
        <Button
          variant="outline"
          onClick={exportToExcel}
          disabled={data.length === 0}
          className="gap-2"
          data-testid="btn-export"
        >
          <Download className="w-4 h-4" />
          Exportar
        </Button>
        {fileName && (
          <Badge variant="secondary" className="gap-1">
            <FileSpreadsheet className="w-3 h-3" />
            {fileName}
          </Badge>
        )}
        <span className="text-xs text-muted-foreground ml-auto font-mono">
          {data.length} puntos de datos
        </span>
      </div>

      <Tabs defaultValue="fractal" className="space-y-4">
        <TabsList className="grid grid-cols-4 w-full max-w-2xl">
          <TabsTrigger value="fractal" className="font-mono text-xs gap-2" data-testid="tab-fractal">
            <Grid3X3 className="w-3 h-3" />
            Fractal 2D
          </TabsTrigger>
          <TabsTrigger value="topology" className="font-mono text-xs gap-2" data-testid="tab-topology">
            <Box className="w-3 h-3" />
            Topología 3D
          </TabsTrigger>
          <TabsTrigger value="data" className="font-mono text-xs gap-2" data-testid="tab-data">
            <FileSpreadsheet className="w-3 h-3" />
            Datos
          </TabsTrigger>
          <TabsTrigger value="formulas" className="font-mono text-xs gap-2" data-testid="tab-formulas">
            <Calculator className="w-3 h-3" />
            Fórmulas
          </TabsTrigger>
        </TabsList>

        <TabsContent value="fractal">
          <Card className="border-cyan-500/20">
            <CardHeader>
              <CardTitle className="font-mono text-cyan-400 flex items-center gap-2">
                <Grid3X3 className="w-5 h-5" />
                Visualización Fractal (Mandelbrot)
              </CardTitle>
            </CardHeader>
            <CardContent>
              <FractalVisualizer data={data} />
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="topology">
          <Card className="border-purple-500/20">
            <CardHeader>
              <CardTitle className="font-mono text-purple-400 flex items-center gap-2">
                <Box className="w-5 h-5" />
                Visualización Topológica 3D
              </CardTitle>
            </CardHeader>
            <CardContent>
              <TopologicalVisualizer data={data} />
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="data">
          <Card className="border-green-500/20">
            <CardHeader>
              <CardTitle className="font-mono text-green-400 flex items-center gap-2">
                <FileSpreadsheet className="w-5 h-5" />
                Tabla de Datos
              </CardTitle>
            </CardHeader>
            <CardContent>
              <DataTable data={data} onDataChange={setData} />
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="formulas">
          <Card className="border-yellow-500/20">
            <CardHeader>
              <CardTitle className="font-mono text-yellow-400 flex items-center gap-2">
                <Calculator className="w-5 h-5" />
                Fórmulas de Excel
              </CardTitle>
            </CardHeader>
            <CardContent>
              <FormulasPanel formulas={formulas} />
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}
