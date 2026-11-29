import { Feather, MaterialCommunityIcons } from "@expo/vector-icons";
import React, { useMemo, useState } from "react";
import { FlatList, Pressable, StyleSheet, Text, View } from "react-native";

import { useColors } from "@/hooks/useColors";
import { categoryOf, extOf, formatCount, formatSize, percent } from "@/lib/format";
import type { FileEntry, TreeNode } from "@/lib/types";

interface Props {
  node: TreeNode;
  onEnterFolder: (node: TreeNode) => void;
  onSelectFile: (file: FileEntry) => void;
}

type SortKey = "size" | "name" | "count";

const CATEGORY_ICON: Record<string, keyof typeof Feather.glyphMap> = {
  image: "image",
  video: "film",
  audio: "music",
  document: "file-text",
  archive: "archive",
  code: "code",
  file: "file",
};

const SORTS: { key: SortKey; label: string }[] = [
  { key: "size", label: "Peso" },
  { key: "name", label: "Nombre" },
  { key: "count", label: "Archivos" },
];

export function FileList({ node, onEnterFolder, onSelectFile }: Props) {
  const colors = useColors();
  const [sort, setSort] = useState<SortKey>("size");

  const data = useMemo(() => {
    const items = [...(node.children ?? [])];
    if (sort === "name") {
      items.sort((a, b) => a.name.localeCompare(b.name, "es"));
    } else if (sort === "count") {
      items.sort((a, b) => b.fileCount - a.fileCount);
    } else {
      items.sort((a, b) => b.size - a.size);
    }
    return items;
  }, [node, sort]);

  if (data.length === 0) {
    return (
      <View style={styles.empty}>
        <Feather name="folder" size={36} color={colors.mutedForeground} />
        <Text style={[styles.emptyText, { color: colors.mutedForeground }]}>
          Esta carpeta está vacía.
        </Text>
      </View>
    );
  }

  return (
    <FlatList
      data={data}
      keyExtractor={(item) => item.uri}
      contentContainerStyle={styles.listContent}
      showsVerticalScrollIndicator={false}
      ListHeaderComponent={
        <View style={styles.sortRow}>
          {SORTS.map((s) => {
            const active = s.key === sort;
            return (
              <Pressable
                key={s.key}
                onPress={() => setSort(s.key)}
                style={[
                  styles.sortChip,
                  {
                    backgroundColor: active ? colors.primary : colors.secondary,
                  },
                ]}
              >
                <Text
                  style={[
                    styles.sortText,
                    {
                      color: active
                        ? colors.primaryForeground
                        : colors.mutedForeground,
                    },
                  ]}
                >
                  {s.label}
                </Text>
              </Pressable>
            );
          })}
        </View>
      }
      renderItem={({ item }) => {
        const pct = percent(item.size, node.size);
        const icon: keyof typeof Feather.glyphMap = item.isDirectory
          ? "folder"
          : CATEGORY_ICON[categoryOf(extOf(item.name))];
        return (
          <Pressable
            onPress={() => {
              if (item.isDirectory) {
                onEnterFolder(item);
              } else {
                onSelectFile({
                  name: item.name,
                  uri: item.uri,
                  size: item.size,
                  ext: extOf(item.name),
                  path: node.name,
                  modificationTime: item.modificationTime,
                });
              }
            }}
            style={[styles.row, { borderBottomColor: colors.border }]}
          >
            <View
              style={[
                styles.iconWrap,
                {
                  backgroundColor: item.isDirectory
                    ? colors.secondary
                    : colors.muted,
                  borderRadius: 10,
                },
              ]}
            >
              <Feather
                name={icon}
                size={18}
                color={item.isDirectory ? colors.primary : colors.mutedForeground}
              />
            </View>

            <View style={styles.info}>
              <Text
                style={[styles.name, { color: colors.foreground }]}
                numberOfLines={1}
              >
                {item.name}
              </Text>
              <View style={styles.metaRow}>
                <Text style={[styles.meta, { color: colors.mutedForeground }]}>
                  {item.isDirectory
                    ? `${formatCount(item.fileCount)} archivos`
                    : extOf(item.name).toUpperCase()}
                </Text>
                <View
                  style={[styles.barTrack, { backgroundColor: colors.muted }]}
                >
                  <View
                    style={[
                      styles.barFill,
                      {
                        width: `${pct}%`,
                        backgroundColor: item.isDirectory
                          ? colors.primary
                          : colors.accent,
                      },
                    ]}
                  />
                </View>
              </View>
            </View>

            <View style={styles.right}>
              <Text style={[styles.size, { color: colors.foreground }]}>
                {formatSize(item.size)}
              </Text>
              {item.isDirectory ? (
                <Feather
                  name="chevron-right"
                  size={16}
                  color={colors.mutedForeground}
                />
              ) : (
                <MaterialCommunityIcons
                  name="dots-horizontal"
                  size={16}
                  color={colors.mutedForeground}
                />
              )}
            </View>
          </Pressable>
        );
      }}
    />
  );
}

const styles = StyleSheet.create({
  listContent: {
    paddingBottom: 24,
  },
  sortRow: {
    flexDirection: "row",
    gap: 8,
    paddingVertical: 10,
  },
  sortChip: {
    paddingHorizontal: 14,
    paddingVertical: 7,
    borderRadius: 999,
  },
  sortText: {
    fontFamily: "Inter_600SemiBold",
    fontSize: 12,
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
