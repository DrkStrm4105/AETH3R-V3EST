import React, { useEffect, useState } from "react";
import { ActivityIndicator, AppState, Text, View } from "react-native";
import { useVideoPlayer, VideoView } from "expo-video";
import { useColors } from "@/hooks/useColors";

export function VideoPreview({ uri, onError }: { uri: string; onError: (message: string) => void }) {
  const c = useColors();
  const [loading, setLoading] = useState(true);
  // The hook releases the native player on unmount; never read video bytes into JS.
  const player = useVideoPlayer(null, (instance) => {
    instance.staysActiveInBackground = false;
    instance.bufferOptions = { preferredForwardBufferDuration: 5, maxBufferBytes: 16 * 1024 * 1024, prioritizeTimeOverSizeThreshold: false };
  });
  useEffect(() => {
    let active = true;
    const status = player.addListener("statusChange", ({ status }) => {
      if (!active) return;
      setLoading(status === "loading" || status === "idle");
      if (status === "error") onError("No se pudo reproducir el vídeo. Puede estar dañado o usar un códec no compatible con este dispositivo.");
    });
    const appState = AppState.addEventListener("change", (state) => {
      if (state !== "active") player.pause();
    });
    player.replaceAsync({ uri, useCaching: false }).catch(() => {
      if (active) { setLoading(false); onError("No se pudo abrir el vídeo local."); }
    });
    return () => { active = false; status.remove(); appState.remove(); };
  }, [player, uri, onError]);
  return (
    <View style={{ flex: 1, gap: 8 }}>
      <VideoView player={player} style={{ flex: 1 }} nativeControls contentFit="contain" allowsPictureInPicture={false} />
      {loading && <ActivityIndicator color={c.primary} />}
      <Text style={{ color: c.mutedForeground, textAlign: "center" }}>Reproducción local · La compatibilidad depende del códec.</Text>
    </View>
  );
}
