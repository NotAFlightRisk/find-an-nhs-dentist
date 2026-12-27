import { site } from '#lib/server/data.ts';

export const load = () => ({ ringFirst: site.ringFirst, ...site.backtest });
