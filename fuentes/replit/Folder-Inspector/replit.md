# Analizador de Carpetas (Folder Analyzer)

> Al abrir sesión, lee `docs/STELE.md` PRIMERO (5-10 min) antes que cualquier otra cosa. Si STELE y la doc técnica se contradicen, gana STELE en lo ontológico; gana el código/tests en lo factual.

A simple desktop app that scans a folder and shows the size of each folder plus a recursive breakdown of file types and their sizes (including all subfolders). Ships as a Windows desktop app (Electron) and also runs as a web preview.

## Run & Operate

- `pnpm --filter @workspace/folder-analyzer run dev` — run the web preview (Vite)
- `pnpm --filter @workspace/folder-analyzer run typecheck` — typecheck the artifact
- `pnpm --filter @workspace/folder-analyzer run electron:dev` — run the Electron app in dev
- `pnpm --filter @workspace/folder-analyzer run electron:pack:win` — build the Windows distributable (see Gotchas — single-file installers need Windows/wine; on Linux the reliable output is `release/win-unpacked/`)
- `pnpm run typecheck` — full typecheck across all packages

## Stack

- pnpm workspaces, Node.js 24, TypeScript 5.9
- UI: React + Vite
- Desktop shell: Electron (main + preload), packaged with electron-builder
- Electron main/preload bundled by esbuild

## Where things live

- `artifacts/folder-analyzer/src/App.tsx` — web UI; renders the results as a **Lista / Treemap** toggle (`view` state, default `treemap`; `effectiveView` forces `list` while the tour is active so its `data-tour` anchors exist), summary, and global file-type breakdown; hosts the interactive tutorial wiring (help button, demo banner, auto-start on first visit via `localStorage` `fa-tutorial-seen`); in Electron, shows the "Dispositivos y unidades detectados" panel (quick-pick drive buttons with USB badge, refresh, MTP/portable-device note) wired to `listDevices()`
- `artifacts/folder-analyzer/src/folderTree.ts` — shared tree logic: `FolderNode`/`FileTypeInfo` types, `formatSize`, and `buildTreeFromFiles()` (reconstructs the tree from `<input webkitdirectory>`; recursive `convert()` aggregates file types per folder, including subfolders); also the device-detection types (`DriveInfo`/`PortableDevice`/`DeviceScan`/`DriveType`)
- `artifacts/folder-analyzer/src/FolderTreemap.tsx` — interactive drill-down treemap (recharts `<Treemap>` in a `ResponsiveContainer`); maps the current `FolderNode` level to rectangles sized by bytes (folders by `totalSize`, files by `size`), filters zero-size, caps to 80 items (rest aggregated into "… N elementos más"); breadcrumb drill state (click a folder rect to enter, crumbs to go back); custom `TreemapCell` renders depth-1 nodes only, colors folders distinctly and files by extension hash
- `artifacts/folder-analyzer/src/Tour.tsx` — interactive guided tutorial (spotlight + tooltip steps, in Spanish) plus `DEMO_TREE` sample data shown while the tour runs
- `artifacts/folder-analyzer/electron/main.ts` — BrowserWindow, IPC, recursive `scanFolder` (Node `fs`); device detection (`list-devices` IPC): Windows via static PowerShell CIM (`Win32_LogicalDisk` + `Win32_PnPEntity` WPD), Linux/macOS via `/media`,`/run/media`,`/mnt`,`/Volumes`; `scan-folder` pre-checks readability and throws a Spanish MTP error
- `artifacts/folder-analyzer/electron/preload.ts` — exposes `window.electronAPI` (`selectFolder`, `scanFolder`, `listDevices`)
- `artifacts/folder-analyzer/electron.build.mjs` — esbuild config for the Electron main/preload (emits `.cjs`)
- `artifacts/folder-analyzer/electron-builder.config.cjs` — packaging config (Windows target)
- `artifacts/folder-analyzer/vite.config.ts` — Vite config (reads `PORT`/`BASE_PATH`; ignores build dirs in watcher)

## Architecture decisions

