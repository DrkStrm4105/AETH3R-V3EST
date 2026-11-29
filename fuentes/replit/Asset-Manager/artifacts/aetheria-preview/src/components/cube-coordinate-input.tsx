import { useEffect, useState } from "react";

export function CubeCoordinateInput({ value, min, max, name, onValue }: {
  value: number; min: number; max: number; name: string; onValue: (value: number) => void;
}) {
  const [draft, setDraft] = useState(String(value));
  useEffect(() => setDraft(String(value)), [value]);
  return <input type="number" step={1} min={min} max={max} value={draft}
    aria-label={`Coordenada cúbica ${name}`} data-testid={`input-sel-${name}`}
    className="w-14 bg-background border border-border px-1 py-0.5"
    onBlur={() => setDraft(String(value))}
    onChange={e => {
      const raw = e.target.value;
      setDraft(raw);
      if (raw === "" || !Number.isFinite(Number(raw))) return;
      onValue(Math.max(min, Math.min(max, Math.trunc(Number(raw)))));
    }} />;
}
