import { readFileSync } from 'node:fs';
import type { Council, Practice, Site } from '../types.ts';

const read = <T>(name: string): T => JSON.parse(readFileSync(`.data/${name}.json`, 'utf8'));

export const site = read<Site>('site');
export const practices = read<Record<string, Practice>>('practices');
export const councils = read<Council[]>('councils');
