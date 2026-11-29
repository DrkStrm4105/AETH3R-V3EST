import { MaterialCommunityIcons } from "@expo/vector-icons";
import React from "react";
import { ActivityIndicator, Pressable, StyleSheet, Text, View } from "react-native";

import { useColors } from "@/hooks/useColors";
import { formatCount, formatSize } from "@/lib/format";
import type { ScanProgress as Progress } from "@/lib/types";

interface Props {
  progress: Progress | null;
  onCancel: () => void;
}

export function ScanProgress({ progress, onCancel }: Props) {
  const colors = useColors();
  return (
    <View style={styles.container}>
      <MaterialCommunityIcons
        name="scale-balance"
        size={44}
        color={colors.primary}
      />
      <ActivityIndicator
        color={colors.primary}
        size="large"
        style={styles.spinner}
      />
      <Text style={[styles.title, { color: colors.foreground }]}>
        Analizando…
      </Text>

      <View style={styles.stats}>
        <Stat
          label="Carpetas"
          value={formatCount(progress?.folders ?? 0)}
          colors={colors}
        />
        <Stat
          label="Archivos"
          value={formatCount(progress?.files ?? 0)}
          colors={colors}
        />
        <Stat
          label="Peso"
          value={formatSize(progress?.bytes ?? 0)}
          colors={colors}
        />
      </View>

      {!!progress?.currentPath && (
        <Text
          style={[styles.path, { color: colors.mutedForeground }]}
          numberOfLines={1}
        >
          {progress.currentPath}
        </Text>
      )}

      <Pressable
        onPress={onCancel}
        style={[styles.cancel, { borderColor: colors.border }]}
      >
        <Text style={[styles.cancelText, { color: colors.foreground }]}>
          Cancelar
        </Text>
      </Pressable>
    </View>
  );
}

function Stat({
  label,
  value,
  colors,
}: {
  label: string;
  value: string;
  colors: ReturnType<typeof useColors>;
}) {
  return (
    <View style={styles.stat}>
      <Text style={[styles.statValue, { color: colors.foreground }]} numberOfLines={1}>
        {value}
      </Text>
      <Text style={[styles.statLabel, { color: colors.mutedForeground }]}>
        {label}
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    alignItems: "center",
    justifyContent: "center",
    padding: 24,
    gap: 8,
  },
  spinner: {
    marginTop: 8,
  },
  title: {
    fontFamily: "Inter_700Bold",
    fontSize: 20,
    marginTop: 4,
  },
  stats: {
    flexDirection: "row",
    gap: 12,
    marginTop: 20,
    width: "100%",
    justifyContent: "center",
  },
  stat: {
    alignItems: "center",
    minWidth: 86,
  },
  statValue: {
    fontFamily: "Inter_700Bold",
    fontSize: 17,
  },
  statLabel: {
    fontFamily: "Inter_400Regular",
    fontSize: 12,
    marginTop: 2,
  },
  path: {
    fontFamily: "Inter_400Regular",
    fontSize: 12,
    marginTop: 18,
    maxWidth: "100%",
    paddingHorizontal: 12,
  },
  cancel: {
    marginTop: 26,
    paddingHorizontal: 28,
    paddingVertical: 11,
    borderWidth: 1,
    borderRadius: 999,
  },
  cancelText: {
    fontFamily: "Inter_600SemiBold",
    fontSize: 14,
  },
});
