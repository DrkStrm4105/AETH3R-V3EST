import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { ActivityIndicator, Alert, BackHandler, FlatList, Platform, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { Feather } from "@expo/vector-icons";
import { router, Stack } from "expo-router";
import { KeyboardAvoidingView } from "react-native-keyboard-controller";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { ManagerDialog, type ManagerDraft } from "@/components/ManagerDialog";
import { FilePreview } from "@/components/FilePreview";
import { useScan } from "@/context/ScanContext";
import { useColors } from "@/hooks/useColors";
import { IS_EXPO_GO } from "@/lib/env";
import { openAllFilesAccessSettings } from "@/lib/permissions";
import { STORAGE_ROOT, fileManager, readEditableText, saveEditableText, type ManagedEntry } from "@/lib/fileManager";
import { openFile, shareFile } from "@/lib/fileActions";
import { extOf, formatSize } from "@/lib/format";

type Clipboard = { mode: "copy" | "move"; items: ManagedEntry[] };
type Sort = "name" | "size" | "type";
const message = (e: unknown) => e instanceof Error ? e.message : "No se pudo completar la operación.";

export default function Explorer() {
  const c = useColors();
  const insets = useSafeAreaInsets();
  const { markFilesChanged } = useScan();
  const available = Platform.OS === "android" && !IS_EXPO_GO;
  const [path, setPath] = useState([{ uri: STORAGE_ROOT, name: "Almacenamiento interno" }]);
  const directory = path[path.length - 1].uri;
  const [entries, setEntries] = useState<ManagedEntry[]>([]);
  const [selected, setSelected] = useState<string[]>([]);
  const [clipboard, setClipboard] = useState<Clipboard | null>(null);
  const [draft, setDraft] = useState<ManagerDraft | null>(null);
  const [preview, setPreview] = useState<ManagedEntry | null>(null);
  const [query, setQuery] = useState("");
  const [sort, setSort] = useState<Sort>("name");
  const [loading, setLoading] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [refresh, setRefresh] = useState(0);
  const lock = useRef(false);
  const disabled = busy || loading;
  const chosen = entries.filter((entry) => selected.includes(entry.uri));

  useEffect(() => {
    if (!available) return;
    let active = true;
    setLoading(true);
    setError(null);
    setEntries([]);
    setSelected([]);
    fileManager.list(directory).then((items) => {
      if (active) setEntries(items);
    }).catch((e) => {
      if (active) setError(message(e));
    }).finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [available, directory, refresh]);

  const back = useCallback(() => {
    if (lock.current) return;
    if (selected.length) { setSelected([]); return; }
    if (path.length > 1) {
      setPath((p) => p.slice(0, -1));
      setQuery("");
    } else if (router.canGoBack()) router.back();
    else router.replace("/");
  }, [path.length, selected.length]);

  useEffect(() => {
    if (Platform.OS !== "android") return;
    const sub = BackHandler.addEventListener("hardwareBackPress", () => { back(); return true; });
    return () => sub.remove();
  }, [back]);

  const filtered = useMemo(() => entries
    .filter((entry) => entry.name.toLocaleLowerCase().includes(query.toLocaleLowerCase()))
    .sort((a, b) => {
      if (a.isDirectory !== b.isDirectory) return a.isDirectory ? -1 : 1;
      if (sort === "size" && !a.isDirectory && a.size !== b.size) return b.size - a.size;
      if (sort === "type" && !a.isDirectory) {
        const compared = extOf(a.name).localeCompare(extOf(b.name));
        if (compared) return compared;
      }
      return a.name.localeCompare(b.name, "es", { numeric: true });
    }), [entries, query, sort]);

  async function perform(task: () => Promise<void>, changes = true): Promise<boolean> {
    if (lock.current) return false;
    lock.current = true;
    setBusy(true);
    try {
      await task();
      return true;
    } catch (e) {
      Alert.alert("No se pudo completar", message(e));
      return false;
    } finally {
      if (changes) {
        markFilesChanged();
        setRefresh((n) => n + 1);
      }
      lock.current = false;
      setBusy(false);
    }
  }

  function toggle(entry: ManagedEntry) {
    if (disabled) return;
    setSelected((list) => list.includes(entry.uri) ? list.filter((uri) => uri !== entry.uri) : [...list, entry.uri]);
  }

  function browse(entry: ManagedEntry) {
    if (disabled) return;
    if (selected.length) { toggle(entry); return; }
    if (entry.isDirectory) {
      setPath((p) => [...p, { uri: entry.uri, name: entry.name }]);
      setQuery("");
    } else {
      setPreview(entry);
    }
  }

  async function paste() {
    if (!clipboard || disabled) return;
    const pending = clipboard;
    await perform(async () => {
      const failures: string[] = [];
      const remaining: ManagedEntry[] = [];
      for (const item of pending.items) {
        try {
          await fileManager.transfer(item.uri, directory, item.name, pending.mode);
        } catch (e) {
          remaining.push(item);
          failures.push(`${item.name}: ${message(e)}`);
        }
      }
      setClipboard(remaining.length ? { ...pending, items: remaining } : null);
      if (failures.length) throw new Error(`No se completaron ${failures.length} elementos. Los demás sí se procesaron.\n\n${failures.join("\n")}`);
    });
  }

  function confirmDelete() {
    const items = [...chosen];
    if (!items.length || disabled) return;
    Alert.alert("¿Eliminar definitivamente?", [
      `${items.length} elemento(s): ${items.slice(0, 3).map((e) => e.name).join(", ")}${items.length > 3 ? "…" : ""}`,
      "Las carpetas se eliminan con todo su contenido. No hay papelera y esta acción no se puede deshacer.",
    ].join("\n\n"), [
      { text: "Cancelar", style: "cancel" },
      { text: "Eliminar definitivamente", style: "destructive", onPress: () => {
        void perform(async () => {
          const failures: string[] = [];
          for (const item of items) {
            try { await fileManager.remove(item.uri); }
            catch (e) { failures.push(`${item.name}: ${message(e)}`); }
          }
          setClipboard(null);
          if (failures.length) throw new Error(`No se borraron estos elementos:\n${failures.join("\n")}\nLos demás sí se eliminaron.`);
        });
      } },
    ]);
  }

  async function saveDraft() {
    if (!draft) return;
    const current = draft;
    const ok = await perform(async () => {
      if (current.kind === "mkdir") await fileManager.mkdir(directory, current.value);
      else if (current.kind === "rename" && current.uri) {
        await fileManager.transfer(current.uri, directory, current.value, "move");
        setClipboard(null);
      } else if (current.kind === "text" && current.uri) {
        const backup = await saveEditableText(current.uri, current.original ?? "", current.value);
        Alert.alert("Texto guardado", `Copia del original:\n${decodeURIComponent(backup)}`);
      }
    });
    if (ok) setDraft(null);
  }

  function closeDraft() {
    if (lock.current) return;
    if (draft?.kind === "text" && draft.value !== draft.original) {
      Alert.alert("¿Descartar los cambios?", "El archivo no se modificará.", [
        { text: "Seguir editando", style: "cancel" },
        { text: "Descartar", style: "destructive", onPress: () => setDraft(null) },
      ]);
    } else setDraft(null);
  }

  return (
    <KeyboardAvoidingView behavior="padding" style={[styles.page, {
      backgroundColor: c.background, paddingTop: insets.top + 12, paddingBottom: insets.bottom + 8,
    }]}>
      <Stack.Screen options={{ gestureEnabled: false }} />
      <View style={styles.header}>
        <Pressable disabled={busy} onPress={back} accessibilityLabel="Volver" style={styles.icon}>
          <Feather name="arrow-left" size={24} color={c.foreground} />
        </Pressable>
        <View style={styles.grow}>
          <Text style={[styles.title, { color: c.foreground }]}>Explorador</Text>
          <Text style={{ color: c.mutedForeground }}>La Balanza · archivos del dispositivo</Text>
        </View>
      </View>

      {!available ? (
        <View style={styles.notice}>
          <Feather name="shield" size={40} color={c.primary} />
          <Text style={[styles.title, { color: c.foreground }]}>Requiere la aplicación Android instalada</Text>
          <Text style={[styles.description, { color: c.mutedForeground }]}>
            Expo Go y el navegador no pueden conceder a La Balanza acceso ampliado.
            Instala su APK y activa «Acceso a todos los archivos» en los ajustes de Android.
          </Text>
          <Text style={[styles.description, { color: c.mutedForeground }]}>
            Podrás gestionar el almacenamiento compartido interno. Esto no da acceso root ni permite leer datos privados de otras apps.
          </Text>
          <Action label="Volver al analizador" icon="arrow-left" onPress={() => router.replace("/")} />
        </View>
      ) : (
        <View style={styles.grow}>
          <ScrollView horizontal style={styles.crumbs} showsHorizontalScrollIndicator={false}>
            {path.map((part, index) => (
              <Pressable key={part.uri} disabled={disabled} onPress={() => {
                setPath((p) => p.slice(0, index + 1)); setQuery("");
              }} style={styles.crumb}>
                <Text style={{ color: c.primary }}>{index ? "› " : ""}{part.name}</Text>
              </Pressable>
            ))}
          </ScrollView>
          <View style={styles.tools}>
            <TextInput
              accessibilityLabel="Buscar en esta carpeta"
              placeholder="Buscar en esta carpeta"
              placeholderTextColor={c.mutedForeground}
              value={query} onChangeText={setQuery}
              style={[styles.search, { borderColor: c.border, color: c.foreground, borderRadius: c.radius }]}
            />
            <ScrollView horizontal showsHorizontalScrollIndicator={false}>
              <View style={styles.row}>
                <Action label="Crear carpeta" icon="folder-plus" disabled={disabled || !!error} onPress={() => setDraft({ kind: "mkdir", value: "" })} />
                <Action label="Actualizar" icon="refresh-cw" disabled={disabled} onPress={() => setRefresh((n) => n + 1)} />
                <Action label={`Orden: ${{ name: "nombre", size: "tamaño", type: "tipo" }[sort]}`} icon="bar-chart-2" disabled={disabled}
                  onPress={() => setSort(sort === "name" ? "size" : sort === "size" ? "type" : "name")} />
                <Action label="Seleccionar todo" icon="check-square" disabled={disabled || !filtered.length} onPress={() => setSelected(filtered.map((e) => e.uri))} />
              </View>
            </ScrollView>
            {clipboard && (
              <View style={[styles.clipboard, { backgroundColor: c.secondary, borderRadius: c.radius }]}>
                <Text style={{ color: c.foreground }}>
                  {clipboard.mode === "copy" ? "Copiar" : "Mover"} {clipboard.items.length} elemento(s).
                  Navega al destino y pulsa «Pegar aquí». No se sobrescribe nada.
                </Text>
                <View style={styles.row}>
                  <Action label="Pegar aquí" icon="clipboard" disabled={disabled || !!error} onPress={() => {
                    if (clipboard.mode === "move") {
                      Alert.alert("¿Mover aquí?", `Destino: ${decodeURIComponent(directory)}\nLos originales dejarán de estar en su ubicación anterior.`, [
                        { text: "Cancelar", style: "cancel" }, { text: "Mover", onPress: () => { void paste(); } },
                      ]);
                    } else void paste();
                  }} />
                  <Action label="Cancelar" icon="x" disabled={disabled} onPress={() => setClipboard(null)} />
                </View>
              </View>
            )}
            {!!chosen.length && (
              <>
                <Text style={{ color: c.primary }}>{chosen.length} seleccionado(s)</Text>
                <ScrollView horizontal showsHorizontalScrollIndicator={false}>
                  <View style={styles.row}>
                    <Action label="Copiar" icon="copy" disabled={disabled} onPress={() => { setClipboard({ mode: "copy", items: chosen }); setSelected([]); }} />
                    <Action label="Mover" icon="scissors" disabled={disabled} onPress={() => { setClipboard({ mode: "move", items: chosen }); setSelected([]); }} />
                    {chosen.length === 1 && (
                      <Action label="Renombrar" icon="edit-2" disabled={disabled} onPress={() => setDraft({ kind: "rename", uri: chosen[0].uri, value: chosen[0].name })} />
                    )}
                    {chosen.length === 1 && !chosen[0].isDirectory && (
                      <>
                        <Action label="Vista previa" icon="eye" disabled={disabled} onPress={() => setPreview(chosen[0])} />
                        <Action label="Editar texto" icon="file-text" disabled={disabled} onPress={() => {
                          const file = chosen[0];
                          void perform(async () => {
                            const text = await readEditableText(file.uri);
                            setDraft({ kind: "text", uri: file.uri, value: text, original: text });
                          }, false);
                        }} />
                        <Action label="Compartir" icon="share" disabled={disabled} onPress={() => {
                          const file = chosen[0];
                          void perform(() => shareFile({ ...file, path: decodeURIComponent(directory), ext: extOf(file.name) }), false);
                        }} />
                      </>
                    )}
                    <Action label="Eliminar" icon="trash-2" disabled={disabled} onPress={confirmDelete} />
                    <Action label="Deseleccionar" icon="x" disabled={disabled} onPress={() => setSelected([])} />
                  </View>
                </ScrollView>
              </>
            )}
          </View>
          {busy && <View style={styles.row}><ActivityIndicator color={c.primary} /><Text style={{ color: c.foreground }}>Procesando… No cierres la aplicación.</Text></View>}
          {loading ? <ActivityIndicator style={styles.notice} color={c.primary} /> : error ? (
            <ScrollView contentContainerStyle={styles.notice}>
              <Feather name="lock" size={32} color={c.warning} />
              <Text style={[styles.description, { color: c.foreground }]}>{error}</Text>
              <Text style={[styles.description, { color: c.mutedForeground }]}>
                Si falta permiso, activa «Acceso a todos los archivos» y vuelve a intentar.
                Android/data y Android/obb siguen protegidas.
              </Text>
              <Action label="Abrir ajustes de permiso" icon="settings" disabled={busy} onPress={() => { void perform(openAllFilesAccessSettings, false); }} />
              <Action label="Reintentar" icon="refresh-cw" disabled={busy} onPress={() => setRefresh((n) => n + 1)} />
            </ScrollView>
          ) : (
            <FlatList
              data={filtered}
              keyExtractor={(item) => item.uri}
              keyboardShouldPersistTaps="handled"
              contentContainerStyle={styles.list}
              ListEmptyComponent={<Text style={[styles.description, { color: c.mutedForeground }]}>{query ? "No hay coincidencias en esta carpeta." : "Esta carpeta está vacía."}</Text>}
              renderItem={({ item }) => (
                <View style={[styles.fileRow, { borderBottomColor: c.border }]}>
                  <Pressable accessibilityRole="checkbox" accessibilityState={{ checked: selected.includes(item.uri) }}
                    accessibilityLabel={`Seleccionar ${item.name}`} disabled={disabled} onPress={() => toggle(item)} style={styles.icon}>
                    <Feather name={selected.includes(item.uri) ? "check-square" : "square"} size={22} color={c.primary} />
                  </Pressable>
                  <Pressable disabled={disabled} onPress={() => browse(item)} onLongPress={() => toggle(item)} style={styles.file}>
                    <Feather name={item.isDirectory ? "folder" : "file"} size={24} color={item.isDirectory ? c.primary : c.mutedForeground} />
                    <View style={styles.grow}>
                      <Text numberOfLines={2} style={[styles.fileName, { color: c.foreground }]}>{item.name}</Text>
                      <Text style={{ color: c.mutedForeground }}>
                        {item.isDirectory ? "Carpeta · tamaño disponible en el análisis" : `${formatSize(item.size)} · ${extOf(item.name)}`}
                      </Text>
                    </View>
                    {item.isDirectory && <Feather name="chevron-right" size={18} color={c.mutedForeground} />}
                  </Pressable>
                </View>
              )}
            />
          )}
        </View>
      )}
      <ManagerDialog draft={draft} busy={busy} onChange={(value) => setDraft((d) => d ? { ...d, value } : null)}
        onCancel={closeDraft} onSave={() => { void saveDraft(); }} />
      <FilePreview file={preview} busy={busy} onClose={() => setPreview(null)}
        onOpen={() => {
          if (preview) void perform(() => openFile({ ...preview, path: decodeURIComponent(directory), ext: extOf(preview.name) }), false);
        }}
        onShare={() => {
          if (preview) void perform(() => shareFile({ ...preview, path: decodeURIComponent(directory), ext: extOf(preview.name) }), false);
        }}
      />
    </KeyboardAvoidingView>
  );
}

function Action({ label, icon, disabled, onPress }: {
  label: string; icon: keyof typeof Feather.glyphMap; disabled?: boolean; onPress: () => void;
}) {
  const c = useColors();
  return (
    <Pressable accessibilityRole="button" disabled={disabled} onPress={onPress}
      style={[styles.action, { backgroundColor: c.secondary, borderRadius: c.radius, opacity: disabled ? 0.45 : 1 }]}>
      <Feather name={icon} size={16} color={c.foreground} />
      <Text style={{ color: c.foreground, fontFamily: "Inter_500Medium" }}>{label}</Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  page: { flex: 1 },
  grow: { flex: 1 },
  header: { flexDirection: "row", alignItems: "center", paddingHorizontal: 12, paddingBottom: 12, gap: 8 },
  title: { fontSize: 21, fontFamily: "Inter_700Bold" },
  icon: { minWidth: 44, minHeight: 48, justifyContent: "center", alignItems: "center" },
  notice: { flexGrow: 1, alignItems: "center", justifyContent: "center", padding: 24, gap: 18 },
  description: { fontSize: 15, lineHeight: 23, textAlign: "center" },
  crumbs: { flexGrow: 0, maxHeight: 48 },
  crumb: { paddingHorizontal: 12, paddingVertical: 14 },
  tools: { paddingHorizontal: 16, paddingBottom: 8, gap: 10 },
  search: { minHeight: 46, borderWidth: 1, paddingHorizontal: 12, fontSize: 15 },
  row: { flexDirection: "row", alignItems: "center", gap: 8 },
  clipboard: { padding: 12, gap: 10 },
  action: { flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 7, minHeight: 44, paddingHorizontal: 12 },
  list: { paddingHorizontal: 12, flexGrow: 1 },
  fileRow: { flexDirection: "row", alignItems: "center", borderBottomWidth: StyleSheet.hairlineWidth },
  file: { flex: 1, flexDirection: "row", alignItems: "center", gap: 12, paddingVertical: 14, paddingRight: 8, minHeight: 72 },
  fileName: { fontFamily: "Inter_500Medium", fontSize: 15, marginBottom: 4 },
});
