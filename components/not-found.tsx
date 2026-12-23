import Link from 'next/link';
import { DocsSearch } from '@/components/docs-search';

const links = [
  ['/docs/products', 'All products'],
  ['/docs/for-installers', 'Installation guides'],
  ['/docs/for-installers/pairing-and-reset', 'Pairing and reset'],
  ['/docs/products/support', 'Contact support'],
];

export function NotFoundContent() {
  return (
    <main className="mx-auto w-full max-w-2xl px-6 py-16">
      <h1 className="text-3xl font-semibold tracking-tight">This page does not exist</h1>
      <p className="mt-3 text-fd-muted-foreground">
        The link may be old or mistyped. Search for the product, or start from one of these pages.
      </p>
      <DocsSearch />
      <ul className="grid gap-2 sm:grid-cols-2">
        {links.map(([href, label]) => (
          <li key={href}>
            <Link href={href} className="font-medium text-fd-primary underline underline-offset-4">{label}</Link>
          </li>
        ))}
      </ul>
    </main>
  );
}
