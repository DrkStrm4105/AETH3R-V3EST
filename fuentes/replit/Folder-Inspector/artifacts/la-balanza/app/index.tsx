import { Feather, MaterialCommunityIcons } from "@expo/vector-icons";
import React, { useState } from "react";
import { router } from "expo-router";
import {
  Alert,
  Platform,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  View,
} from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { Breadcrumb } from "@/components/Breadcrumb";
import { FileActionsSheet } from "@/components/FileActionsSheet";
import { FileList } from "@/components/FileList";
import { FileTypes } from "@/components/FileTypes";
import { ScanProgress } from "@/components/ScanProgress";
import { SegmentedControl, SegmentOption } from "@/components/SegmentedControl";
import { Summary } from "@/components/Summary";
import { StorageCharts } from "@/components/StorageCharts";
import { TopFiles } from "@/components/TopFiles";
import { Treemap } from "@/components/Treemap";
import { useScan } from "@/context/ScanContext";
import { useSettings } from "@/context/SettingsContext";
import { useColors } from "@/hooks/useColors";
import { exportAndShare } from "@/lib/exporter";
import { IS_EXPO_GO } from "@/lib/env";
import { openAllFilesAccessSettings } from "@/lib/permissions";
import type { FileEntry } from "@/lib/types";

type ViewKey = "treemap" | "list" | "types" | "top" | "charts";

const VIEW_OPTIONS: SegmentOption<ViewKey>[] = [
  { key: "treemap", label: "Treemap", icon: "grid" },
  { key: "list", label: "Lista", icon: "list" },
  { key: "types", label: "Tipos", icon: "pie-chart" },
  { key: "top", label: "Top", icon: "trending-up" },
  { key: "charts", label: "Gráficos", icon: "bar-chart-2" },
];

