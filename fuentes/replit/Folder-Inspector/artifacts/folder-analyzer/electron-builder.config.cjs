/** @type {import('electron-builder').Configuration} */
module.exports = {
  appId: 'com.replit.folder-analyzer',
  productName: 'Analizador de Carpetas',
  copyright: 'Copyright © 2025',

  directories: {
    output: 'release',
  },

  files: [
    'dist/public/**',
    'dist-electron/**',
    'package.json',
  ],

  extraMetadata: {
    main: 'dist-electron/main.cjs',
  },

  // `portable` produces a single double-clickable .exe (no install) — ideal
  // for end users. NOTE: the NSIS toolchain behind portable/nsis only builds
  // reliably on Windows (or Linux + wine); on the Replit Linux sandbox this
  // step stalls, so there the reliable output is `release/win-unpacked/`.
  win: {
    target: [
      { target: 'portable', arch: ['x64'] },
    ],
    icon: 'build-resources/icon.ico',
  },

  linux: {
    target: ['AppImage'],
    icon: 'build-resources/',
  },

  mac: {
    target: ['dmg'],
    icon: 'build-resources/icon.icns',
  },
};
