import { councils, practices } from '#lib/server/data.ts';
import { SITE } from '#lib/site.ts';

export const prerender = true;

export function GET() {
  const paths = [
    '/',
    '/councils',
    '/about',
    '/checks',
    '/data',
    ...councils.map(({ slug }) => `/council/${slug}`),
    ...Object.keys(practices).map((code) => `/practice/${code}`)
  ];
  const urls = paths.map((path) => `<url><loc>${SITE}${path}</loc></url>`).join('\n');
  return new Response(`<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${urls}
</urlset>
`);
}
