// Only bundled catalogs may be loaded. All translated values are used as plain text.
const storageKey = 'deciflow-language';
const languages = { en: 'English (ENG)', ko: '한국어 (KOR)' };

function preference() {
  try {
    const code = localStorage.getItem(storageKey);
    if (Object.hasOwn(languages, code)) return code;
  } catch { /* Storage can be unavailable in private browsing. */ }
  return 'en';
}

async function catalog(code) {
  const response = await fetch('/locales/' + code + '.json');
  if (!response.ok) throw new Error('Cannot load language: ' + code);
  return { translation: await response.json() };
}

const requested = preference();
const resources = { en: await catalog('en') };
if (requested !== 'en') {
  try { resources[requested] = await catalog(requested); }
  catch (error) { console.warn(error); }
}
export const language = resources[requested] ? requested : 'en';
export const t = await globalThis.i18next.init({
  lng: language, fallbackLng: 'en', resources,
  interpolation: { escapeValue: false },
});

document.documentElement.lang = language;
for (const attribute of ['', 'title', 'placeholder', 'aria-label']) {
  const name = attribute ? 'data-i18n-' + attribute : 'data-i18n';
  for (const node of document.querySelectorAll('[' + name + ']')) {
    const text = t(node.getAttribute(name));
    if (attribute) node.setAttribute(attribute, text);
    // Some labels also contain form controls. Keep those child elements intact.
    else node.firstChild.nodeValue = text;
  }
}

export function setupLanguage(select, dirty, report) {
  for (const [code, label] of Object.entries(languages)) select.append(new Option(label, code));
  select.value = language;
  select.onchange = () => {
    const code = select.value;
    if (dirty()) {
      select.value = language;
      report(t('settings.saveFirst'));
      return;
    }
    try { localStorage.setItem(storageKey, code); }
    catch {
      select.value = language;
      report(t('settings.storageError'));
      return;
    }
    location.reload();
  };
}

// Match only known DeciFlow errors. Preserve diagnostics from external services.
const errorKeys = new Map(Object.entries(resources.en.translation.errors)
  .map(([key, message]) => [message, 'errors.' + key]));
export function apiError(message) {
  return errorKeys.has(message) ? t(errorKeys.get(message)) : message;
}
