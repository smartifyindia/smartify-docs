import { searchDocs } from '@/lib/search';

export async function GET(request: Request) {
  const params = new URL(request.url).searchParams;
  const query = params.get('query');
  if (!query) return Response.json([]);
  return Response.json(await searchDocs(query, {
    tag: params.get('tag')?.split(','),
    locale: params.get('locale') ?? undefined,
  }));
}
