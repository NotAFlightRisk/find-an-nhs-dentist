import { summary } from '#lib/council.ts';
import { addMonths, month } from '#lib/format.ts';
import { councils } from '#lib/server/data.ts';
import { SITE } from '#lib/site.ts';
import { xml } from '#lib/xml.ts';

export const prerender = true;
export const entries = () => councils.map(({ slug }) => ({ slug }));

export function GET({ params }) {
  const council = councils.find(({ slug }) => slug === params.slug)!;
  const name = xml(council.name);
  const link = `${SITE}/council/${council.slug}`;

  const items = council.months.toReversed().map((figures) => {
    const now = month(figures.month);
    const text =
      figures.rose || figures.fell
        ? `Between ${month(addMonths(figures.month, -6))} and ${now}, ${summary(figures)}`
        : 'None of the practices has a change figure for these six months.';
    return `<item>
<title>NHS dentist changes in ${name}, ${now}</title>
<link>${link}</link>
<guid isPermaLink="false">${link}#${figures.month}</guid>
<description>${text}</description>
</item>`;
  });

  return new Response(`<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
<title>NHS dentist changes in ${name}</title>
<link>${link}</link>
<atom:link href="${link}/feed.xml" rel="self" type="application/rss+xml" />
<description>Monthly changes in published adult patient counts at practices in ${name}.</description>
<language>en-gb</language>
${items.join('\n')}
</channel>
</rss>
`);
}
