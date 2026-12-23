import type { ReactNode } from 'react';
import Link from 'fumadocs-core/link';
import { webImage } from '@/lib/web-images';

/** Photo and key facts at the top of a product page. Layout lives in globals.css. */
export function ProductHeader({ children }: { children: ReactNode }) {
  return <div className="product-header">{children}</div>;
}

export function ProductCards({ children }: { children: ReactNode }) {
  return <div className="not-prose my-6 grid gap-3 sm:grid-cols-2">{children}</div>;
}

export function ProductCard({ href, title, image, children }: {
  href: string;
  title: string;
  image?: string;
  children?: ReactNode;
}) {
  return (
    <Link
      href={href}
      className="flex items-center gap-4 rounded-xl border bg-fd-card p-3 transition-colors hover:border-(--color-primary) focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-(--color-primary)"
    >
      {/* Product photos have white or clear backgrounds, so the plate stays white in dark mode. */}
      <span className="flex size-20 shrink-0 items-center justify-center overflow-hidden rounded-lg border bg-white">
        {image && (
          // eslint-disable-next-line @next/next/no-img-element
          <img src={webImage(image)?.thumb ?? image} alt="" loading="lazy" className="size-full object-contain p-1" />
        )}
      </span>
      <span className="min-w-0">
        <span className="block font-semibold text-fd-foreground">{title}</span>
        <span className="mt-0.5 block text-sm leading-snug text-fd-muted-foreground [&_p]:m-0">{children}</span>
      </span>
    </Link>
  );
}
