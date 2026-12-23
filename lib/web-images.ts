import manifest from './web-images.json';

interface WebImage {
  width: number;
  height: number;
  thumb: string;
  page: string;
  zoom: string;
}

const images = manifest as Record<string, WebImage>;

/**
 * Small WebP copies of a catalogue photo, for display on docs pages.
 *
 * Content keeps pointing at the original `/images/*.png`, which other Smartify apps
 * and the Markdown pages for agents also use. A photo without copies (run
 * `npm run images`) returns undefined and the page shows the PNG itself.
 */
export function webImage(src: unknown) {
  if (typeof src !== 'string' || !src.startsWith('/images/')) return undefined;
  const image = images[decodeURIComponent(src.slice('/images/'.length))];
  if (!image) return undefined;
  const url = (file: string) => `/images-web/${file}`;
  return { width: image.width, height: image.height, thumb: url(image.thumb), page: url(image.page), zoom: url(image.zoom) };
}
