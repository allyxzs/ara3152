import { readFileSync, existsSync } from 'node:fs';
import assert from 'node:assert';
const html = readFileSync(new URL('../index.html', import.meta.url), 'utf8');
const m = html.match(/<script id="agent-data" type="application\/json">([\s\S]*?)<\/script>/);
assert(m, 'agent-data block present');
const DATA = JSON.parse(m[1]);
assert.equal(DATA.repo, 'ara3152');
for (const lang of ['en','pt','es']) {
  assert(DATA.title[lang] && DATA.intent[lang], 'title/intent ' + lang);
  for (const k of Object.keys(DATA.ui.en)) assert(DATA.ui[lang][k], `ui.${lang}.${k}`);
  for (const f of DATA.fields) assert(f.label[lang], 'field label ' + f.key + ' ' + lang);
}
assert(html.includes('name="viewport"'), 'mobile viewport');
assert(html.includes('data-tool="logistics-3152"'), 'tool hook');
assert(html.includes('localStorage'), 'local-first storage');
assert(html.includes('DATA.repo+":"'), 'namespaced storage keys');
for (const l of ['en','pt','es']) assert(html.includes(`data-lang="${l}"`), 'language selector ' + l);
assert(!/\bLia\b/.test(html), 'no Lia sprite/character');
const cm = html.match(/\/\*compute-start\*\/([\s\S]*?)\/\*compute-end\*\//);
assert(cm, 'compute block present');
const compute = new Function(cm[1] + '; return compute;')();
const out = compute(JSON.parse(JSON.stringify(DATA.sample)));
assert(Array.isArray(out) && out.length > 0, 'sample produces decisions');
console.log('sample decisions:', JSON.stringify(out));
for (const f of ['README.md','README.pt-BR.md','README.es.md','CHANGELOG.md','LICENSE','docs/banner.svg'])
  assert(existsSync(new URL('../' + f, import.meta.url)), f + ' exists');
console.log('OK ara3152: trilingual UI, tool, local-first checks passed');
