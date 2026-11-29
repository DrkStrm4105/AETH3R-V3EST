import React, { useMemo, useState } from "react";
import { Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import Svg, { Circle, Path } from "react-native-svg";
import { Feather } from "@expo/vector-icons";
import { useColors } from "@/hooks/useColors";
import { childRanking, typeComposition, type ChartMetric } from "@/lib/chartData";
import { formatCount, formatSize, percent } from "@/lib/format";
import type { TreeNode } from "@/lib/types";

export function StorageCharts({ node, onEnterFolder }: { node: TreeNode; onEnterFolder: (node: TreeNode) => void }) {
  const c = useColors();
  const [metric, setMetric] = useState<ChartMetric>("size");
  const parts = useMemo(() => typeComposition(node, metric), [node, metric]);
  const ranking = useMemo(() => childRanking(node, metric), [node, metric]);
  const total = parts.reduce((sum, part) => sum + part.value, 0);
  const colors = [c.primary, c.accent, c.warning, c.destructive, c.mutedForeground];
  const format = (value: number) => metric === "size" ? formatSize(value) : `${formatCount(value)} archivos`;
  let angle = -Math.PI / 2;

  return (
    <ScrollView contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
      <View style={styles.metricRow}>
        {(["size", "count"] as const).map((option) => (
          <Pressable key={option} accessibilityRole="tab" accessibilityState={{ selected: metric === option }}
            onPress={() => setMetric(option)} style={[styles.metric, {
              backgroundColor: metric === option ? c.primary : c.secondary, borderRadius: c.radius,
            }]}>
            <Text style={{ color: metric === option ? c.primaryForeground : c.foreground }}>
              {option === "size" ? "Espacio ocupado" : "Cantidad de archivos"}
            </Text>
          </Pressable>
        ))}
      </View>
      <Text style={[styles.caption, { color: c.mutedForeground }]}>
        {node.name} · {format(total)}. Incluye subcarpetas. No representa la capacidad total ni el espacio libre del dispositivo.
      </Text>
      {!total ? (
        <View style={[styles.card, { backgroundColor: c.card, borderRadius: c.radius }]}>
          <Text style={{ color: c.foreground }}>{metric === "size" ? "No hay bytes registrados para representar. Puedes consultar la cantidad de archivos, incluidos los vacíos." : "No hay archivos registrados en esta carpeta."}</Text>
        </View>
      ) : (
        <>
          <View style={[styles.card, { backgroundColor: c.card, borderRadius: c.radius }]}>
            <Text style={[styles.heading, { color: c.foreground }]}>Distribución por tipo</Text>
            <View accessible accessibilityLabel={parts.map((part) => `${part.label}: ${format(part.value)}, ${percent(part.value, total).toFixed(1)} por ciento`).join(". ")}
              style={styles.pie}>
              <Svg width={220} height={220} viewBox="0 0 220 220">
                {parts.length === 1 ? <Circle cx={110} cy={110} r={100} fill={colors[0]} /> :
                  parts.map((part, index) => {
                    const start = angle;
                    const span = part.value / total * Math.PI * 2;
                    angle += span;
                    const x1 = 110 + 100 * Math.cos(start);
                    const y1 = 110 + 100 * Math.sin(start);
                    const x2 = 110 + 100 * Math.cos(angle);
                    const y2 = 110 + 100 * Math.sin(angle);
                    return <Path key={part.label} fill={colors[index]}
                      d={`M 110 110 L ${x1} ${y1} A 100 100 0 ${span > Math.PI ? 1 : 0} 1 ${x2} ${y2} Z`} />;
                  })}
              </Svg>
            </View>
            {parts.map((part, index) => (
              <View key={part.label} style={styles.legend}>
                <View style={[styles.swatch, { backgroundColor: colors[index] }]} />
                <Text style={[styles.label, { color: c.foreground }]}>{part.label}</Text>
                <Text style={{ color: c.foreground }}>{format(part.value)} · {percent(part.value, total).toFixed(1)}%</Text>
              </View>
            ))}
            <Text style={[styles.caption, { color: c.mutedForeground }]}>Si hay más de cinco tipos, se muestran los cuatro mayores y el resto se agrupa en «Otros tipos».</Text>
          </View>

          <View style={[styles.card, { backgroundColor: c.card, borderRadius: c.radius }]}>
            <Text style={[styles.heading, { color: c.foreground }]}>
              {metric === "size" ? "Qué ocupa más espacio" : "Dónde hay más archivos"}
            </Text>
            <Text style={[styles.caption, { color: c.mutedForeground }]}>
              Hasta 8 elementos de esta carpeta. Las barras se comparan con el mayor; el porcentaje es sobre el total. Toca una carpeta para explorar su desglose.
            </Text>
            {ranking.map(({ node: child, value }) => (
              <Pressable key={child.uri} disabled={!child.isDirectory} onPress={() => onEnterFolder(child)}
                accessibilityRole={child.isDirectory ? "button" : "text"}
                accessibilityLabel={`${child.name}, ${format(value)}, ${percent(value, total).toFixed(1)} por ciento${child.isDirectory ? ", ver desglose" : ""}`}
                style={styles.barRow}>
                <View style={styles.barLabel}>
                  <Feather name={child.isDirectory ? "folder" : "file"} size={16} color={c.primary} />
                  <Text numberOfLines={2} style={[styles.label, { color: c.foreground }]}>{child.name}</Text>
                  {child.isDirectory && <Feather name="chevron-right" size={16} color={c.primary} />}
                </View>
                <View style={[styles.track, { backgroundColor: c.secondary }]}>
                  <View style={[styles.fill, { backgroundColor: c.primary, width: `${value / ranking[0].value * 100}%` }]} />
                </View>
                <Text style={{ color: c.mutedForeground }}>{format(value)} · {percent(value, total).toFixed(1)}%</Text>
              </Pressable>
            ))}
          </View>
        </>
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  content: { paddingBottom: 28, gap: 14 },
  metricRow: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  metric: { minHeight: 44, paddingHorizontal: 14, alignItems: "center", justifyContent: "center" },
  caption: { fontSize: 12, lineHeight: 18 },
  card: { padding: 16, gap: 14 },
  heading: { fontFamily: "Inter_600SemiBold", fontSize: 17 },
  pie: { alignSelf: "center" },
  legend: { flexDirection: "row", flexWrap: "wrap", alignItems: "center", gap: 8 },
  label: { flex: 1, fontFamily: "Inter_500Medium", fontSize: 13 },
  swatch: { width: 12, height: 12, borderRadius: 3 },
  barRow: { gap: 7, paddingVertical: 4 },
  barLabel: { flexDirection: "row", alignItems: "center", gap: 8 },
  track: { height: 14, borderRadius: 5, overflow: "hidden" },
  fill: { height: "100%", borderRadius: 5 },
});
