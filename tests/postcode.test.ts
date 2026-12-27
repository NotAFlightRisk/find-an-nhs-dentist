import { expect, test } from 'vitest';
import { parsePostcode } from '#lib/postcode.ts';

test.each([
  ['LS6 3AB', ['LS6', '3AB']],
  ['ls63ab', ['LS6', '3AB']],
  ['ls6%203ab', ['LS6', '3AB']],
  ['#SW1A1AA', ['SW1A', '1AA']],
  [' m1 ', ['M1', '']],
  ['EC1A', ['EC1A', '']],
  ['B1 1AA', ['B1', '1AA']],
  ['DN55 1PT', ['DN55', '1PT']]
])('reads %s', (typed, parts) => {
  expect(parsePostcode(typed)).toEqual(parts);
});

test.each(['', 'Leeds', 'LS', 'LS6 3', 'LS6 3ABC', '12345', '#main'])(
  "doesn't read %s",
  (typed) => {
    expect(parsePostcode(typed)).toBeNull();
  }
);
