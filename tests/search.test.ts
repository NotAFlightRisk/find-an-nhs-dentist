import { expect, test } from 'vitest';
import { arrange, byDistance, type Found } from '#lib/search.ts';

let miles = 0;
const practice = (name: string, details: Partial<Found> = {}): Found => ({
  code: name,
  name,
  address: '',
  page: '',
  miles: (miles += 0.1),
  adults: 1000,
  change: 0,
  reason: null,
  count: null,
  under2s: null,
  ...details
});
const names = (groups: ReturnType<typeof arrange>) =>
  groups.map(({ group, practices }) => [group, practices.map(({ name }) => name).join(' ')]);

const near = [
  practice('flat'),
  practice('up4', { change: 0.04 }),
  practice('shared', { change: null, reason: 'shared' }),
  practice('up9', { change: 0.09, under2s: { count: 3, hidden: true } }),
  practice('down', { change: -0.2, under2s: { count: 40, hidden: false } }),
  practice('also-flat', { under2s: { count: 40, hidden: false } })
];

test('puts the biggest rises first, then whoever is nearer', () => {
  expect(names(arrange(near, 'change', true))).toEqual([
    ['first', 'up9'],
    ['rest', 'up4 flat also-flat down'],
    ['unranked', 'shared']
  ]);
});

test('never says to ring more than three first', () => {
  const rising = [0.05, 0.3, 0.06, 0.2].map((change) => practice(`up${change * 100}`, { change }));
  expect(names(arrange(rising, 'change', true))).toEqual([
    ['first', 'up30 up20 up6'],
    ['rest', 'up5']
  ]);
});

test("doesn't say to ring anybody first if nobody's up 5%, or the backtest says not to", () => {
  const slow = near.filter(({ name }) => name !== 'up9');
  expect(names(arrange(slow, 'change', true))[0]).toEqual(['all', 'up4 flat also-flat down']);
  expect(names(arrange(near, 'change', false))[0][0]).toBe('all');
});

test('sorts the same practices by distance', () => {
  expect(names(arrange(near, 'distance', true))).toEqual([
    ['distance', 'flat up4 shared up9 down also-flat']
  ]);
});

test('sorts by under-2s seen, with anybody unknown underneath', () => {
  expect(names(arrange(near, 'under2s', true))).toEqual([
    ['under2s', 'down also-flat up9'],
    ['unknown', 'flat up4 shared']
  ]);
});

test('measures in miles, from tens of metres', () => {
  const found = byDistance(
    {
      code: ['V000001', 'V000002'],
      name: ['Far', 'Near'],
      address: ['', ''],
      page: ['far', 'near'],
      at: [
        [1000, 1322],
        [1000, 1161]
      ],
      adults: [1, 1],
      change: [0, 0],
      reason: [null, null],
      count: [null, null],
      under2s: [null, [2, true]]
    },
    [1000, 1000]
  );
  expect(found.map(({ name, miles }) => [name, miles.toFixed(1)])).toEqual([
    ['Near', '1.0'],
    ['Far', '2.0']
  ]);
  expect(found[0].page).toBe(
    'https://www.nhs.uk/services/dentist/near/V000002/contact-details-and-opening-times'
  );
  expect(found[1].page).toBe(
    'https://www.nhs.uk/services/dentist/far/V000001/contact-details-and-opening-times'
  );
  expect(found[0].under2s).toEqual({ count: 2, hidden: true });
});
