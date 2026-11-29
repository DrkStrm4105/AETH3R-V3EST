import Constants from "expo-constants";
import * as IntentLauncher from "expo-intent-launcher";
import { Platform } from "react-native";

/**
 * Open Android's "All files access" (MANAGE_EXTERNAL_STORAGE) settings screen so
 * the user can grant full-storage access to the installed APK. This is required
 * on Android 11+ — the manifest permission alone is not enough; the user must
 * toggle it in system settings. No-op outside Android (and irrelevant in Expo
 * Go, where the permission is not available at all).
 *
 * Tries the app-scoped screen first, then the global list, then the app details
 * page as a last resort.
 */
export async function openAllFilesAccessSettings(): Promise<void> {
  if (Platform.OS !== "android") return;

  const pkg = Constants.expoConfig?.android?.package ?? undefined;

  if (pkg) {
    try {
      await IntentLauncher.startActivityAsync(
        "android.settings.MANAGE_APP_ALL_FILES_ACCESS_PERMISSION",
        { data: `package:${pkg}` },
      );
      return;
    } catch {
      // Fall through to the global all-files-access list.
    }
  }

  try {
    await IntentLauncher.startActivityAsync(
      "android.settings.MANAGE_ALL_FILES_ACCESS_PERMISSION",
    );
    return;
  } catch {
    // Fall through to the app details screen.
  }

  await IntentLauncher.startActivityAsync(
    "android.settings.APPLICATION_DETAILS_SETTINGS",
    pkg ? { data: `package:${pkg}` } : undefined,
  );
}