export default function Home() {
  const colors = useColors();
  const insets = useSafeAreaInsets();
  const isWeb = Platform.OS === "web";
  const topInset = isWeb ? 67 : insets.top;
  const bottomInset = isWeb ? 34 : insets.bottom;

  const { themeMode, setThemeMode, lastFolderUri } = useSettings();
  const {
    status,
    progress,
    result,
    error,
    pathStack,
    currentNode,
    needsRescan,
    permissionNeeded,
    startSAF,
    rescanLast,
    startFull,
    cancel,
    reset,
    enterFolder,
    goToIndex,
    removeFileFromResult,
  } = useScan();

  const [view, setView] = useState<ViewKey>("treemap");
  const [selectedFile, setSelectedFile] = useState<FileEntry | null>(null);

  const cycleTheme = () => {
    setThemeMode(
      themeMode === "system" ? "light" : themeMode === "light" ? "dark" : "system",
    );
  };
  const themeIcon =
    themeMode === "light" ? "sun" : themeMode === "dark" ? "moon" : "smartphone";

  const handleFull = () => {
    if (IS_EXPO_GO) {
      Alert.alert(
        "Requiere la app compilada",
        "El análisis de todo el almacenamiento necesita el permiso “Acceso a todos los archivos”, disponible solo en la app instalada (APK). En Expo Go usa “Elegir carpeta”.",
        [{ text: "Entendido" }],
      );
      return;
    }
    void startFull();
  };

  const handleExport = (format: "csv" | "json") => {
    if (!result) return;
    exportAndShare(result, format).catch((e) =>
      Alert.alert("No se pudo exportar", e?.message ?? "Inténtalo de nuevo."),
    );
  };

  if (isWeb) {
    return <WebNotice topInset={topInset} />;
  }

  return (
    <View style={[styles.root, { backgroundColor: colors.background }]}>
      {/* Header */}
      <View style={[styles.header, { paddingTop: topInset + 8 }]}>
        <View style={styles.brand}>
          <MaterialCommunityIcons
            name="scale-balance"
            size={26}
            color={colors.primary}
          />
          <View>
            <Text style={[styles.title, { color: colors.foreground }]}>
              La Balanza
            </Text>
            <Text style={[styles.subtitle, { color: colors.mutedForeground }]}>
              Analizador de almacenamiento
            </Text>
          </View>
        </View>
        <Pressable
          accessibilityLabel="Abrir explorador de archivos"
          onPress={() => router.push("/explorer")}
          hitSlop={10}
          style={[styles.iconBtn, { backgroundColor: colors.secondary }]}
        >
          <Feather name="folder" size={18} color={colors.foreground} />
        </Pressable>
        <Pressable
          onPress={cycleTheme}
          hitSlop={10}
          style={[styles.iconBtn, { backgroundColor: colors.secondary }]}
        >
          <Feather name={themeIcon} size={18} color={colors.foreground} />
        </Pressable>
      </View>

      {/* Body */}
      <View style={styles.body}>
        {status === "scanning" ? (
          <ScanProgress progress={progress} onCancel={cancel} />
        ) : status === "error" ? (
          <ErrorView
            message={error}
            permissionNeeded={permissionNeeded}
            onOpenSettings={() => {
              void openAllFilesAccessSettings();
            }}
            onRetryFull={startFull}
            onBack={reset}
          />
        ) : result ? (
          <View style={styles.results}>
            <ScrollView
              style={styles.resultsHead}
              contentContainerStyle={styles.resultsHeadContent}
              showsVerticalScrollIndicator={false}
            >
              <Summary result={result} />

              <View style={styles.actionRow}>
                <SmallButton
                  icon="folder-plus"
                  label="Elegir carpeta"
                  onPress={startSAF}
                  colors={colors}
                />
                <SmallButton
                  icon="file-text"
                  label="CSV"
                  onPress={() => handleExport("csv")}
                  colors={colors}
                />
                <SmallButton
                  icon="code"
                  label="JSON"
                  onPress={() => handleExport("json")}
                  colors={colors}
                />
              </View>

              {needsRescan && (
                <View
                  style={[
                    styles.staleBanner,
                    {
                      backgroundColor: colors.secondary,
                      borderRadius: colors.radius,
                    },
                  ]}
                >
                  <Feather name="alert-triangle" size={15} color={colors.warning} />
                  <Text
                    style={[styles.staleText, { color: colors.foreground }]}
                  >
                    Hay cambios en los archivos. Vuelve a analizar para actualizar los
                    totales.
                  </Text>
                </View>
              )}

              {needsRescan && (
                <SmallButton
                  icon="refresh-cw"
                  label="Actualizar análisis"
                  onPress={result.method === "full" ? startFull : rescanLast}
                  colors={colors}
                />
              )}

              <View style={styles.segmentWrap}>
                <SegmentedControl
                  value={view}
                  options={VIEW_OPTIONS}
                  onChange={setView}
                />
              </View>

              {view !== "top" && (
                <View style={styles.breadcrumbWrap}>
                  <Breadcrumb stack={pathStack} onCrumb={goToIndex} />
                </View>
              )}
            </ScrollView>

            <View style={styles.viewArea}>
              {view === "treemap" && currentNode && (
                <Treemap
                  node={currentNode}
                  onEnterFolder={enterFolder}
                  onSelectFile={setSelectedFile}
                />
              )}
              {view === "list" && currentNode && (
                <FileList
                  node={currentNode}
                  onEnterFolder={enterFolder}
                  onSelectFile={setSelectedFile}
                />
              )}
              {view === "types" && currentNode && (
                <FileTypes node={currentNode} />
              )}
              {view === "charts" && currentNode && (
                <StorageCharts node={currentNode} onEnterFolder={enterFolder} />
              )}
              {view === "top" && (
                <TopFiles
                  files={result.allFiles}
                  onSelectFile={setSelectedFile}
                />
              )}
            </View>
          </View>
        ) : (
          <EmptyHome
            onPickFolder={startSAF}
            onFullScan={handleFull}
            onRescan={lastFolderUri ? rescanLast : null}
            colors={colors}
          />
        )}
      </View>

      <View style={{ height: bottomInset }} />

      <FileActionsSheet
        file={selectedFile}
        onClose={() => setSelectedFile(null)}
        onDeleted={removeFileFromResult}
      />
    </View>
  );
}

