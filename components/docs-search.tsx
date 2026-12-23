'use client';

import { Search } from 'lucide-react';
import { useSearchContext } from 'fumadocs-ui/contexts/search';

/** Large search field that opens the site search dialog. */
export function DocsSearch() {
  const { setOpenSearch } = useSearchContext();
  return (
    <button
      type="button"
      onClick={() => setOpenSearch(true)}
      className="not-prose my-6 flex w-full items-center gap-3 rounded-xl border bg-fd-card px-4 py-3.5 text-start text-fd-muted-foreground transition-colors hover:border-(--color-primary) focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-(--color-primary)"
    >
      <Search className="size-5 shrink-0 text-fd-primary" aria-hidden />
      Search by product or task, such as TOQ 4T or factory reset
    </button>
  );
}
