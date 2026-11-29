import React, { useState } from "react";
import { ActivityIndicator, Platform, Pressable, Text, View, type ViewProps } from "react-native";
import { requireNativeView, requireOptionalNativeModule } from "expo";
import { useColors } from "@/hooks/useColors";
import { IS_EXPO_GO } from "@/lib/env";

type Result = { pages?: number; page?: number; error?: string };
type PdfProps = ViewProps & { uri: string; page: number; onResult: (event: { nativeEvent: Result }) => void };
// Never resolve a custom native view in Expo Go or the web bundle.
const NativePdf = Platform.OS === "android" && !IS_EXPO_GO && requireOptionalNativeModule("LocalPdf")
  ? requireNativeView<PdfProps>("LocalPdf") : null;

export function PdfPreview({ uri }: { uri: string }) {
  const c = useColors();
  const [page, setPage] = useState(0);
  const [pages, setPages] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  if (!NativePdf || error) return (
    <View style={{ flex: 1, justifyContent: "center", padding: 24 }}>
      <Text style={{ color: c.warning, textAlign: "center" }}>{error ??
        "El visor PDF local requiere un APK actualizado de La Balanza. No está disponible en Expo Go ni en el navegador."}</Text>
    </View>
  );
  const changePage = (next: number) => { setLoading(true); setPage(next); };
  return (
    <View style={{ flex: 1, gap: 8 }}>
      <NativePdf uri={uri} page={page} style={{ flex: 1 }} onResult={({ nativeEvent }) => {
        if (nativeEvent.error) { setError(nativeEvent.error); setLoading(false); }
        else if (nativeEvent.page === page) { setPages(nativeEvent.pages ?? 0); setLoading(false); }
      }} />
      {loading && <ActivityIndicator color={c.primary} />}
      <View style={{ flexDirection: "row", justifyContent: "space-around", alignItems: "center" }}>
        <Pressable accessibilityLabel="Página anterior" disabled={loading || page === 0}
          onPress={() => changePage(page - 1)} style={{ padding: 14, opacity: loading || page === 0 ? 0.4 : 1 }}>
          <Text style={{ color: c.primary }}>Anterior</Text>
        </Pressable>
        <Text accessibilityLiveRegion="polite" style={{ color: c.foreground }}>{pages ? `${page + 1} / ${pages}` : "Cargando PDF…"}</Text>
        <Pressable accessibilityLabel="Página siguiente" disabled={loading || page + 1 >= pages}
          onPress={() => changePage(page + 1)} style={{ padding: 14, opacity: loading || page + 1 >= pages ? 0.4 : 1 }}>
          <Text style={{ color: c.primary }}>Siguiente</Text>
        </Pressable>
      </View>
    </View>
  );
}
