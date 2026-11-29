import { Feather, MaterialCommunityIcons } from "@expo/vector-icons";
import React from "react";
import { StyleSheet, Text, View } from "react-native";

import { useColors } from "@/hooks/useColors";
import { formatCount, formatSize } from "@/lib/format";
import type { ScanResult } from "@/lib/types";

interface Props {
  result: ScanResult;
}

export function Summary({ result }: Props) {
  const colors = useColors();
  const date = new Date(result.scannedAt).toLocaleString("es-ES", {
    day: "2-digit",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
  });

  return (
    <View
      style={[
        styles.card,
        {
          backgroundColor: colors.card,
          borderColor: colors.border,
          borderRadius: colors.radius,
        },
      ]}
    >
      <View style={styles.top}>
        <View style={styles.totalBlock}>
          <Text style={[styles.totalSize, { color: colors.foreground }]}>
            {formatSize(result.root.size)}
          </Text>
          <Text style={[styles.totalLabel, { color: colors.mutedForeground }]}>
            {formatCount(result.root.fileCount)} archivos
          </Text>
        </View>
        <View
          style={[
            styles.badge,
            { backgroundColor: colors.secondary, borderRadius: 999 },
          ]}
        >
          <MaterialCommunityIcons
            name={result.method === "full" ? "cellphone" : "folder-outline"}
            size={13}
            color={colors.primary}
          />
          <Text style={[styles.badgeText, { color: colors.foreground }]}>
            {result.method === "full" ? "Completo" : "Carpeta"}
          </Text>
        </View>
      </View>

      {!!result.unreadableEntries && (
        <Text style={{ color: colors.warning, marginTop: 10, fontSize: 13 }}>
          Análisis parcial: no se pudieron leer {formatCount(result.unreadableEntries)} elementos o carpetas.
          Los totales no incluyen su contenido.
        </Text>
      )}

      <View style={[styles.footer, { borderTopColor: colors.border }]}>
        <Feather name="folder" size={13} color={colors.mutedForeground} />
        <Text
          style={[styles.source, { color: colors.mutedForeground }]}
          numberOfLines={1}
        >
          {result.rootLabel}
        </Text>
        <Text style={[styles.date, { color: colors.mutedForeground }]}>{date}</Text>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    borderWidth: 1,
    padding: 16,
  },
  top: {
    flexDirection: "row",
    alignItems: "flex-start",
    justifyContent: "space-between",
  },
  totalBlock: {
    flex: 1,
  },
  totalSize: {
    fontFamily: "Inter_700Bold",
    fontSize: 30,
    letterSpacing: -0.5,
  },
  totalLabel: {
    fontFamily: "Inter_500Medium",
    fontSize: 13,
    marginTop: 2,
  },
  badge: {
    flexDirection: "row",
    alignItems: "center",
    gap: 5,
    paddingHorizontal: 10,
    paddingVertical: 6,
  },
  badgeText: {
    fontFamily: "Inter_600SemiBold",
    fontSize: 12,
  },
  footer: {
    flexDirection: "row",
    alignItems: "center",
    gap: 6,
    marginTop: 14,
    paddingTop: 12,
    borderTopWidth: StyleSheet.hairlineWidth,
  },
  source: {
    flex: 1,
    fontFamily: "Inter_400Regular",
    fontSize: 12,
  },
  date: {
    fontFamily: "Inter_400Regular",
    fontSize: 12,
  },
});
