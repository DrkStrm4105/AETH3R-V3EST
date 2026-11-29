import React, { useEffect, useState } from "react";
import { ActivityIndicator, Text, View } from "react-native";
import * as FS from "expo-file-system/legacy";
import { safePath } from "@/lib/managerCore";
import { validateMediaInfo, type MediaKind } from "@/lib/previewPolicy";
import { useColors } from "@/hooks/useColors";
import { PdfPreview } from "./PdfPreview";
import { VideoPreview } from "./VideoPreview";

/** Check current metadata, not potentially stale explorer sizes. No file bytes enter JS. */
export function MediaPreview({ uri, kind }: { uri: string; kind: MediaKind }) {
  const c = useColors();
  const [ready, setReady] = useState(false);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    let active = true;
    async function check() {
      try {
        safePath(uri, true);
        const info = await FS.getInfoAsync(uri);
        validateMediaInfo(kind, info);
        if (active) setReady(true);
      } catch (e) {
        if (active) setError(e instanceof Error ? e.message : "No se pudo abrir el archivo local.");
      }
    }
    void check();
    return () => { active = false; };
  }, [uri, kind]);
  if (error) return <View style={{ flex: 1, justifyContent: "center", padding: 24 }}>
    <Text style={{ color: c.warning, textAlign: "center" }}>{error}</Text>
  </View>;
  if (!ready) return <ActivityIndicator color={c.primary} style={{ flex: 1 }} />;
  return kind === "pdf" ? <PdfPreview uri={uri} /> : <VideoPreview uri={uri} onError={setError} />;
}
