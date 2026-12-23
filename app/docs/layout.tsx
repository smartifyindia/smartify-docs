import type { ReactNode } from 'react';
import { DocsLayout } from 'fumadocs-ui/layouts/docs';
import { source } from '@/lib/source';
import Image from 'next/image';
import { LayoutGrid, Cable, Zap } from 'lucide-react';

function TabIcon({ children, bg }: { children: ReactNode; bg: string }) {
  return (
    <div
      className="flex size-9 md:size-5 items-center justify-center rounded-lg shadow-sm ring-1 ring-black/5 dark:ring-white/10"
      style={{ background: bg }}
    >
      {children}
    </div>
  );
}

const tabIcons: Record<string, ReactNode> = {
  Products: (
    <TabIcon bg="linear-gradient(135deg, #0FABBB 0%, #0d8f9e 100%)">
      <LayoutGrid className="size-5 md:size-3 text-white" />
    </TabIcon>
  ),
  'Installation Guides': (
    <TabIcon bg="linear-gradient(135deg, #f59e0b 0%, #d97706 100%)">
      <Cable className="size-5 md:size-3 text-white" />
    </TabIcon>
  ),
  'Smartify Pro': (
    <TabIcon bg="linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%)">
      <Zap className="size-5 md:size-3 text-white" />
    </TabIcon>
  ),
};

export default function Layout({ children }: { children: ReactNode }) {
  return (
    <DocsLayout
      tree={source.pageTree}
      nav={{
        title: (
          <>
            <Image src="/smartify-logo.svg" alt="Smartify" width={126} height={28} className="h-7 w-auto dark:hidden" priority />
            <Image src="/smartify-logo-white.svg" alt="Smartify" width={126} height={28} className="hidden h-7 w-auto dark:block" />
          </>
        ),
        url: '/docs',
      }}
      sidebar={{
        tabs: {
          transform: (option, node) => ({
            ...option,
            icon: tabIcons[String(node.name)] ?? option.icon,
          }),
        },
      }}
    >
      {children}
    </DocsLayout>
  );
}
