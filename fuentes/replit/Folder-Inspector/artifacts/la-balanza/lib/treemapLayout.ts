export interface LayoutItem<T> {
  item: T;
  value: number;
}

export interface LaidOutRect<T> {
  item: T;
  x: number;
  y: number;
  w: number;
  h: number;
}

function worst(areas: number[], side: number): number {
  if (areas.length === 0) return Infinity;
  let sum = 0;
  let max = -Infinity;
  let min = Infinity;
  for (const a of areas) {
    sum += a;
    if (a > max) max = a;
    if (a < min) min = a;
  }
  const s2 = sum * sum;
  const side2 = side * side;
  return Math.max((side2 * max) / s2, s2 / (side2 * min));
}

/**
 * Squarified treemap layout (Bruls, Huizing & van Wijk). Returns a rectangle
 * for each input item, packed into the given bounds with near-square aspect
 * ratios. Items with non-positive value are ignored.
 */
export function squarify<T>(
  input: LayoutItem<T>[],
  x0: number,
  y0: number,
  width: number,
  height: number,
): LaidOutRect<T>[] {
  const out: LaidOutRect<T>[] = [];
  const filtered = input.filter((d) => d.value > 0);
  let total = 0;
  for (const d of filtered) total += d.value;
  if (total <= 0 || width <= 0 || height <= 0) return out;

  const scale = (width * height) / total;
  const items = filtered.map((d) => ({ item: d.item, area: d.value * scale }));

  let rx = x0;
  let ry = y0;
  let rw = width;
  let rh = height;
  let i = 0;

  while (i < items.length) {
    const side = Math.min(rw, rh);
    const row: { item: T; area: number }[] = [];
    const rowAreas: number[] = [];

    while (i < items.length) {
      const candidate = [...rowAreas, items[i].area];
      if (rowAreas.length === 0 || worst(candidate, side) <= worst(rowAreas, side)) {
        row.push(items[i]);
        rowAreas.push(items[i].area);
        i += 1;
      } else {
        break;
      }
    }

    let rowArea = 0;
    for (const a of rowAreas) rowArea += a;
    const thickness = rowArea / side;

    if (rw >= rh) {
      // Lay the row as a vertical column on the left edge.
      let oy = ry;
      for (const r of row) {
        const cellH = thickness > 0 ? r.area / thickness : 0;
        out.push({ item: r.item, x: rx, y: oy, w: thickness, h: cellH });
        oy += cellH;
      }
      rx += thickness;
      rw -= thickness;
    } else {
      // Lay the row as a horizontal band on the top edge.
      let ox = rx;
      for (const r of row) {
        const cellW = thickness > 0 ? r.area / thickness : 0;
        out.push({ item: r.item, x: ox, y: ry, w: cellW, h: thickness });
        ox += cellW;
      }
      ry += thickness;
      rh -= thickness;
    }
  }

  return out;
}
