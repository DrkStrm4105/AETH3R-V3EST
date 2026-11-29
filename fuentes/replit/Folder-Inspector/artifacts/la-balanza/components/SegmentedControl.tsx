import { Feather } from "@expo/vector-icons";
import React from "react";
import { Pressable, ScrollView, StyleSheet, Text, View } from "react-native";

import { useColors } from "@/hooks/useColors";

export interface SegmentOption<T extends string> {
  key: T;
  label: string;
  icon: keyof typeof Feather.glyphMap;
}

interface Props<T extends string> {
  value: T;
  options: SegmentOption<T>[];
  onChange: (value: T) => void;
}

export function SegmentedControl<T extends string>({
  value,
  options,
  onChange,
}: Props<T>) {
  const colors = useColors();
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ flexGrow: 1 }}>
    <View
      style={[
        styles.container,
        { backgroundColor: colors.secondary, borderRadius: colors.radius, flex: 1 },
      ]}
    >
      {options.map((opt) => {
        const active = opt.key === value;
        return (
          <Pressable
            key={opt.key}
            onPress={() => onChange(opt.key)}
            style={[
              styles.segment,
              {
                borderRadius: colors.radius - 4,
                minWidth: options.length > 4 ? 88 : undefined,
                backgroundColor: active ? colors.background : "transparent",
              },
            ]}
            accessibilityRole="tab"
            accessibilityState={{ selected: active }}
          >
            <Feather
              name={opt.icon}
              size={15}
              color={active ? colors.primary : colors.mutedForeground}
            />
            <Text
              style={[
                styles.label,
                { color: active ? colors.foreground : colors.mutedForeground },
              ]}
              numberOfLines={1}
            >
              {opt.label}
            </Text>
          </Pressable>
        );
      })}
    </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flexDirection: "row",
    padding: 4,
    gap: 4,
  },
  segment: {
    flex: 1,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    gap: 6,
    paddingVertical: 9,
  },
  label: {
    fontFamily: "Inter_600SemiBold",
    fontSize: 13,
  },
});
