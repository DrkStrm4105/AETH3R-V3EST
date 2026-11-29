import AsyncStorage from "@react-native-async-storage/async-storage";
import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
} from "react";
import { Appearance, Platform } from "react-native";

export type ThemeMode = "system" | "light" | "dark";

interface SettingsContextValue {
  themeMode: ThemeMode;
  setThemeMode: (mode: ThemeMode) => void;
  lastFolderUri: string | null;
  setLastFolderUri: (uri: string | null) => void;
  ready: boolean;
}

const THEME_KEY = "lb-theme";
const LAST_FOLDER_KEY = "lb-last-folder";

const SettingsContext = createContext<SettingsContextValue | null>(null);

function applyScheme(mode: ThemeMode): void {
  if (Platform.OS === "web") return;
  Appearance.setColorScheme(mode === "system" ? "unspecified" : mode);
}

export function SettingsProvider({ children }: { children: React.ReactNode }) {
  const [themeMode, setMode] = useState<ThemeMode>("system");
  const [lastFolderUri, setLast] = useState<string | null>(null);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    (async () => {
      try {
        const [storedTheme, storedFolder] = await Promise.all([
          AsyncStorage.getItem(THEME_KEY),
          AsyncStorage.getItem(LAST_FOLDER_KEY),
        ]);
        if (
          storedTheme === "light" ||
          storedTheme === "dark" ||
          storedTheme === "system"
        ) {
          setMode(storedTheme);
          applyScheme(storedTheme);
        }
        if (storedFolder) setLast(storedFolder);
      } catch {
        // Ignore storage read errors; fall back to defaults.
      } finally {
        setReady(true);
      }
    })();
  }, []);

  const setThemeMode = useCallback((mode: ThemeMode) => {
    setMode(mode);
    applyScheme(mode);
    AsyncStorage.setItem(THEME_KEY, mode).catch(() => {});
  }, []);

  const setLastFolderUri = useCallback((uri: string | null) => {
    setLast(uri);
    if (uri) {
      AsyncStorage.setItem(LAST_FOLDER_KEY, uri).catch(() => {});
    } else {
      AsyncStorage.removeItem(LAST_FOLDER_KEY).catch(() => {});
    }
  }, []);

  return (
    <SettingsContext.Provider
      value={{ themeMode, setThemeMode, lastFolderUri, setLastFolderUri, ready }}
    >
      {children}
    </SettingsContext.Provider>
  );
}

export function useSettings(): SettingsContextValue {
  const ctx = useContext(SettingsContext);
  if (!ctx) {
    throw new Error("useSettings must be used within a SettingsProvider");
  }
  return ctx;
}
