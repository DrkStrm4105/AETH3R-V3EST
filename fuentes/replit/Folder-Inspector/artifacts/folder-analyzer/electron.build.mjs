import * as esbuild from 'esbuild';
import { rmSync } from 'fs';

rmSync('dist-electron', { recursive: true, force: true });

await esbuild.build({
  entryPoints: ['electron/main.ts', 'electron/preload.ts'],
  bundle: true,
  platform: 'node',
  target: 'node20',
  external: ['electron'],
  outdir: 'dist-electron',
  format: 'cjs',
  outExtension: { '.js': '.cjs' },
  sourcemap: true,
});

console.log('Electron main/preload compiled to dist-electron/');