function EmptyHome({
  onPickFolder,
  onFullScan,
  onRescan,
  colors,
}: {
  onPickFolder: () => void;
  onFullScan: () => void;
  onRescan: (() => void) | null;
  colors: ReturnType<typeof useColors>;
}) {
  return (
    <ScrollView
      contentContainerStyle={styles.empty}
      showsVerticalScrollIndicator={false}
    >
      <View
        style={[styles.heroIcon, { backgroundColor: colors.secondary }]}
      >
        <MaterialCommunityIcons
          name="scale-balance"
          size={48}
          color={colors.primary}
        />
      </View>
      <Text style={[styles.heroTitle, { color: colors.foreground }]}>
        Pesa tu almacenamiento
      </Text>
      <Text style={[styles.heroDesc, { color: colors.mutedForeground }]}>
        Analiza una carpeta y descubre qué ocupa más espacio: tamaño por carpeta,
        desglose por tipo de archivo y los archivos más pesados. Todo se calcula
        en tu dispositivo, sin conexión.
      </Text>

      <Pressable
        onPress={onPickFolder}
        style={[
          styles.primaryBtn,
          { backgroundColor: colors.primary, borderRadius: colors.radius },
        ]}
      >
        <Feather name="folder" size={18} color={colors.primaryForeground} />
        <Text style={[styles.primaryBtnText, { color: colors.primaryForeground }]}>
          Elegir carpeta
        </Text>
      </Pressable>

      <Pressable
        onPress={() => router.push("/explorer")}
        style={[
          styles.secondaryBtn,
          { borderColor: colors.border, borderRadius: colors.radius },
        ]}
      >
        <Feather name="folder" size={18} color={colors.foreground} />
        <Text style={[styles.secondaryBtnText, { color: colors.foreground }]}>
          Explorar y organizar archivos
        </Text>
      </Pressable>

      <Pressable
        onPress={onFullScan}
        style={[
          styles.secondaryBtn,
          { borderColor: colors.border, borderRadius: colors.radius },
        ]}
      >
        <MaterialCommunityIcons
          name="cellphone"
          size={18}
          color={colors.foreground}
        />
        <Text style={[styles.secondaryBtnText, { color: colors.foreground }]}>
          Analizar todo el almacenamiento
        </Text>
      </Pressable>

      {onRescan && (
        <Pressable onPress={onRescan} style={styles.linkBtn} hitSlop={8}>
          <Feather name="rotate-ccw" size={15} color={colors.primary} />
          <Text style={[styles.linkText, { color: colors.primary }]}>
            Volver a analizar la última carpeta
          </Text>
        </Pressable>
      )}
    </ScrollView>
  );
}

function ErrorView({
  message,
  permissionNeeded,
  onOpenSettings,
  onRetryFull,
  onBack,
}: {
  message: string | null;
  permissionNeeded: boolean;
  onOpenSettings: () => void;
  onRetryFull: () => void;
  onBack: () => void;
}) {
  const colors = useColors();
  return (
    <View style={styles.errorWrap}>
      <Feather
        name={permissionNeeded ? "lock" : "alert-circle"}
        size={44}
        color={permissionNeeded ? colors.warning : colors.destructive}
      />
      <Text style={[styles.errorTitle, { color: colors.foreground }]}>
        {permissionNeeded ? "Permiso necesario" : "No se pudo completar"}
      </Text>
      <Text style={[styles.errorMsg, { color: colors.mutedForeground }]}>
        {message ?? "Ocurrió un error inesperado."}
      </Text>

      {permissionNeeded ? (
        <>
          <Pressable
            onPress={onOpenSettings}
            style={[
              styles.primaryBtn,
              {
                backgroundColor: colors.primary,
                borderRadius: colors.radius,
                marginTop: 8,
              },
            ]}
          >
            <Feather name="settings" size={17} color={colors.primaryForeground} />
            <Text
              style={[styles.primaryBtnText, { color: colors.primaryForeground }]}
            >
              Abrir ajustes de permiso
            </Text>
          </Pressable>
          <Pressable
            onPress={onRetryFull}
            style={[
              styles.secondaryBtn,
              { borderColor: colors.border, borderRadius: colors.radius },
            ]}
          >
            <Feather name="refresh-cw" size={16} color={colors.foreground} />
            <Text style={[styles.secondaryBtnText, { color: colors.foreground }]}>
              Ya lo concedí, reintentar
            </Text>
          </Pressable>
          <Pressable onPress={onBack} style={styles.linkBtn} hitSlop={8}>
            <Text style={[styles.linkText, { color: colors.primary }]}>Volver</Text>
          </Pressable>
        </>
      ) : (
        <Pressable
          onPress={onBack}
          style={[
            styles.primaryBtn,
            {
              backgroundColor: colors.primary,
              borderRadius: colors.radius,
              marginTop: 8,
            },
          ]}
        >
          <Text style={[styles.primaryBtnText, { color: colors.primaryForeground }]}>
            Volver
          </Text>
        </Pressable>
      )}
    </View>
  );
}

function WebNotice({ topInset }: { topInset: number }) {
  const colors = useColors();
  return (
    <View
      style={[
        styles.root,
        styles.webRoot,
        { backgroundColor: colors.background, paddingTop: topInset },
      ]}
    >
      <View style={[styles.heroIcon, { backgroundColor: colors.secondary }]}>
        <MaterialCommunityIcons
          name="scale-balance"
          size={48}
          color={colors.primary}
        />
      </View>
      <Text style={[styles.heroTitle, { color: colors.foreground }]}>
        La Balanza
      </Text>
      <Text style={[styles.heroDesc, { color: colors.mutedForeground }]}>
        Esta es una app de Android: lee el almacenamiento del teléfono, algo que
        los navegadores no permiten. Ábrela en tu móvil con Expo Go (escaneando
        el código QR) o instala el APK para analizar todo el almacenamiento.
      </Text>
    </View>
  );
}

