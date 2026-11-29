import type { TreeNode } from "./types";

export type ChartMetric = "size" | "count";
export interface ChartPart { label: string; value: number }
const valid = (value: number) => Number.isFinite(value) && value > 0 ? value : 0;

/** At most five slices; the remainder is retained rather than dropped. */
export function typeComposition(node: TreeNode, metric: ChartMetric): ChartPart[] {
  const parts = Object.values(node.fileTypes)
    .map((type) => ({
      label: type.ext === "sin extensión" ? "Sin extensión" : `.${type.ext}`,
      value: valid(metric === "size" ? type.size : type.count),
    }))
    .filter((part) => part.value > 0)
    .sort((a, b) => b.value - a.value || a.label.localeCompare(b.label));
  if (parts.length <= 5) return parts;
  return [...parts.slice(0, 4), { label: "Otros tipos", value: parts.slice(4).reduce((sum, part) => sum + part.value, 0) }];
}

export function childRanking(node: TreeNode, metric: ChartMetric) {
  return (node.children ?? [])
    .map((child) => ({ node: child, value: valid(metric === "size" ? child.size : child.fileCount) }))
    .filter((part) => part.value > 0)
    .sort((a, b) => b.value - a.value || a.node.name.localeCompare(b.node.name))
    .slice(0, 8);
}
