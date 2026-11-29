import React, { useEffect, useState } from "react";
import { ActivityIndicator, Modal, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { Image } from "expo-image";
import { Feather } from "@expo/vector-icons";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { useColors } from "@/hooks/useColors";
import { formatSize } from "@/lib/format";
import { readEditableText, type ManagedEntry } from "@/lib/fileManager";
import { MediaPreview } from "./MediaPreview";
import { mediaKind } from "@/lib/previewPolicy";

export function FilePreview({ file, busy, onClose, onOpen, onShare }: {
  file: ManagedEntry | null;
  busy: boolean;
  onClose: () => void;
  onOpen: () => void;
  onShare: () => void;
}) {
  const c = useColors();
  const insets = useSafeAreaInsets();
  const [text, setText] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const image = !!file && /\.(png|jpe?g|gif|webp|heic|heif|bmp|svg)$/i.test(file.name);
  const readable = !!file && /\.(txt|md|csv|json|xml|html|css|js|ts|yaml|yml|log|ini)$/i.test(file.name);
  const media = file ? mediaKind(file.name) : null;
  useEffect(() => {
    let active = true;
    setText(null);
    setError(null);
    if (file && readable) {
      readEditableText(file.uri).then((value) => { if (active) setText(value); })
        .catch((e) => { if (active) setError(e instanceof Error ? e.message : "No se pudo leer el texto."); });
    }
    return () => { active = false; };
  }, [file, readable]);
  return (
    <Modal visible={!!file} animationType="slide" onRequestClose={() => { if (!busy) onClose(); }}>
      <View style={[styles.page, { backgroundColor: c.background, paddingTop: insets.top + 12, paddingBottom: insets.bottom + 12 }]}>
        <View style={styles.header}>
          <Pressable accessibilityLabel="Cerrar vista previa" disabled={busy} onPress={onClose} style={styles.button}>
            <Feather name="arrow-left" size={24} color={c.foreground} />
          </Pressable>
          <View style={styles.grow}>
            <Text numberOfLines={2} style={[styles.title, { color: c.foreground }]}>{file?.name}</Text>
            <Text style={{ color: c.mutedForeground }}>{formatSize(file?.size ?? 0)} · Vista previa</Text>
          </View>
        </View>
        <Text numberOfLines={3} selectable style={[styles.path, { color: c.mutedForeground }]}>{file ? decodeURIComponent(file.uri).replace("file://", "") : ""}</Text>
        {error ? (
          <View style={styles.center}><Text style={[styles.message, { color: c.warning }]}>{error}</Text></View>
        ) : media && file ? (
          <MediaPreview key={file.uri} uri={file.uri} kind={media} />
        ) : image && file ? (
          <Image source={{ uri: file.uri }} style={styles.grow} contentFit="contain"
            accessibilityLabel={`Vista previa de ${file.name}`} onError={() => setError("No se pudo visualizar esta imagen. Prueba a abrirla con otra aplicación.")} />
        ) : readable ? (
          text === null ? <ActivityIndicator color={c.primary} style={styles.grow} /> :
            <ScrollView style={styles.grow} contentContainerStyle={styles.textContent}>
              <Text selectable style={[styles.text, { color: c.foreground }]}>{text || "(Archivo vacío)"}</Text>
            </ScrollView>
        ) : (
          <View style={styles.center}>
            <Feather name="file" size={44} color={c.primary} />
            <Text style={[styles.message, { color: c.foreground }]}>Este formato no tiene vista previa integrada.</Text>
            <Text style={[styles.message, { color: c.mutedForeground }]}>
              Puedes probar con una aplicación compatible, sin mover el original. Los formatos de dibujo propietarios no tienen compatibilidad verificada.
            </Text>
          </View>
        )}
        <View style={styles.actions}>
          <Pressable disabled={busy} onPress={onOpen} style={[styles.action, { backgroundColor: c.secondary, borderRadius: c.radius }]}>
            <Feather name="external-link" size={18} color={c.foreground} />
            <Text style={{ color: c.foreground }}>Abrir con otra app</Text>
          </Pressable>
          <Pressable disabled={busy} onPress={onShare} style={[styles.action, { backgroundColor: c.secondary, borderRadius: c.radius }]}>
            <Feather name="share" size={18} color={c.foreground} />
            <Text style={{ color: c.foreground }}>Compartir</Text>
          </Pressable>
        </View>
        {busy && <ActivityIndicator color={c.primary} />}
      </View>
    </Modal>
  );
}

const styles = StyleSheet.create({
  page: { flex: 1, gap: 12 },
  grow: { flex: 1 },
  header: { flexDirection: "row", alignItems: "center", gap: 8, paddingHorizontal: 12 },
  button: { minWidth: 44, minHeight: 48, alignItems: "center", justifyContent: "center" },
  title: { fontSize: 18, fontFamily: "Inter_600SemiBold" },
  path: { paddingHorizontal: 20, fontSize: 12 },
  center: { flex: 1, alignItems: "center", justifyContent: "center", gap: 16, padding: 24 },
  message: { textAlign: "center", lineHeight: 22, fontSize: 15 },
  textContent: { padding: 20 },
  text: { fontFamily: "monospace", fontSize: 14, lineHeight: 21 },
  actions: { flexDirection: "row", flexWrap: "wrap", gap: 10, paddingHorizontal: 16 },
  action: { minHeight: 48, paddingHorizontal: 14, flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center" },
});
