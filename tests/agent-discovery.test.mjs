import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { createServer } from 'node:net';

// Exercise the production HTTP routes, not implementation details.
const socket = createServer();
socket.listen(0, '127.0.0.1');
await once(socket, 'listening');
const port = socket.address().port;
await new Promise((resolve) => socket.close(resolve));
const server = spawn(process.execPath, ['node_modules/next/dist/bin/next', 'start', '-p', String(port)], { stdio: 'inherit' });
const base = `http://127.0.0.1:${port}`;
async function get(path) {
  const response = await fetch(base + path, { signal: AbortSignal.timeout(30_000) });
  assert.equal(response.status, 200, path);
  return response;
}
try {
  let ready = false;
  for (let attempt = 0; attempt < 120; attempt++) {
    try { await fetch(base, { signal: AbortSignal.timeout(2000) }); ready = true; break; } catch {}
    await new Promise((resolve) => setTimeout(resolve, 250));
  }
  assert.ok(ready, 'Production server started');
  const robots = await (await get('/robots.txt')).text();
  assert.match(robots, /User-agent: \*/);
  assert.match(robots, /Content-Signal: search=yes, ai-input=yes, ai-train=no/);
  assert.match(robots, /Sitemap: https:\/\/docs.smartify.in\/sitemap.xml/);
  const sitemap = await (await get('/sitemap.xml')).text();
  const urls = [...sitemap.matchAll(/<loc>(.*?)<\/loc>/g)].map((match) => match[1]);
  assert.ok(urls.length > 80);
  assert.equal(new Set(urls).size, urls.length);
  assert.ok(urls.every((url) => url.startsWith('https://docs.smartify.in/docs/')));
  const home = await get('/');
  assert.match(home.headers.get('link'), /rel="sitemap"/);
  assert.match(home.headers.get('link'), /rel="api-catalog"/);
  const index = await (await get('/llms.txt')).text();
  assert.match(index, /^# Smartify Docs/);
  assert.match(index, /llms-full.txt/);
  assert.match(index, /smartify-specs.json/);
  const specs = await (await get('/smartify-specs.json')).json();
  assert.ok(specs.products.length > 50);
  assert.match(index, /https:\/\/docs.smartify.in\/docs\/products/);
  const full = await get('/llms-full.txt');
  assert.match(full.headers.get('content-type'), /text\/plain/);
  assert.match(await full.text(), /Zigbee/);
  const catalog = await get('/.well-known/api-catalog');
  assert.match(catalog.headers.get('content-type'), /application\/linkset\+json/);
  const entries = (await catalog.json()).linkset;
  assert.equal(entries[0].anchor, 'https://docs.smartify.in/api/search');
  const spec = await (await get('/openapi.json')).json();
  assert.ok(spec.paths['/api/search'].get);
  const results = await (await get('/api/search?query=zigbee')).json();
  assert.ok(results.length > 0);

  // A product name must lead to that product's page, not only to rows that mention it.
  const search = async (query) => (await get(`/api/search?query=${encodeURIComponent(query)}`)).json();
  for (const [query, url] of [
    ['toq 4t', '/docs/products/panels/toq-4t'],
    ['TOQ4T', '/docs/products/panels/toq-4t'],
    ['toq 10t', '/docs/products/panels/toq-10t'],
    ['tac 4 wiring', '/docs/products/switches/tac-4'],
    ['pairing', '/docs/for-installers/pairing-and-reset'],
    ['factory reset', '/docs/for-installers/pairing-and-reset'],
  ]) assert.equal((await search(query))[0]?.url, url, query);
  assert.ok((await search('4 gang')).slice(0, 4).some((result) => result.url === '/docs/products/switches/tac-4'));
  assert.ok((await search('toq 8t reset')).slice(0, 5).some((result) => result.url === '/docs/for-installers/pairing-and-reset#toq-panels'));
  assert.deepEqual(await search('zzqqxxyy'), []);

  // Older addresses must land on a page that exists, in one hop.
  for (const [from, to] of [
    ['/gateways', '/docs/products/gateways'],
    ['/gateways/convergia', '/docs/products/gateways/convergia'],
    ['/docs/panels/toq-4t', '/docs/products/panels/toq-4t'],
    ['/support', '/docs/products/support'],
    ['/docs/why-smartify', '/docs/products/why-smartify'],
    ['/for-installers', '/docs/for-installers'],
  ]) {
    const moved = await fetch(base + from, { redirect: 'manual', signal: AbortSignal.timeout(30_000) });
    assert.equal(moved.status, 308, from);
    assert.equal(new URL(moved.headers.get('location'), base).pathname, to);
    await get(to);
  }

  // Pages show the small WebP copies; the original PNGs stay for other apps and agents.
  for (const page of ['/docs/products/switches/tac-f', '/docs/products/panels']) {
    const html = await (await get(page)).text();
    const photos = [...html.matchAll(/<img[^>]*?src="([^"]*\/images[^"]*)"/g)].map((match) => match[1]);
    assert.ok(photos.length > 0, `${page} shows photos`);
    for (const photo of photos) {
      assert.match(photo, /^\/images-web\/.*\.webp$/);
      assert.equal((await get(photo)).headers.get('content-type'), 'image/webp');
    }
  }
  assert.match(await (await get('/docs/products/switches/tac-f')).text(), /<img[^>]*fetchPriority="high"[^>]*images-web/i);
  assert.equal((await get('/images/TAC%20Fan%20Speed%20Controller.png')).headers.get('content-type'), 'image/png');

  // Logo, icons, share image and photos named in the HTML must all exist.
  for (const path of ['/docs/products', '/docs/products/panels/toq-4t', '/docs/products/gateways']) {
    const html = await (await get(path)).text();
    const assets = new Set([...html.matchAll(/(?:src|href|content)="((?:https:\/\/docs\.smartify\.in)?\/[^"]+\.(?:png|svg|ico)[^"]*)"/g)]
      .map((match) => match[1].replace('https://docs.smartify.in', '').replaceAll('&amp;', '&')));
    for (const name of ['/smartify-logo.svg', '/smartify-logo-white.svg', '/favicon.ico', '/apple-touch-icon.png', '/og-image.png']) {
      assert.ok([...assets].some((asset) => asset.startsWith(name)), `${path} uses ${name}`);
    }
    for (const asset of assets) await get(asset);
  }
  const missing = await fetch(`${base}/docs/nope`, { signal: AbortSignal.timeout(30_000) });
  assert.equal(missing.status, 404);
  assert.match(await missing.text(), /This page does not exist/);
  console.log('Agent discovery HTTP tests passed');
} finally {
  server.kill('SIGTERM');
  await once(server, 'exit');
}
