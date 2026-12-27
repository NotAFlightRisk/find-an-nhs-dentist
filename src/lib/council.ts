import { many, number } from './format.ts';
import type { CouncilMonth } from './types.ts';

/** The one-line summary, shared by a council's page and its feed */
export function summary({ rose, fell, up, down }: CouncilMonth) {
  return (
    `the rolling adult count rose at ${many(rose, 'practice')} and fell at ${number(fell)}. ` +
    `Across them, counts rose by ${many(up, 'adult')} and fell by ${number(down)}.`
  );
}
