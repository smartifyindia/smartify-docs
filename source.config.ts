import { defineDocs, defineConfig } from 'fumadocs-mdx/config';
import { remarkMdxMermaid } from 'fumadocs-core/mdx-plugins';

export const docs = defineDocs({
  dir: 'content/docs',
  docs: { postprocess: { includeProcessedMarkdown: true } },
});

export default defineConfig({
  mdxOptions: {
    // Keep photo addresses as written instead of bundling a second copy of each PNG;
    // mdx-components.tsx swaps in the small WebP copies.
    remarkImageOptions: { useImport: false },
    remarkPlugins: [remarkMdxMermaid],
    rehypePlugins: [],
  },
});