function SmallButton({
  icon,
  label,
  onPress,
  colors,
}: {
  icon: keyof typeof Feather.glyphMap;
  label: string;
  onPress: () => void;
  colors: ReturnType<typeof useColors>;
}) {
  return (
    <Pressable
      onPress={onPress}
      style={[
        styles.smallBtn,
        { backgroundColor: colors.secondary, borderRadius: colors.radius - 2 },
      ]}
    >
      <Feather name={icon} size={15} color={colors.foreground} />
      <Text style={[styles.smallBtnText, { color: colors.foreground }]}>
        {label}
      </Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  root: {
    flex: 1,
  },
  webRoot: {
    alignItems: "center",
    justifyContent: "center",
    padding: 28,
  },
  header: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    paddingHorizontal: 18,
    paddingBottom: 12,
  },
  brand: {
    flexDirection: "row",
    alignItems: "center",
    gap: 10,
  },
  title: {
    fontFamily: "Inter_700Bold",
    fontSize: 20,
    letterSpacing: -0.3,
  },
  subtitle: {
    fontFamily: "Inter_400Regular",
    fontSize: 12,
    marginTop: 1,
  },
  iconBtn: {
    width: 38,
    height: 38,
    borderRadius: 999,
    alignItems: "center",
    justifyContent: "center",
  },
  body: {
    flex: 1,
  },
  results: {
    flex: 1,
  },
  resultsHead: {
    flexGrow: 0,
  },
  resultsHeadContent: {
    paddingHorizontal: 18,
    gap: 12,
    paddingBottom: 4,
  },
  actionRow: {
    flexDirection: "row",
    gap: 8,
  },
  smallBtn: {
    flex: 1,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    gap: 6,
    paddingVertical: 10,
  },
  smallBtnText: {
    fontFamily: "Inter_600SemiBold",
    fontSize: 12,
  },
  staleBanner: {
    flexDirection: "row",
    alignItems: "center",
    gap: 8,
    padding: 12,
  },
  staleText: {
    flex: 1,
    fontFamily: "Inter_400Regular",
    fontSize: 12,
  },
  segmentWrap: {
    marginTop: 2,
  },
  breadcrumbWrap: {
    marginTop: 2,
  },
  viewArea: {
    flex: 1,
    paddingHorizontal: 18,
    paddingTop: 10,
  },
  empty: {
    flexGrow: 1,
    alignItems: "center",
    justifyContent: "center",
    paddingHorizontal: 28,
    paddingVertical: 32,
  },
  heroIcon: {
    width: 96,
    height: 96,
    borderRadius: 999,
    alignItems: "center",
    justifyContent: "center",
    marginBottom: 22,
  },
  heroTitle: {
    fontFamily: "Inter_700Bold",
    fontSize: 24,
    textAlign: "center",
  },
  heroDesc: {
    fontFamily: "Inter_400Regular",
    fontSize: 14,
    lineHeight: 21,
    textAlign: "center",
    marginTop: 10,
    marginBottom: 28,
  },
  primaryBtn: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    gap: 8,
    paddingVertical: 15,
    paddingHorizontal: 28,
    alignSelf: "stretch",
  },
  primaryBtnText: {
    fontFamily: "Inter_600SemiBold",
    fontSize: 15,
  },
  secondaryBtn: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    gap: 8,
    paddingVertical: 15,
    paddingHorizontal: 24,
    borderWidth: 1,
    alignSelf: "stretch",
    marginTop: 12,
  },
  secondaryBtnText: {
    fontFamily: "Inter_600SemiBold",
    fontSize: 15,
  },
  linkBtn: {
    flexDirection: "row",
    alignItems: "center",
    gap: 6,
    marginTop: 22,
  },
  linkText: {
    fontFamily: "Inter_600SemiBold",
    fontSize: 14,
  },
  errorWrap: {
    flex: 1,
    alignItems: "center",
    justifyContent: "center",
    paddingHorizontal: 32,
    gap: 10,
  },
  errorTitle: {
    fontFamily: "Inter_700Bold",
    fontSize: 19,
    marginTop: 6,
  },
  errorMsg: {
    fontFamily: "Inter_400Regular",
    fontSize: 14,
    lineHeight: 21,
    textAlign: "center",
    marginBottom: 8,
  },
});
