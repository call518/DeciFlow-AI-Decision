import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { test } from 'node:test';
import { catalog, t } from './ui_locale.mjs';

const root = new URL('../public/', import.meta.url);
const read = path => readFileSync(new URL(path, root), 'utf8');
const english = catalog('en');
const keys = data => Object.entries(data).flatMap(([group, entries]) =>
  Object.keys(entries).map(key => group + '.' + key)).sort();
const variables = text => [...text.matchAll(/{{(\w+)}}/g)].map(m => m[1]).sort();

test('Every locale has the same keys and placeholders and no blank messages', () => {
  const locales = readdirSync(new URL('locales/', root)).filter(name=>name.endsWith('.json'));
  assert.ok(locales.includes('ko.json'));
  for (const file of locales) {
    const data = catalog(file.slice(0,-5));
    assert.deepEqual(keys(data), keys(english), file);
    for (const [group, entries] of Object.entries(data)) {
      for (const [key, text] of Object.entries(entries)) {
        const id = file + ' ' + group + '.' + key;
        assert.ok(text.trim(), id);
        assert.deepEqual(variables(text), variables(english[group][key]), id);
      }
    }
  }
});

test('HTML and JavaScript translations resolve in the English catalog', () => {
  const available = new Set(keys(english));
  for (const file of ['index.html','analysis.html','app.js','analysis.js','i18n.js']) {
    for (const [,key] of read(file).matchAll(/(?:data-i18n[\w-]*="|\bt\(')([\w]+\.\w+)['"]/g)) {
      assert.ok(available.has(key) || available.has(key+'_other'), file + ' ' + key);
    }
  }
  assert.equal(t('results.classified',{count:1,total:'1'}),'1 classified chunk');
  assert.equal(t('results.classified',{count:2,total:'2'}),'2 classified chunks');
});
