import * as Haptics from "expo-haptics";
import React, {
  createContext,
  useCallback,
  useContext,
  useMemo,
  useRef,
  useState,
} from "react";
import { Platform } from "react-native";

import { useSettings } from "@/context/SettingsContext";
import {
  CancelError,
  NoAccessError,
  PermissionDeniedError,
  scanFullStorage,
  scanWithSAF,
} from "@/lib/scanner";
import type { FileEntry, ScanProgress, ScanResult, TreeNode } from "@/lib/types";

type ScanStatus = "idle" | "scanning" | "done" | "error";

interface ScanContextValue {
  status: ScanStatus;
  progress: ScanProgress | null;
  result: ScanResult | null;
  error: string | null;
  pathStack: TreeNode[];
  currentNode: TreeNode | null;
  needsRescan: boolean;
  permissionNeeded: boolean;
  startSAF: () => void;
  rescanLast: () => void;
  startFull: () => void;
  cancel: () => void;
  reset: () => void;
  enterFolder: (node: TreeNode) => void;
  goToIndex: (index: number) => void;
  removeFileFromResult: (uri: string) => void;
  markFilesChanged: () => void;
}

const ScanContext = createContext<ScanContextValue | null>(null);

function mapError(e: unknown): string {
  if (e instanceof PermissionDeniedError) {
    return "Permiso denegado. Concede acceso a la carpeta para poder analizarla.";
  }
  if (e instanceof NoAccessError) {
    return "No se pudo leer el almacenamiento completo. Necesitas el permiso \u201cAcceso a todos los archivos\u201d en la app compilada (APK). Mientras tanto, usa \u201cElegir carpeta\u201d.";
  }
  if (e instanceof Error && e.message) return e.message;
  return "Ocurrió un error inesperado durante el análisis.";
}

function lightHaptic(): void {
  if (Platform.OS === "web") return;
  Haptics.selectionAsync().catch(() => {});
}

export function ScanProvider({ children }: { children: React.ReactNode }) {
  const { setLastFolderUri, lastFolderUri } = useSettings();
  const [status, setStatus] = useState<ScanStatus>("idle");
  const [progress, setProgress] = useState<ScanProgress | null>(null);
  const [result, setResult] = useState<ScanResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [pathStack, setPathStack] = useState<TreeNode[]>([]);
  const [needsRescan, setNeedsRescan] = useState(false);
  const [permissionNeeded, setPermissionNeeded] = useState(false);
  const cancelRef = useRef(false);
  const runningRef = useRef(false);

  const currentNode = pathStack.length ? pathStack[pathStack.length - 1] : null;

  const onProgress = useCallback((p: ScanProgress) => setProgress(p), []);

  const runSAF = useCallback(
    async (existing: string | null) => {
      if (Platform.OS === "web") {
        setError("El análisis solo está disponible en Android.");
        setStatus("error");
        return;
      }
      if (runningRef.current) return;
      runningRef.current = true;
      cancelRef.current = false;
      setError(null);
      setNeedsRescan(false);
      setStatus("scanning");
      setProgress({ folders: 0, files: 0, bytes: 0, currentPath: "" });
      lightHaptic();
      try {
        const { result: res, directoryUri } = await scanWithSAF(
          existing,
          onProgress,
          () => cancelRef.current,
        );
        if (cancelRef.current) {
          setStatus("idle");
          setProgress(null);
          return;
        }
        setLastFolderUri(directoryUri);
        setResult(res);
        setPathStack([res.root]);
        setStatus("done");
      } catch (e) {
        if (e instanceof CancelError) {
          setStatus("idle");
          setProgress(null);
        } else {
          setError(mapError(e));
          setStatus("error");
        }
      } finally {
        runningRef.current = false;
      }
    },
    [onProgress, setLastFolderUri],
  );

  const startSAF = useCallback(() => {
    void runSAF(null);
  }, [runSAF]);

  const rescanLast = useCallback(() => {
    void runSAF(lastFolderUri);
  }, [runSAF, lastFolderUri]);

  const startFull = useCallback(async () => {
    if (Platform.OS !== "android") {
      setError("El análisis completo solo está disponible en Android.");
      setStatus("error");
      return;
    }
    if (runningRef.current) return;
    runningRef.current = true;
    cancelRef.current = false;
    setError(null);
    setNeedsRescan(false);
    setPermissionNeeded(false);
    setStatus("scanning");
    setProgress({ folders: 0, files: 0, bytes: 0, currentPath: "" });
    lightHaptic();
    try {
      const res = await scanFullStorage(onProgress, () => cancelRef.current);
      if (cancelRef.current) {
        setStatus("idle");
        setProgress(null);
        return;
      }
      setResult(res);
      setPathStack([res.root]);
      setStatus("done");
    } catch (e) {
      if (e instanceof CancelError) {
        setStatus("idle");
        setProgress(null);
      } else if (e instanceof NoAccessError) {
        setPermissionNeeded(true);
        setError(mapError(e));
        setStatus("error");
      } else {
        setError(mapError(e));
        setStatus("error");
      }
    } finally {
      runningRef.current = false;
    }
  }, [onProgress]);

  const cancel = useCallback(() => {
    cancelRef.current = true;
  }, []);

  const reset = useCallback(() => {
    cancelRef.current = true;
    setResult(null);
    setPathStack([]);
    setStatus("idle");
    setProgress(null);
    setError(null);
    setNeedsRescan(false);
    setPermissionNeeded(false);
  }, []);

  const enterFolder = useCallback((node: TreeNode) => {
    if (!node.isDirectory) return;
    lightHaptic();
    setPathStack((stack) => [...stack, node]);
  }, []);

  const goToIndex = useCallback((index: number) => {
    setPathStack((stack) => stack.slice(0, index + 1));
  }, []);

  const removeFileFromResult = useCallback((uri: string) => {
    setResult((r) =>
      r ? { ...r, allFiles: r.allFiles.filter((f) => f.uri !== uri) } : r,
    );
    setNeedsRescan(true);
  }, []);

  const markFilesChanged = useCallback(() => setNeedsRescan(true), []);

  const value = useMemo<ScanContextValue>(
    () => ({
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
      markFilesChanged,
    }),
    [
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
      markFilesChanged,
    ],
  );

  return <ScanContext.Provider value={value}>{children}</ScanContext.Provider>;
}

export function useScan(): ScanContextValue {
  const ctx = useContext(ScanContext);
  if (!ctx) {
    throw new Error("useScan must be used within a ScanProvider");
  }
  return ctx;
}

export type { FileEntry };
