import { Feather } from "@expo/vector-icons";
import * as Haptics from "expo-haptics";
import React, { useState } from "react";
import {
  ActivityIndicator,
  Alert,
  Modal,
  Platform,
  Pressable,
  StyleSheet,
  Text,
  View,
} from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useColors } from "@/hooks/useColors";
import { deleteFile, openFile, shareFile } from "@/lib/fileActions";
import { formatSize } from "@/lib/format";
import type { FileEntry } from "@/lib/types";

interface Props {
  file: FileEntry | null;
  onClose: () => void;
  onDeleted: (uri: string) => void;
}

type Busy = "open" | "share" | "delete" | null;

export function FileActionsSheet({ file, onClose, onDeleted }: Props) {
  const colors = useColors();
  const insets = useSafeAreaInsets();
  const [busy, setBusy] = useState<Busy>(null);

  const handleOpen = async () => {
    if (!file) return;
    setBusy("open");
    try {
      await openFile(file);
    } catch (e) {
      Alert.alert("No se pudo abrir", messageOf(e));
    } finally {
      setBusy(null);
    }
  };

  const handleShare = async () => {
    if (!file) return;
    setBusy("share");
    try {
      await shareFile(file);
    } catch (e) {
      Alert.alert("No se pudo compartir", messageOf(e));
    } finally {
      setBusy(null);
    }
  };

  const handleDelete = () => {
    if (!file) return;
    Alert.alert(
      "Eliminar archivo",
      `¿Seguro que quieres eliminar “${file.name}”? Esta acción no se puede deshacer.`,
      [
        { text: "Cancelar", style: "cancel" },
        {
          text: "Eliminar",
          style: "destructive",
          onPress: async () => {
            setBusy("delete");
            try {
              await deleteFile(file);
              if (Platform.OS !== "web") {
                Haptics.notificationAsync(
                  Haptics.NotificationFeedbackType.Success,
                ).catch(() => {});
              }
              onDeleted(file.uri);
              onClose();
            } catch (e) {
              Alert.alert("No se pudo eliminar", messageOf(e));
            } finally {
              setBusy(null);
            }
          },
        },
      ],
    );
  };

  return (
    <Modal
      visible={!!file}
      transparent
      animationType="slide"
      onRequestClose={onClose}
    >
      <Pressable
        style={styles.backdrop}
        onPress={busy ? undefined : onClose}
      >
        <Pressable
          style={[
            styles.sheet,
            {
              backgroundColor: colors.background,
              borderTopLeftRadius: colors.radius + 6,
              borderTopRightRadius: colors.radius + 6,
              paddingBottom: insets.bottom + 16,
            },
          ]}
          onPress={(e) => e.stopPropagation()}
        >
          <View style={[styles.grabber, { backgroundColor: colors.border }]} />

          {file && (
            <>
              <Text
                style={[styles.name, { color: colors.foreground }]}
                numberOfLines={2}
              >
                {file.name}
              </Text>
              <Text style={[styles.meta, { color: colors.mutedForeground }]}>
                {formatSize(file.size)} · {file.ext.toUpperCase()}
              </Text>

              <View style={styles.actions}>
                <ActionButton
                  icon="external-link"
                  label="Abrir"
                  onPress={handleOpen}
                  loading={busy === "open"}
                  disabled={busy !== null}
                  colors={colors}
                />
                <ActionButton
                  icon="share-2"
                  label="Compartir"
                  onPress={handleShare}
                  loading={busy === "share"}
                  disabled={busy !== null}
                  colors={colors}
                />
                <ActionButton
                  icon="trash-2"
                  label="Eliminar"
                  onPress={handleDelete}
                  loading={busy === "delete"}
                  disabled={busy !== null}
                  destructive
                  colors={colors}
                />
              </View>

              <Pressable
                onPress={busy ? undefined : onClose}
                style={[styles.cancel, { backgroundColor: colors.secondary }]}
              >
                <Text style={[styles.cancelText, { color: colors.foreground }]}>
                  Cancelar
                </Text>
              </Pressable>
            </>
          )}
        </Pressable>
      </Pressable>
    </Modal>
  );
}

function ActionButton({
  icon,
  label,
  onPress,
  loading,
  disabled,
  destructive,
  colors,
}: {
  icon: keyof typeof Feather.glyphMap;
  label: string;
  onPress: () => void;
  loading: boolean;
  disabled: boolean;
  destructive?: boolean;
  colors: ReturnType<typeof useColors>;
}) {
  const tint = destructive ? colors.destructive : colors.primary;
  return (
    <Pressable
      onPress={onPress}
      disabled={disabled}
      style={[
        styles.action,
        {
          backgroundColor: colors.card,
          borderColor: colors.border,
          borderRadius: colors.radius,
          opacity: disabled && !loading ? 0.5 : 1,
        },
      ]}
    >
      {loading ? (
        <ActivityIndicator color={tint} />
      ) : (
        <Feather name={icon} size={22} color={tint} />
      )}
      <Text style={[styles.actionLabel, { color: colors.foreground }]}>
        {label}
      </Text>
    </Pressable>
  );
}

function messageOf(e: unknown): string {
  if (e instanceof Error && e.message) return e.message;
  return "Inténtalo de nuevo.";
}

const styles = StyleSheet.create({
  backdrop: {
    flex: 1,
    backgroundColor: "rgba(0,0,0,0.45)",
    justifyContent: "flex-end",
  },
  sheet: {
    paddingHorizontal: 18,
    paddingTop: 10,
  },
  grabber: {
    alignSelf: "center",
    width: 40,
    height: 4,
    borderRadius: 999,
    marginBottom: 14,
  },
  name: {
    fontFamily: "Inter_700Bold",
    fontSize: 17,
  },
  meta: {
    fontFamily: "Inter_400Regular",
    fontSize: 13,
    marginTop: 3,
  },
  actions: {
    flexDirection: "row",
    gap: 10,
    marginTop: 18,
  },
  action: {
    flex: 1,
    alignItems: "center",
    justifyContent: "center",
    gap: 8,
    paddingVertical: 18,
    borderWidth: 1,
  },
  actionLabel: {
    fontFamily: "Inter_600SemiBold",
    fontSize: 13,
  },
  cancel: {
    marginTop: 12,
    alignItems: "center",
    paddingVertical: 14,
    borderRadius: 14,
  },
  cancelText: {
    fontFamily: "Inter_600SemiBold",
    fontSize: 15,
  },
});
