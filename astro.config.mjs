// @ts-check
import { defineConfig, fontProviders } from 'astro/config';
import tailwindcss from '@tailwindcss/vite';
import sitemap from '@astrojs/sitemap';

// https://astro.build/config
export default defineConfig({
  site: 'https://zwolsite.nl',

  integrations: [
    sitemap({
      // De bedankpagina na het formulier hoort niet in Google.
      filter: (page) => !page.includes('/bedankt'),
    }),
  ],

  // Fixel (SIL Open Font License): hetzelfde lettertype als het logo en de brief.
  fonts: [
    {
      provider: fontProviders.local(),
      name: 'Fixel Text',
      cssVariable: '--font-fixel-text',
      weights: [400, 500, 600],
      styles: ['normal'],
      fallbacks: ['system-ui', 'sans-serif'],
      options: {
        variants: [
          { src: ['./src/assets/fonts/FixelText-Regular.woff2'], weight: 400, style: 'normal' },
          { src: ['./src/assets/fonts/FixelText-Medium.woff2'], weight: 500, style: 'normal' },
          { src: ['./src/assets/fonts/FixelText-SemiBold.woff2'], weight: 600, style: 'normal' },
        ],
      },
    },
    {
      provider: fontProviders.local(),
      name: 'Fixel Display',
      cssVariable: '--font-fixel-display',
      weights: [500, 600],
      styles: ['normal'],
      fallbacks: ['system-ui', 'sans-serif'],
      options: {
        variants: [
          { src: ['./src/assets/fonts/FixelDisplay-Medium.woff2'], weight: 500, style: 'normal' },
          { src: ['./src/assets/fonts/FixelDisplay-SemiBold.woff2'], weight: 600, style: 'normal' },
        ],
      },
    },
    // Shantell Sans (SIL Open Font License): stripletters voor tekstballonnen en vertelkaders.
    {
      provider: fontProviders.local(),
      name: 'Shantell Sans',
      cssVariable: '--font-shantell',
      weights: [700],
      styles: ['normal'],
      fallbacks: ['ui-rounded', 'sans-serif'],
      options: {
        variants: [{ src: ['./src/assets/fonts/ShantellSans-Bold.woff2'], weight: 700, style: 'normal' }],
      },
    },
  ],

  vite: {
    plugins: [tailwindcss()],
  },
});
