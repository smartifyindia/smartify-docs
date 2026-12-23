import defaultMdxComponents from 'fumadocs-ui/mdx';
import { ImageZoom } from 'fumadocs-ui/components/image-zoom';
import { Cards, Card } from 'fumadocs-ui/components/card';
import { Steps, Step } from 'fumadocs-ui/components/steps';
import { Callout } from 'fumadocs-ui/components/callout';
import { Tab, Tabs } from 'fumadocs-ui/components/tabs';
import { Accordion, Accordions } from 'fumadocs-ui/components/accordion';
import { Mermaid } from '@/components/mdx/mermaid';
import { DocsSearch } from '@/components/docs-search';
import { ProductCard, ProductCards, ProductHeader } from '@/components/product-cards';
import { webImage } from '@/lib/web-images';
import type { MDXComponents } from 'mdx/types';

export function getMDXComponents(components?: MDXComponents): MDXComponents {
  return {
    ...defaultMdxComponents,
    // Product images: zoomable, on a white plate in both themes because the photos
    // have white or transparent backgrounds. Catalogue photos use their small WebP
    // copies; the photo is the first thing on a product page, so it loads at once.
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    img: ({ src, alt, ...props }: any) => {
      if (!src) return null;
      const web = webImage(src);
      return (
        <span className="doc-image block my-6 rounded-xl overflow-hidden border bg-white">
          <ImageZoom
            {...props}
            src={web?.page ?? src}
            alt={alt ?? ''}
            {...(web && {
              width: web.width,
              height: web.height,
              priority: true,
              fetchPriority: 'high' as const,
              zoomInProps: { src: web.zoom },
            })}
            className="w-full max-w-sm mx-auto object-contain p-4"
          />
        </span>
      );
    },
    Cards,
    Card,
    Steps,
    Step,
    Callout,
    Tab,
    Tabs,
    Accordion,
    Accordions,
    Mermaid,
    DocsSearch,
    ProductHeader,
    ProductCards,
    ProductCard,
    ...components,
  };
}
