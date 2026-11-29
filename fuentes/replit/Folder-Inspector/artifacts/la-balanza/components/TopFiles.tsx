import { Feather } from "@expo/vector-icons";
import React, { useMemo, useState } from "react";
import { FlatList, Pressable, StyleSheet, Text, View } from "react-native";

import { useColors } from "@/hooks/useColors";
import { categoryOf, formatSize } from "@/lib/format";
import type { FileEntry } from "@/lib/types";

interface Props {
  files: FileEntry[];
  onSelectFile: (file: FileEntry) => void;
}

const COUNTS = [20, 50, 100];

const CATEGORY_ICON: Record<string, keyof typeof Feather.glyphMap> = {
  image: "image",
  video: "film",
  audio: "music",
  document: "file-text",
  archive: "archive",
  code: "code",
  file: "file",
};

export function TopFiles({ files, onSelectFile }: Props) {
  const colors = useColors();
  const [count, setCount] = useState(50);

  const data = useMemo(() => files.slice(0, count), [files, count]);

  if (files.length === 0) {
    return (
      <View style={styles.empty}>
        <Feather name="inbox" size={36} color={colors.mutedForeground} />
        <Text style={[styles.emptyText, { color: colors.mutedForeground }]}>
          No se encontraron archivos.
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
        <View style={styles.countRow}>
          <Text style={[styles.countLabel, { color: colors.mutedForeground }]}>
            Mostrar
          </Text>
          {COUNTS.map((c) => {
            const active = c === count;
            return (
              <Pressable
                key={c}
                onPress={() => setCount(c)}
                style={[
                  styles.countChip,
                  { backgroundColor: active ? colors.primary : colors.secondary },
                ]}
              >
                <Text
                  style={[
                    styles.countText,
                    {
                      color: active
                        ? colors.primaryForeground
                        : colors.mutedForeground,
                    },
                  ]}
                >
                  {c}
                </Text>
              </Pressable>
            );
          })}
        </View>
      }
      renderItem={({ item, index }) => (
        <Pressable
          onPress={() => onSelectFile(item)}
          style={[styles.row, { borderBottomColor: colors.border }]}
        >
          <Text style={[styles.rank, { color: colors.mutedForeground }]}>
            {index + 1}
          </Text>
          <View
            style={[
              styles.iconWrap,
              { backgroundColor: colors.muted, borderRadius: 10 },
            ]}
          >
            <Feather
              name={CATEGORY_ICON[categoryOf(item.ext)]}
              size={18}
              color={colors.accent}
            />
          </View>
          <View style={styles.info}>
            <Text
              style={[styles.name, { color: colors.foreground }]}
              numberOfLines={1}
            >
              {item.name}
            </Text>
            <Text
              style={[styles.path, { color: colors.mutedForeground }]}
              numberOfLines={1}
            >
              {item.path}
            </Text>
          </View>
          <Text style={[styles.size, { color: colors.foreground }]}>
            {formatSize(item.size)}
          </Text>
        </Pressable>
      )}
    />
  );
}

const styles = StyleSheet.create({
  listContent: {
    paddingBottom: 24,
  },
  countRow: {
    flexDirection: "row",
    alignItems: "center",
    gap: 8,
    paddingVertical: 10,
  },
  countLabel: {
    fontFamily: "Inter_500Medium",
    fontSize: 12,
    marginRight: 2,
  },
  countChip: {
    paddingHorizontal: 14,
    paddingVertical: 7,
    borderRadius: 999,
  },
  countText: {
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
  rank: {
    fontFamily: "Inter_600SemiBold",
    fontSize: 12,
    width: 22,
    textAlign: "center",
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
  path: {
    fontFamily: "Inter_400Regular",
    fontSize: 11,
    marginTop: 2,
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
