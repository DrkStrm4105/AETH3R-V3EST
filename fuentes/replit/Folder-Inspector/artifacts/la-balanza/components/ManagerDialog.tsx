import React from "react";
import { Modal, Pressable, StyleSheet, Text, TextInput, View } from "react-native";
import { KeyboardAvoidingView } from "react-native-keyboard-controller";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { useColors } from "@/hooks/useColors";

export interface ManagerDraft {
  kind: "mkdir" | "rename" | "text";
  uri?: string;
  value: string;
  original?: string;
}

export function ManagerDialog({ draft, busy, onChange, onCancel, onSave }: {
  draft: ManagerDraft | null;
  busy: boolean;
  onChange: (value: string) => void;
  onCancel: () => void;
  onSave: () => void;
}) {
  const c = useColors();
  const insets = useSafeAreaInsets();
  const editing = draft?.kind === "text";
  return (
    <Modal visible={!!draft} animationType="slide" onRequestClose={onCancel}>
      <KeyboardAvoidingView behavior="padding" style={[
        styles.page, { backgroundColor: c.background, paddingTop: insets.top + 20, paddingBottom: insets.bottom + 20 },
      ]}>
        <Text style={[styles.title, { color: c.foreground }]}>
          {editing ? "Editar texto" : draft?.kind === "mkdir" ? "Crear carpeta" : "Cambiar nombre"}
        </Text>
        <Text style={{ color: c.mutedForeground }}>
          {editing
            ? "Texto UTF-8 · máximo 256 KB. Al guardar se conserva el original en un archivo .bak en la misma carpeta."
            : "No se sustituirá ningún archivo o carpeta existente."}
        </Text>
        <TextInput
          accessibilityLabel={editing ? "Contenido del archivo" : "Nombre"}
          autoFocus
          editable={!busy}
          value={draft?.value ?? ""}
          onChangeText={onChange}
          multiline={editing}
          textAlignVertical="top"
          autoCapitalize="none"
          autoCorrect={false}
          selectionColor={c.primary}
          style={[
            styles.input,
            { color: c.foreground, borderColor: c.border, borderRadius: c.radius },
            editing && styles.editor,
          ]}
        />
        <View style={styles.actions}>
          <Pressable disabled={busy} onPress={onCancel} style={[styles.button, { backgroundColor: c.secondary }]}>
            <Text style={{ color: c.foreground }}>Cancelar</Text>
          </Pressable>
          <Pressable disabled={busy} onPress={onSave} style={[styles.button, { backgroundColor: c.primary, opacity: busy ? 0.5 : 1 }]}>
            <Text style={{ color: c.primaryForeground }}>{busy ? "Guardando…" : "Guardar"}</Text>
          </Pressable>
        </View>
      </KeyboardAvoidingView>
    </Modal>
  );
}

const styles = StyleSheet.create({
  page: { flex: 1, paddingHorizontal: 20, gap: 16 },
  title: { fontSize: 22, fontFamily: "Inter_700Bold" },
  input: { borderWidth: 1, padding: 14, minHeight: 52, fontSize: 16 },
  editor: { flex: 1, fontFamily: "monospace" },
  actions: { flexDirection: "row", gap: 12 },
  button: { flex: 1, minHeight: 48, alignItems: "center", justifyContent: "center", borderRadius: 12 },
});
