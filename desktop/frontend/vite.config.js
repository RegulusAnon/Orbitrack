import { defineConfig } from 'vite';
import { readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';

/**
 * Desktop output is a single classic IIFE, not ES modules. QtWebEngine loads
 * file:/// URLs: Chromium blocks module scripts from the null file origin on
 * many builds. Classic scripts and local CSS avoid this problem without a
 * listening HTTP server or disabling Chromium origin security.
 */
export default defineConfig({
  base: './',
  build: {
    outDir: '../ui-dist',
    emptyOutDir: true,
    cssCodeSplit: false,
    lib: {
      entry: resolve('src/main.js'),
      name: 'OrbitWatchDesktop',
      formats: ['iife'],
      fileName: () => 'assets/orbitwatch.js',
      cssFileName: 'orbitwatch',
    },
    rollupOptions: { output: { inlineDynamicImports: true } },
  },
  plugins: [{
    name: 'desktop-local-classic-html',
    apply: 'build',
    closeBundle() {
      const template = readFileSync(resolve('index.html'), 'utf8');
      const marker = '<script type="module" src="/src/main.js"></script>';
      if (!template.includes(marker)) throw new Error('Desktop HTML entry marker missing');
      const output = template.replace(marker,
        '<link rel="stylesheet" href="./orbitwatch.css" />\n'
        + '  <script defer src="./assets/orbitwatch.js"></script>');
      writeFileSync(resolve('../ui-dist/index.html'), output, 'utf8');
    },
  }],
});
