// Make small WebP copies of the catalogue PNGs for the docs pages.
//
//   npm run images            create or refresh what changed
//
// The PNGs in public/images stay as they are: other Smartify apps link to them.
// Copies go to public/images-web with a content hash in the name, so browsers can
// cache them for good, and lib/web-images.json tells the pages which copy to use.
// generate_docs.py runs this after copying PNGs from the catalogue.
import { createHash } from 'node:crypto';
import { mkdir, readdir, readFile, rm, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const SOURCE = path.join(ROOT, 'public/images');
const OUTPUT = path.join(ROOT, 'public/images-web');
const MANIFEST = path.join(ROOT, 'lib/web-images.json');

// Longest side in pixels: card photo, product photo, zoomed photo.
const SIZES = { thumb: 240, page: 800, zoom: 1600 };
const WEBP = { quality: 82, alphaQuality: 90, effort: 5 };
const SETTINGS = JSON.stringify({ SIZES, WEBP });

const slug = (name) => name.replace(/\.png$/i, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

const old = JSON.parse(await readFile(MANIFEST, 'utf8').catch(() => '{}'));
await mkdir(OUTPUT, { recursive: true });
const present = new Set(await readdir(OUTPUT));
const names = (await readdir(SOURCE, { withFileTypes: true }))
  .filter((entry) => entry.isFile() && /\.png$/i.test(entry.name))
  .map((entry) => entry.name)
  .sort();

const manifest = {};
let made = 0;

async function convert(name) {
  const input = await readFile(path.join(SOURCE, name));
  const sha256 = createHash('sha256').update(input).digest('hex');
  const hash = createHash('sha256').update(sha256 + SETTINGS).digest('hex').slice(0, 10);
  const files = Object.fromEntries(Object.keys(SIZES).map((size) => [size, `${slug(name)}-${size}-${hash}.webp`]));

  if (old[name]?.sha256 === sha256 && Object.entries(files).every(([size, file]) => old[name][size] === file && present.has(file))) {
    manifest[name] = old[name];
    return;
  }
  let page;
  for (const [size, limit] of Object.entries(SIZES)) {
    const info = await sharp(input)
      .resize({ width: limit, height: limit, fit: 'inside', withoutEnlargement: true })
      .webp(WEBP)
      .toFile(path.join(OUTPUT, files[size]));
    if (size === 'page') page = info;
  }
  manifest[name] = { sha256, width: page.width, height: page.height, ...files };
  made += 1;
}

// A few at a time: the largest PNGs take a lot of memory once decoded.
const queue = [...names];
await Promise.all([1, 2, 3, 4].map(async () => { while (queue.length) await convert(queue.shift()); }));

const wanted = new Set(Object.values(manifest).flatMap((entry) => Object.keys(SIZES).map((size) => entry[size])));
const stale = [...present].filter((file) => file.endsWith('.webp') && !wanted.has(file));
await Promise.all(stale.map((file) => rm(path.join(OUTPUT, file))));

const sorted = Object.fromEntries(names.map((name) => [name, manifest[name]]));
await writeFile(MANIFEST, `${JSON.stringify(sorted, null, 2)}\n`);
console.log(`  ✓ ${names.length} photos: ${made} converted, ${names.length - made} unchanged, ${stale.length} old copies removed`);