- Two runtime modes: Electron (Node `fs` scan over IPC) and web (`<input webkitdirectory>`); the footer shows "Modo escritorio" / "Modo web". The web path avoids `showDirectoryPicker`, which throws `SecurityError` in the cross-origin preview iframe.
- **Browser folder-picking is desktop-only.** `<input webkitdirectory>` (and `showDirectoryPicker`) work in desktop Chrome/Edge/Firefox but are NOT supported on Chrome for Android / mobile browsers — there is no way to pick a whole folder in a mobile browser. The web app is therefore laptop/desktop-first; phone users need the desktop app or must copy files to a PC. (Same mobile-limitation theme as MTP; see `.agents/memory/mtp-device-detection.md`.)
- Per-folder file-type aggregation is recursive in both runtimes (includes subfolders), per the core requirement.
- **Device detection (desktop only) and the MTP limit.** USB sticks, external HDDs, and SD cards mount as logical volumes and ARE readable; phones/cameras over USB use MTP/WPD (no drive letter) and CANNOT be read by Node `fs` or the browser. The desktop app lists readable drives for one-click scanning and surfaces portable (MTP) devices separately with a copy-to-PC workaround — it does NOT attempt native MTP browsing (no native deps). Drive listing uses `fs.accessSync` (not `readdirSync`) so an offline volume can't stall the main process. See `.agents/memory/mtp-device-detection.md`.
- The app is fully self-contained — no API server or database usage.

## Product

- Pick a folder; see each folder's total size and a recursive file-type/size breakdown including all nested subfolders.
- Two ways to view results: a **list/tree** and an interactive **treemap** (rectangles sized by weight — click a folder to drill in, breadcrumb to go back). The treemap is the default view. Nothing is uploaded; sizes are computed locally in the browser.
- First-time users get an interactive tutorial (in Spanish) that walks through the app on built-in example data; re-openable any time via the "¿Cómo funciona?" button.
- Desktop app auto-detects connected drives (USB/SD/external) for one-click scanning and shows connected phones/cameras as detected-but-not-readable (MTP), with guidance to copy the folder to the PC or use an SD-card reader.
- An additive **Explorador** view supports breadcrumbs/back/up, sorting, creating empty files/folders, renaming, and editing UTF-8 text up to 2 MiB in Electron. Browser/demo browsing is read-only. Existing Lista/Treemap and tutorial remain available.
- Editor drafts survive view switches; discard confirmation protects root changes and closing the editor/window. Saves check a content revision before atomic replacement. All editing is local and limited to the scanned root; symbolic links and binary files are rejected. Move/delete are not included.
- Explorer filesystem checks: bundle `electron/explorer.test.ts` with esbuild for Node, then run the bundle with `node --test`. Windows GUI execution still requires testing on Windows; a browser IPC mock is not equivalent.

## User preferences

- The user is Spanish-speaking; UI copy is in Spanish.
- The user explicitly wants a Windows desktop (.exe) app, not just a web app.

## Gotchas

- **Electron main must be CommonJS.** `package.json` has `"type": "module"`, so esbuild emits `.cjs` (`main.cjs`/`preload.cjs`) and `package.json#main` + electron-builder `extraMetadata.main` point at `dist-electron/main.cjs`. Plain `.js` would fail at launch with "require is not defined".
- **Building the Windows distributable on Linux is limited.** `portable`/`nsis` targets stall at the NSIS step (need Windows or wine), and electron-builder's `zip` target produced a truncated archive in this sandbox. The reliable output here is `release/win-unpacked/` (a complete, runnable app folder — run `Analizador de Carpetas.exe` inside it). Build the single-file installer on a Windows machine.
- Vite's watcher must ignore `dist`, `dist-electron`, and `release` or packaging triggers a reload storm.

---

# La Balanza (Android storage analyzer)

A separate Expo (React Native) artifact at `artifacts/la-balanza` — a phone storage analyzer for **Android**. Scans phone storage and shows folder sizes plus a recursive file-type breakdown, with a drill-down treemap, sortable list, a "Tipos" breakdown view, and top-N largest files (open / share / delete with confirm). CSV/JSON export, light/dark theme, remembers the last folder. Runs in Expo Go AND is meant to be compiled into a full-storage APK outside Replit. UI is in Spanish. It is **independent of the Folder Analyzer — do not couple them.**

