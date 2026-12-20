import { readFileSync } from 'node:fs';
import i18next from '../public/vendor/i18next/i18next-25.6.3.min.js';

export function catalog(code) {
  return JSON.parse(readFileSync(new URL('../public/locales/' + code + '.json', import.meta.url)));
}

export const t = await i18next.init({
  lng: 'en', resources: { en: { translation: catalog('en') } },
  interpolation: { escapeValue: false },
});
