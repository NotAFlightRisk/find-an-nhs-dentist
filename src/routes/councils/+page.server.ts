import { councils } from '#lib/server/data.ts';

export function load() {
  const listed = councils.map(({ name, slug, practices }) => ({
    name,
    slug,
    count: practices.length
  }));
  const letters = Object.groupBy(listed, ({ name }) => name[0]);
  return {
    letters: Object.entries(letters).map(([letter, councils = []]) => ({ letter, councils }))
  };
}
