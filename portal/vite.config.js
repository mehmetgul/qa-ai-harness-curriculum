import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// Relative base so the static build works on GitHub Pages subpaths or any host.
export default defineConfig({
  base: './',
  plugins: [react()],
});
