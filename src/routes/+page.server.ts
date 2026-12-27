import { site } from '#lib/server/data.ts';

export const load = () => ({
  month: site.month,
  sixAgo: site.sixAgo,
  released: site.released,
  ringFirst: site.ringFirst
});
