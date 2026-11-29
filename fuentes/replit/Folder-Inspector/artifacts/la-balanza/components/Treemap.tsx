import React, { useMemo, useState } from "react";
import {
  LayoutChangeEvent,
  Pressable,
  StyleSheet,
  Text,
  View,
} from "react-native";

import { useColors } from "@/hooks/useColors";
import { extOf, formatSize } from "@/lib/format";
import { squarify } from "@/lib/treemapLayout";
import type { FileEntry, TreeNode } from "@/lib/types";

interface Props {
  node: TreeNode;
  onEnterFolder: (node: TreeNode) => void;
  onSelectFile: (file: FileEntry) => void;
}

const MAX_CELLS = 60;
const GAP = 2;

const FOLDER_COLORS = [
  "#4f46e5",
  "#6366f1",
  "#7c3aed",
  "#0d9488",
  "#0891b2",
  "#2563eb",
  "#9333ea",
];
const FILE_COLORS = [
  "#f59e0b",
  "#10b981",
  "#ef4444",
  "#3b82f6",
  "#ec4899",
  "#8b5cf6",
  "#14b8a6",
  "#f97316",
  "#84cc16",
  "#06b6d4",
];

function hashString(s: string): number {
  let h = 0;
  for (let i = 0; i < s.length; i++) {
    h = (h * 31 + s.charCodeAt(i)) | 0;
  }
  return Math.abs(h);
}

type Cell =
  | { kind: "node"; node: TreeNode }
  | { kind: "other"; count: number; size: number };

export function Treemap({ node, onEnterFolder, onSelectFile }: Props) {
  const colors = useColors();
  const [size, setSize] = useState({ w: 0, h: 0 });

  const onLayout = (e: LayoutChangeEvent) => {
    const { width, height } = e.nativeEvent.layout;
    setSize({ w: width, h: height });
  };

  const rects = useMemo(() => {
    const kids = (node.children ?? []).filter((c) => c.size > 0);
    if (kids.length === 0 || size.w <= 0 || size.h <= 0) return [];

    let cells: Cell[];
    if (kids.length > MAX_CELLS) {
      const head = kids.slice(0, MAX_CELLS - 1);
      const tail = kids.slice(MAX_CELLS - 1);
      const otherSize = tail.reduce((s, k) => s + k.size, 0);
      cells = [
        ...head.map((n) => ({ kind: "node" as const, node: n })),
        { kind: "other" as const, count: tail.length, size: otherSize },
      ];
    } else {
      cells = kids.map((n) => ({ kind: "node" as const, node: n }));
    }

    return squarify(
      cells.map((c) => ({ item: c, value: c.kind === "node" ? c.node.size : c.size })),
      0,
      0,
      size.w,
      size.h,
    );
  }, [node, size]);

  if (rects.length === 0) {
    return (
      <View style={styles.container} onLayout={onLayout}>
        <View style={styles.empty}>
          <Text style={[styles.emptyText, { color: colors.mutedForeground }]}>
            Esta carpeta no contiene archivos con peso.
          </Text>
        </View>
      </View>
    );
  }

  return (
    <View style={styles.container} onLayout={onLayout}>
      {rects.map((rect, idx) => {
        const cell = rect.item;
        const w = Math.max(0, rect.w - GAP);
        const h = Math.max(0, rect.h - GAP);
        const showLabel = w >= 56 && h >= 30;

        if (cell.kind === "other") {
          return (
            <View
              key={`other-${idx}`}
              style={[
                styles.cell,
                {
                  left: rect.x,
                  top: rect.y,
                  width: w,
                  height: h,
                  backgroundColor: colors.muted,
                  borderColor: colors.background,
                },
              ]}
            >
              {showLabel && (
                <Text
                  style={[styles.cellName, { color: colors.mutedForeground }]}
                  numberOfLines={2}
                >
                  {`+${cell.count} elementos`}
                </Text>
              )}
            </View>
          );
        }

        const n = cell.node;
        const color = n.isDirectory
          ? FOLDER_COLORS[hashString(n.name) % FOLDER_COLORS.length]
          : FILE_COLORS[hashString(extOf(n.name)) % FILE_COLORS.length];

        return (
          <Pressable
            key={n.uri}
            onPress={() => {
              if (n.isDirectory) {
                onEnterFolder(n);
              } else {
                onSelectFile({
                  name: n.name,
                  uri: n.uri,
                  size: n.size,
                  ext: extOf(n.name),
                  path: node.name,
                  modificationTime: n.modificationTime,
                });
              }
            }}
            style={[
              styles.cell,
              {
                left: rect.x,
                top: rect.y,
                width: w,
                height: h,
                backgroundColor: color,
                borderColor: colors.background,
              },
            ]}
          >
            {showLabel && (
              <>
                <Text style={styles.cellName} numberOfLines={2}>
                  {n.name}
                </Text>
                <Text style={styles.cellSize} numberOfLines={1}>
                  {formatSize(n.size)}
                </Text>
              </>
            )}
          </Pressable>
        );
      })}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    position: "relative",
  },
  empty: {
    flex: 1,
    alignItems: "center",
    justifyContent: "center",
    padding: 24,
  },
  emptyText: {
    fontFamily: "Inter_400Regular",
    fontSize: 14,
    textAlign: "center",
  },
  cell: {
    position: "absolute",
    borderWidth: GAP,
    borderRadius: 4,
    padding: 5,
    overflow: "hidden",
  },
  cellName: {
    color: "#ffffff",
    fontFamily: "Inter_600SemiBold",
    fontSize: 11,
  },
  cellSize: {
    color: "rgba(255,255,255,0.85)",
    fontFamily: "Inter_400Regular",
    fontSize: 10,
    marginTop: 1,
  },
});
