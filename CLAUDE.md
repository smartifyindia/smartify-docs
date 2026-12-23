# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
npm run dev          # Next.js dev server at localhost:3000
npm run build        # next build only (do NOT add OpenNext here — causes infinite recursion)
npm run cf:build     # Full Cloudflare bundle: next build + @opennextjs/cloudflare
npm run preview      # cf:build + wrangler pages dev (local Cloudflare Worker preview)
npm run deploy       # cf:build + wrangler deploy → docs.smartify.in
python3 generate_docs.py  # Regenerate all MDX from products.json + copy images
npm run images       # Refresh the small WebP photos after changing public/images by hand
```

## Architecture

**Stack:** Next.js 15 · Fumadocs 14 · Tailwind 3 · `@opennextjs/cloudflare` 1.x · Cloudflare Workers

### Content pipeline

All MDX under `content/docs/` is **generated** — never edit it by hand.

1. `smartify-product-catalog/products.json` is the single source of truth
2. `generate_docs.py` reads it and writes all MDX pages + `meta.json` files
3. It also copies product PNGs from `smartify-product-catalog/images/` → `public/images/`, then runs `scripts/web-images.mjs`, which writes small WebP copies to `public/images-web/` and their list to `lib/web-images.json` (commit both; a test fails if they are out of date)
4. Run whenever `products.json` changes: `python3 generate_docs.py`

### Content structure

```
content/docs/
  index.mdx               # top-level welcome page
  getting-started/        # intro guide
  switches/               # TAC series (13 products)
  panels/                 # TOQ + large touch panels (11)
  retrofit/               # relays, dimmers, shutter (9)
  sensors/                # contact, motion, mmWave, vibration (5)
  gateways/               # wired, Matter, VRV, DALI (5)
  ir-blasters/            # WiFi IR + RF variants (3)
  led-controllers/        # CV-RGB+CCT, CC-CCT (2)
```

Each folder has `index.mdx` (category overview + install guide), per-product `.mdx` files, and `meta.json` (controls sidebar order).

### Key files

| File | Purpose |
|---|---|
| `source.config.ts` | Fumadocs MDX config — defines `docs` collection |
| `lib/source.ts` | Fumadocs `loader()` — the `source` object used everywhere |
| `app/docs/[[...slug]]/page.tsx` | Dynamic MDX renderer + per-page SEO metadata |
| `lib/search.ts` | Search ranking: product and page name matches first, then Fumadocs full-text hits |
| `app/api/search/route.ts` | Search endpoint, calls `lib/search.ts` |
| `app/layout.tsx` | Root layout — Inter font, global SEO, RootProvider |
| `app/globals.css` | Tailwind + Fumadocs CSS var overrides (teal accent) |
| `generate_docs.py` | Content generator (see above) |
| `wrangler.jsonc` | Cloudflare Worker config — `main: .open-next/worker.js` |
| `open-next.config.ts` | Default OpenNext Cloudflare config |

### TypeScript quirk

Fumadocs 14 doesn't expose `description` / `structuredData` on the base page type. Cast with:
```ts
const data = page.data as unknown as { title: string; description?: string; toc: unknown; ... };
```

## Deployment

Deployed as a **Cloudflare Worker** (not Pages) via OpenNext:
- Account: `Abhi@smartify.in` (`b9f8db8151b55e4e33b0190fd0805f38`)
- `wrangler.jsonc`: `main: .open-next/worker.js`, assets binding at `.open-next/assets`
- Custom domain: `docs.smartify.in`
- `npm run build` must stay as `next build` only — `cf:build` calls it internally

## generate_docs.py gotchas

- MDX frontmatter descriptions containing `:` must be double-quoted → use `yaml_str(s)` helper
- Every catalog string interpolated into MDX must go through `mdx_text(s)` (body / JSX children / attributes), `mdx_safe(s)` (table cells) or `mdx_alt(s)` (image alt). They entity-escape `{ } < >` and line-leading `import`/`export`, because MDX compiles those to code that runs at build time
- Product slugs must go through `product_slug(p)`, which rejects anything but `[a-z0-9][a-z0-9-]*` (a slug becomes a file name); `write_file` refuses paths outside `content/docs`; `copy_images` skips symlinked PNGs
- Product page order: `<ProductHeader>` (photo, key facts, installer links), callouts, specifications, description, installation, ordering. Components live in `components/product-cards.tsx`, header layout in `app/globals.css`
- TOQ box and cut-out rows come from `public/smartify-specs.json`; `RANGE_SPECS`, `pairing_link` and `PRODUCT_GUIDE_SECTION` hold anchors, so renaming a heading in the installer pages or a guide needs a change there (tests check every internal link and anchor)
- Do not list `"index"` in a category `meta.json`: it adds a duplicate sidebar row
- Run `python3 -m unittest discover -s tests` after changing the generator
- `PRODUCTS_JSON` and `IMAGES_SRC` use absolute paths — update if the product catalog moves
- `CATEGORY_MAP` maps `products.json` category strings → folder slugs. Add entries here when new product categories are introduced.

## Design system

- Primary: `#0FABBB` teal — `--color-primary` in `app/globals.css`
- Font: Inter with weights 300/400/500/600/700 (via `next/font/google`)
- Logo: `public/smartify-logo.svg` (light) and `public/smartify-logo-white.svg` (dark), same artwork as `smartify-website`; shown in `app/docs/layout.tsx` and `app/not-found.tsx`. `public/logo.png` is the same logo kept at its old address for outside links
- Icons and share image: `public/favicon.ico`, `favicon.png`, `apple-touch-icon.png`, `og-image.png`, set in `app/layout.tsx` and the docs page metadata
- Teal text uses `--color-fd-primary` (`#0b7480` light, `#2cc5d4` dark) because `#0FABBB` is too pale to read on white; keep `#0FABBB` (`--color-primary`) for accents
- Dark mode: `.dark {}` block in `app/globals.css` overrides all Fumadocs `--color-fd-*` CSS variables
- Image handling: content links to `/images/*.png`; `mdx-components.tsx` and `product-cards.tsx` show the WebP copy through `lib/web-images.ts`. Keep the PNGs at their addresses: the Pro frontend and the MCP server link to them. `useImport: false` in `source.config.ts` stops the build from bundling a second copy of every PNG
- Caching: `public/_headers` lets browsers keep `/_next/static/*` and `/images-web/*` for a year, which is safe because those file names contain a content hash