## Run & Operate (La Balanza)

- `pnpm --filter @workspace/la-balanza run dev` — start Metro (Expo). The workflow wires `PORT`/`BASE_PATH`; restart via the workflow, never `npx expo`/EAS.
- `pnpm --filter @workspace/la-balanza run typecheck` — typecheck the artifact

## Stack (La Balanza)

- Expo SDK 58, React Native, expo-router, TypeScript
- `expo-file-system/legacy` for scanning; `expo-intent-launcher`/`expo-sharing` for open/share; `expo-constants` for the package id; AsyncStorage for settings

## Where things live (La Balanza)

- `app/index.tsx` — main screen: empty / scanning / error / results states; segmented view (Treemap / Lista / Tipos / Top) + breadcrumb; CSV/JSON export; permission-aware `ErrorView`
- `context/ScanContext.tsx` — scan orchestration + state (status / result / pathStack / `needsRescan` / `permissionNeeded`); SAF and full-storage flows, cancel, delete-from-result
- `context/SettingsContext.tsx` — theme mode + last-folder URI (AsyncStorage)
- `lib/scanner.ts` — batched async tree builder (BATCH=48, `setTimeout(0)` yields to avoid ANR); `scanWithSAF` (SAF, works in Expo Go) and `scanFullStorage` (`file:///storage/emulated/0`, needs All-files access); aggregates recursive `fileTypes` per node
- `lib/permissions.ts` — `openAllFilesAccessSettings()` opens Android's "All files access" settings (app-scoped → global → app-details intents)
- `lib/fileActions.ts` — open / share / delete a file (copies into cache for FileProvider)
- `lib/exporter.ts`, `lib/format.ts`, `lib/types.ts` — CSV/JSON export, formatting/category helpers, shared types
- `components/FileTypes.tsx` — the recursive per-folder file-type breakdown (the "Tipos" view); `components/Treemap.tsx`, `FileList.tsx`, `TopFiles.tsx`, `Summary.tsx`, `Breadcrumb.tsx`, `SegmentedControl.tsx`, `FileActionsSheet.tsx`, `ScanProgress.tsx`
- `app.json` — android package `com.balanz.app`; MANAGE/READ/WRITE_EXTERNAL_STORAGE; `blockedPermissions: ["android.permission.INTERNET"]` for the offline APK

## Architecture decisions (La Balanza)

- **Two scan paths.** SAF (`requestDirectoryPermissionsAsync` + `readDirectoryAsync`) works in Expo Go and the APK for a user-picked folder. The full-storage scan reads `file:///storage/emulated/0` and needs MANAGE_EXTERNAL_STORAGE ("All files access") — only in the compiled APK, NOT Expo Go (the button shows an explanatory alert there).
- **All-files access must be granted in Settings.** The manifest permission alone is not enough on Android 11+. On a `NoAccessError` the error view offers "Abrir ajustes de permiso" (`openAllFilesAccessSettings()`), then "Ya lo concedí, reintentar".
- **No ANR.** Scanning is async and batched with cooperative `setTimeout(0)` yields; progress is throttled (~120 ms).
- **Recursive file-type breakdown is shown, not just exported.** The "Tipos" view renders `currentNode.fileTypes` (already aggregated across subfolders) — this is a core requirement, easy to miss because exports also carry the data.
- Frontend-only: theme + last folder in AsyncStorage; no API server or DB.

## Gotchas (La Balanza)

- **Metro must bind LAN, not loopback.** The dev script uses `expo start --host lan`. With `--localhost`, Metro binds loopback-only and Replit's readiness probe/proxy (which reach the container IP) can't connect → the workflow looks failed. `--host lan` makes loopback + container-IP + proxy all return 200. See `.agents/memory/expo-metro-host-lan.md`.
- **The full-storage APK is compiled outside Replit** (EAS, or local `expo run:android` on a machine with the Android SDK). The Replit preview only runs Metro/Expo Go; the web build is intentionally a "use the Android app" notice because browsers can't read device storage.

## Pointers

- See the `pnpm-workspace` skill for workspace structure, TypeScript setup, and package details
- See the `expo` skill for Expo/React Native conventions used by La Balanza
