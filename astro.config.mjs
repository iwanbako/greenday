// @ts-check
import { defineConfig } from 'astro/config';
import tailwindcss from '@tailwindcss/vite';
import sitemap from '@astrojs/sitemap';
import react from '@astrojs/react';
import vue from '@astrojs/vue';

// https://astro.build/config
export default defineConfig({
  site: 'https://wwww.greenfresh.co.id',
  trailingSlash: 'never',
  build: {
    format: 'file', // Menghasilkan supplier-sayur-subang.html, bukan supplier-sayur-subang/index.html
  },

  vite: {
    plugins: [tailwindcss()],
  },

  integrations: [
    sitemap(),
    react(),
    vue(),
  ],
});