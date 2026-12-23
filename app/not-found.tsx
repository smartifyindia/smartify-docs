import Image from 'next/image';
import Link from 'next/link';
import { NotFoundContent } from '@/components/not-found';

export default function NotFound() {
  return (
    <>
      <header className="mx-auto max-w-2xl px-6 pt-8">
        <Link href="/docs/products" className="inline-block">
          <Image src="/smartify-logo.svg" alt="Smartify docs" width={126} height={28} className="h-7 w-auto dark:hidden" />
          <Image src="/smartify-logo-white.svg" alt="Smartify docs" width={126} height={28} className="hidden h-7 w-auto dark:block" />
        </Link>
      </header>
      <NotFoundContent />
    </>
  );
}
