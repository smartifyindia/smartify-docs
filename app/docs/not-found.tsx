import { NotFoundContent } from '@/components/not-found';

// Rendered inside the docs layout, so the logo, sidebar and search stay available.
export default function NotFound() {
  return <div className="flex-1 [grid-area:main]"><NotFoundContent /></div>;
}
