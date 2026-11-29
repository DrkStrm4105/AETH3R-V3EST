import { Feather } from "@expo/vector-icons";
import React, { useMemo } from "react";
import { FlatList, StyleSheet, Text, View } from "react-native";

import { useColors } from "@/hooks/useColors";
import { categoryOf, formatCount, formatSize, percent } from "@/lib/format";
import type { FileTypeInfo, TreeNode } from "@/lib/types";

interface Props {
  node: TreeNode;
}

const CATEGORY_ICON: Record<string, keyof typeof Feather.glyphMap> = {
  image: "image",
  video: "film",
  audio: "music",
  document: "file-text",
  archive: "archive",
  code: "code",
  file: "file",
};

/**
 * Recursive file-type breakdown for the current folder. Sizes and counts in
 * `node.fileTypes` already include every nested subfolder (aggregated by the
 * scanner), so this answers "what kind of files take up the space here?".
 */
export function FileTypes({ node }: Props) {
  const colors = useColors();

  const data = useMemo<FileTypeInfo[]>(
    () => Object.values(node.fileTypes).sort((a, b) => b.size - a.size),
    [node],
  );

  if (data.length === 0) {
    return (
      <View style={styles.empty}>
        <Feather name="pie-chart" size={36} color={colors.mutedForeground} />
        <Text style={[styles.emptyText, { color: colors.mutedForeground }]}>
          No hay archivos en esta carpeta.
        </Text>
      </View>
    );
  }

  return (
    <FlatList
      data={data}
      keyExtractor={(item) => item.ext}
      contentContainerStyle={styles.listContent}
      showsVerticalScrollIndicator={false}
      ListHeaderComponent={
        <Text style={[styles.caption, { color: colors.mutedForeground }]}>
          Desglose por tipo de archivo, incluidas todas las subcarpetas.
        </Text>
      }
      renderItem={({ item }) => {
        const pct = percent(item.size, node.size);
        const icon = CATEGORY_ICON[categoryOf(item.ext)];
        const label =
          item.ext === "sin extensión" ? "Sin extensión" : item.ext.toUpperCase();
        return (
          <View style={[styles.row, { borderBottomColor: colors.border }]}>
            <View
              style={[
                styles.iconWrap,
                { backgroundColor: colors.muted, borderRadius: 10 },
              ]}
            >
              <Feather name={icon} size={18} color={colors.mutedForeground} />
            </View>

            <View style={styles.info}>
              <Text
                style={[styles.name, { color: colors.foreground }]}
                numberOfLines={1}
              >
                {label}
              </Text>
              <View style={styles.metaRow}>
                <Text style={[styles.meta, { color: colors.mutedForeground }]}>
                  {formatCount(item.count)} archivos
                </Text>
                <View style={[styles.barTrack, { backgroundColor: colors.muted }]}>
                  <View
                    style={[
                      styles.barFill,
                      { width: `${pct}%`, backgroundColor: colors.accent },
                    ]}
                  />
                </View>
              </View>
            </View>

            <View style={styles.right}>
              <Text style={[styles.size, { color: colors.foreground }]}>
                {formatSize(item.size)}
              </Text>
              <Text style={[styles.pct, { color: colors.mutedForeground }]}>
                {pct.toFixed(0)}%
              </Text>
            </View>
          </View>
        );
      }}
    />
  );
}

const styles = StyleSheet.create({
  listContent: {
    paddingBottom: 24,
  },
  caption: {
    fontFamily: "Inter_400Regular",
    fontSize: 12,
    paddingVertical: 10,
  },
  row: {
    flexDirection: "row",
    alignItems: "center",
    gap: 12,
    paddingVertical: 11,
    borderBottomWidth: StyleSheet.hairlineWidth,
  },
  iconWrap: {
    width: 38,
    height: 38,
    alignItems: "center",
    justifyContent: "center",
  },
  info: {
    flex: 1,
  },
  name: {
    fontFamily: "Inter_500Medium",
    fontSize: 14,
  },
  metaRow: {
    flexDirection: "row",
    alignItems: "center",
    gap: 8,
    marginTop: 4,
  },
  meta: {
    fontFamily: "Inter_400Regular",
    fontSize: 11,
    minWidth: 64,
  },
  barTrack: {
    flex: 1,
    height: 4,
    borderRadius: 999,
    overflow: "hidden",
  },
  barFill: {
    height: 4,
    borderRadius: 999,
  },
  right: {
    alignItems: "flex-end",
    gap: 2,
  },
  size: {
    fontFamily: "Inter_600SemiBold",
    fontSize: 13,
  },
  pct: {
    fontFamily: "Inter_400Regular",
    fontSize: 11,
  },
  empty: {
    flex: 1,
    alignItems: "center",
    justifyContent: "center",
    gap: 10,
    padding: 24,
  },
  emptyText: {
    fontFamily: "Inter_400Regular",
    fontSize: 14,
  },
});
