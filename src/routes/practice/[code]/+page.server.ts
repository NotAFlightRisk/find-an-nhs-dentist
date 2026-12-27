import { error } from '@sveltejs/kit';
import { practices, site } from '#lib/server/data.ts';

export const entries = () => Object.keys(practices).map((code) => ({ code }));

export function load({ params }) {
  const practice = practices[params.code];
  if (!practice) error(404);
  const { month, sixAgo, since, april, released } = site;
  const others = practice.sharedWith.map((code) => practices[code]);
  return {
    practice,
    others: others.map(({ code, name, address }) => ({ code, name, address })),
    month,
    sixAgo,
    since,
    april,
    released
  };
}
