import { Feather } from "@expo/vector-icons";
import React from "react";
import { Pressable, ScrollView, StyleSheet, Text, View } from "react-native";

import { useColors } from "@/hooks/useColors";
import type { TreeNode } from "@/lib/types";

interface Props {
  stack: TreeNode[];
  onCrumb: (index: number) => void;
}

export function Breadcrumb({ stack, onCrumb }: Props) {
  const colors = useColors();
  if (stack.length <= 1) {
    return (
      <View style={styles.row}>
        <Feather name="home" size={14} color={colors.mutedForeground} />
        <Text
          style={[styles.crumbActive, { color: colors.foreground }]}
          numberOfLines={1}
        >
          {stack[0]?.name ?? ""}
        </Text>
      </View>
    );
  }

  return (
    <ScrollView
      horizontal
      showsHorizontalScrollIndicator={false}
      contentContainerStyle={styles.row}
      keyboardShouldPersistTaps="handled"
    >
      {stack.map((node, i) => {
        const isLast = i === stack.length - 1;
        return (
          <View key={`${node.uri}-${i}`} style={styles.item}>
            {i > 0 && (
              <Feather
                name="chevron-right"
                size={14}
                color={colors.mutedForeground}
                style={styles.sep}
              />
            )}
            <Pressable
              disabled={isLast}
              onPress={() => onCrumb(i)}
              hitSlop={6}
            >
              <Text
                style={[
                  isLast ? styles.crumbActive : styles.crumb,
                  { color: isLast ? colors.foreground : colors.primary },
                ]}
                numberOfLines={1}
              >
                {i === 0 ? node.name : node.name}
              </Text>
            </Pressable>
          </View>
        );
      })}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  row: {
    flexDirection: "row",
    alignItems: "center",
    gap: 2,
    paddingVertical: 2,
  },
  item: {
    flexDirection: "row",
    alignItems: "center",
  },
  sep: {
    marginHorizontal: 2,
  },
  crumb: {
    fontFamily: "Inter_500Medium",
    fontSize: 13,
    maxWidth: 160,
  },
  crumbActive: {
    fontFamily: "Inter_600SemiBold",
    fontSize: 13,
    maxWidth: 200,
  },
});
