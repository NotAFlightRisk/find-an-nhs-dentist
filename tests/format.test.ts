import { expect, test } from 'vitest';
import { summary } from '#lib/council.ts';
import { addMonths, day, month, normaliseSearchText, percent } from '#lib/format.ts';

test('writes dates out', () => {
  expect(month('2026-09')).toBe('September 2026');
  expect(day('2026-06-30')).toBe('30 June 2026');
});

test('counts months across a new year', () => {
  expect(addMonths('2026-09', -9)).toBe('2025-12');
  expect(addMonths('2026-12', 1)).toBe('2027-01');
});

test.each([
  [0.0512, '5.1'],
  [0.05, '5'],
  [-0.0331, '3.3'],
  [0.0996, '10'],
  [12.5, '1,250']
])('writes %d as %s%', (change, text) => {
  expect(percent(change)).toBe(text);
});

test("sums up a council's month", () => {
  const figures = { month: '2026-09', practices: 3, rose: 1, fell: 2, up: 1200, down: 1, left: 0 };
  expect(summary(figures)).toBe(
    'the rolling adult count rose at 1 practice and fell at 2. ' +
      'Across them, counts rose by 1,200 adults and fell by 1.'
  );
});

test.each([
  ['St. Helens', 'st helens'],
  ['st helens', 'st helens'],
  ["King's Lynn and West Norfolk", 'kings lynn and west norfolk'],
  ['king\u2019s', 'kings'],
  ['bath & north', 'bath and north'],
  ['  Newcastle-under-Lyme  ', 'newcastle under lyme'],
  ['Café', 'cafe']
])('normalises %s for search', (input, expected) => {
  expect(normaliseSearchText(input)).toBe(expected);
});
