import { createContentHighlighter, type SortedResult } from 'fumadocs-core/search';
import { createFromSource } from 'fumadocs-core/search/server';
import { source } from '@/lib/source';

/**
 * Site search. The full-text index scores every heading and table cell on its own, so a
 * product name ("toq 4t") used to return rows of the specs table and never the product's
 * page. Pages whose name matches the query are listed first, full-text hits follow.
 */
const fullText = createFromSource(source);

const MAX_PAGE_MATCHES = 8;

// Words people add to a product name to say which part of its page they want.
const TASK_WORDS = new Set([
  'a', 'and', 'connection', 'cutout', 'datasheet', 'diagram', 'factory', 'for', 'guide', 'how',
  'install', 'installation', 'load', 'manual', 'of', 'pair', 'pairing', 'price', 'reset', 'setup', 'size',
  'spec', 'specification', 'specifications', 'specs', 'the', 'to', 'wire', 'wiring',
]);

const PAIRING_WORDS = new Set(['pair', 'pairing', 'reset']);

// "4 gang" is how installers ask for what the catalogue calls a 4-button switch.
const SYNONYMS: Record<string, string> = { gang: 'button', gangs: 'button', buttons: 'button' };

function words(text: string): string[] {
  return (text.toLowerCase().match(/[a-z0-9]+/g) ?? []).map((word) => SYNONYMS[word] ?? word);
}

const compact = (text: string) => text.toLowerCase().replace(/[^a-z0-9+]/g, '');

interface Entry {
  url: string;
  title: string;
  name: string;
  titleWords: string[];
  allWords: string[];
  headings: { id: string; content: string }[];
}

let entries: Entry[] | undefined;

function getEntries(): Entry[] {
  entries ??= source.getPages().filter((page) => page.url !== '/docs').map((page) => {
    const data = page.data as unknown as {
      title: string;
      description?: string;
      structuredData?: { headings: { id: string; content: string }[] };
    };
    const titleWords = words(data.title);
    return {
      url: page.url,
      title: data.title,
      name: compact(data.title),
      titleWords,
      allWords: [...titleWords, ...words(page.url), ...words(data.description ?? '')],
      headings: data.structuredData?.headings ?? [],
    };
  });
  return entries;
}

/** 0 = no match. A full name beats the start of a name, which beats a description match. */
function score(entry: Entry, name: string, terms: string[]): number {
  if (entry.name === name) return 4;
  if (entry.name.startsWith(name)) return 3;
  const has = (list: string[]) => terms.every((term, i) =>
    // The last word may still be half typed.
    list.some((word) => word === term || (i === terms.length - 1 && term.length > 2 && word.startsWith(term))));
  if (has(entry.titleWords)) return 2;
  return has(entry.allWords) ? 1 : 0;
}

function matchPages(query: string): SortedResult[] {
  const rawTerms = query.toLowerCase().split(/\s+/).filter(Boolean);
  const nameTerms = rawTerms.filter((term) => !TASK_WORDS.has(term));
  // "wiring" on its own is the subject, not a qualifier.
  const subject = (nameTerms.length > 0 ? nameTerms : rawTerms).join(' ');
  const name = compact(subject);
  const terms = words(subject);
  if (name.length < 2 || terms.length === 0) return [];

  const matches = getEntries()
    .map((entry) => ({ entry, value: score(entry, name, terms) }))
    .filter((match) => match.value > 0)
    .sort((a, b) => b.value - a.value
      || a.entry.title.localeCompare(b.entry.title, 'en', { numeric: true }))
    .slice(0, MAX_PAGE_MATCHES);

  const { highlight } = createContentHighlighter(query);
  const row = (type: 'page' | 'heading', content: string, url: string): SortedResult =>
    ({ id: url, type, content, contentWithHighlights: highlight(content), url });

  const rows = matches.flatMap(({ entry, value }) => [
    row('page', entry.title, entry.url),
    // For an exact name, offer the sections people come for.
    ...(value === 4 ? entry.headings.filter((heading) => /^(Specifications|Installation|Setup|Placement)/.test(heading.content))
      .map((heading) => row('heading', heading.content, `${entry.url}#${heading.id}`)) : []),
  ]);

  const pairing = getEntries().find((entry) => entry.url === '/docs/for-installers/pairing-and-reset');
  if (pairing && rawTerms.some((term) => PAIRING_WORDS.has(term)) && !rows.some((r) => r.url === pairing.url)) {
    // Right after the best match, or first when only the task was typed.
    const at = matches[0]?.value === 4 ? rows.findIndex((r, i) => i > 0 && r.type === 'page') : 0;
    // "toq 8t reset" goes to the TOQ section, not just the page.
    const range = matches[0]?.entry.titleWords[0];
    const section = pairing.headings.find((heading) => words(heading.content).includes(range));
    rows.splice(at === -1 ? rows.length : at, 0,
      row('page', pairing.title, pairing.url),
      ...(section ? [row('heading', section.content, `${pairing.url}#${section.id}`)] : []));
  }
  return rows;
}

export async function searchDocs(query: string, options?: Parameters<typeof fullText.search>[1]): Promise<SortedResult[]> {
  const pages = matchPages(query);
  const seen = new Set(pages.map((result) => result.url));
  const shown = new Set<string>();
  const rest = (await fullText.search(query, options)).filter((result) => {
    if (seen.has(result.url)) return false;
    // The same cell text repeats across tables ("Pair", "Power on ..."): show it once per page.
    const key = `${result.url.split('#')[0]}\n${result.content}`;
    if (shown.has(key)) return false;
    shown.add(key);
    return true;
  });
  return [...pages, ...rest];
}
