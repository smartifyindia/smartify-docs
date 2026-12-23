import { createMDX } from 'fumadocs-mdx/next';

const withMDX = createMDX();

/** @type {import('next').NextConfig} */
const config = {
  reactStrictMode: true,
  images: {
    unoptimized: true,
  },
  async headers() {
    return [{
      source: '/:path*',
      headers: [{ key: 'Link', value: [
        '<https://docs.smartify.in/sitemap.xml>; rel="sitemap"; type="application/xml"',
        '<https://docs.smartify.in/llms.txt>; rel="describedby"; type="text/plain"',
        '<https://docs.smartify.in/.well-known/api-catalog>; rel="api-catalog"; type="application/linkset+json"',
      ].join(', ') }],
    }];
  },
  async redirects() {
    const categories = [
      'switches', 'panels', 'retrofit', 'sensors',
      'gateways', 'ir-blasters', 'led-controllers',
    ];
    const topLevel = [
      'getting-started', 'why-smartify', 'support', 'warranty',
    ];
    const permanent = (source, destination) => ({ source, destination, permanent: true });

    // Product pages moved under /docs/products. Send both older forms
    // (/panels/... and /docs/panels/...) straight to the current page.
    return [
      ...['', '/docs'].flatMap((prefix) => [
        ...topLevel.map((slug) => permanent(`${prefix}/${slug}`, `/docs/products/${slug}`)),
        ...categories.flatMap((slug) => [
          permanent(`${prefix}/${slug}`, `/docs/products/${slug}`),
          permanent(`${prefix}/${slug}/:product`, `/docs/products/${slug}/:product`),
        ]),
      ]),
      permanent('/for-installers', '/docs/for-installers'),
      permanent('/for-installers/:page', '/docs/for-installers/:page'),
    ];
  },
};

export default withMDX(config);
