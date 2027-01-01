import { NHS_CONTACT } from './site.ts';
import type { Reason, Under2s } from './types.ts';

/** Tens of metres east and north, which is what the search files are in */
type Point = [east: number, north: number];

/** A column for each thing we know about a practice, which zips up smaller than a row for each */
type Practices = {
  code: string[];
  name: string[];
  address: string[];
  page: string[];
  at: Point[];
  adults: (number | null)[];
  change: (number | null)[];
  reason: (Reason | null)[];
  count: (number | null)[];
  under2s: ([count: number, hidden: boolean] | null)[];
};

export type Found = {
  code: string;
  name: string;
  address: string;
  page: string;
  miles: number;
  adults: number | null;
  change: number | null;
  reason: Reason | null;
  /** How many locations a combined count covers */
  count: number | null;
  under2s: Under2s | null;
};

export type Sort = 'change' | 'distance' | 'under2s';

/** How many practices each search takes, and each "show more" adds */
export const BAND = 15;
/** The rise that gets a practice a label */
export const RISING = 0.05;

const TEN_METRES_A_MILE = 160.9344;
const NHS = 'https://www.nhs.uk/services/dentist';

async function load<T>(file: string): Promise<T | null> {
  const response = await fetch(`/search/${file}.json`);
  if (response.status === 404) return null;
  if (!response.ok) throw new Error(`A search file came back with ${response.status}`);
  return response.json();
}

let practices: Promise<Practices | null> | undefined;

/** The one big file, which can get a head start while somebody's still typing */
export function loadPractices(): Promise<Practices | null> {
  practices ??= load<Practices>('practices').catch((error) => {
    practices = undefined;
    throw error;
  });
  return practices;
}

export function byDistance(practices: Practices, [east, north]: Point): Found[] {
  return practices.code
    .map((code, index) => ({
      code,
      name: practices.name[index],
      address: practices.address[index],
      page: `${NHS}/${practices.page[index]}/${code}${NHS_CONTACT}`,
      miles:
        Math.hypot(practices.at[index][0] - east, practices.at[index][1] - north) /
        TEN_METRES_A_MILE,
      adults: practices.adults[index],
      change: practices.change[index],
      reason: practices.reason[index],
      count: practices.count[index],
      under2s: practices.under2s[index] && {
        count: practices.under2s[index][0],
        hidden: practices.under2s[index][1]
      }
    }))
    .sort((one, other) => one.miles - other.miles);
}

/** Every practice in England, nearest first, or null if there's no such postcode in it */
export async function search(outcode: string, inward: string): Promise<Found[] | null> {
  const [everywhere, postcodes] = await Promise.all([
    loadPractices(),
    load<Record<string, Point>>(outcode.toLowerCase())
  ]);
  const here = postcodes?.[inward];
  return here ? byDistance(everywhere!, here) : null;
}

export type Group = 'first' | 'rest' | 'all' | 'unranked' | 'distance' | 'under2s' | 'unknown';

/** Puts one band of practices in order. They come in nearest first, and ties stay that way */
export function arrange(
  band: Found[],
  sort: Sort,
  ringFirst: boolean
): { group: Group; practices: Found[] }[] {
  const groups: { group: Group; practices: Found[] }[] = [];
  if (sort === 'distance') groups.push({ group: 'distance', practices: band });

  if (sort === 'under2s') {
    const known = band.filter(({ under2s }) => under2s);
    known.sort((one, other) => other.under2s!.count - one.under2s!.count);
    groups.push({ group: 'under2s', practices: known });
    groups.push({ group: 'unknown', practices: band.filter(({ under2s }) => !under2s) });
  }

  if (sort === 'change') {
    const ranked = band.filter(({ reason }) => !reason);
    ranked.sort((one, other) => other.change! - one.change!);
    const rising = ranked.filter(({ change }) => change! >= RISING);
    const first = ringFirst ? ranked.splice(0, Math.min(rising.length, 3)) : [];
    groups.push({ group: 'first', practices: first });
    groups.push({ group: first.length ? 'rest' : 'all', practices: ranked });
    groups.push({ group: 'unranked', practices: band.filter(({ reason }) => reason) });
  }
  return groups.filter(({ practices }) => practices.length);
}
