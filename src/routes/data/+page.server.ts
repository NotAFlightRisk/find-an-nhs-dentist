import { site } from '#lib/server/data.ts';

export const load = () => ({ month: site.month, bytes: site.csvBytes });
