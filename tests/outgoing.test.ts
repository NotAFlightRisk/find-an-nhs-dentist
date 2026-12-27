import { expect, test } from 'vitest';
import { withoutPostcodes, withoutSearch } from '#lib/outgoing.ts';

test('drops anything after a # or a ?', () => {
  expect(withoutSearch('https://dentist.peng.ly/#LS63AB')).toBe('https://dentist.peng.ly/');
  expect(withoutSearch('https://dentist.peng.ly/?q=LS6#x')).toBe('https://dentist.peng.ly/');
});

test.each(['LS6 3AB', 'ls63ab', 'LS6', 'SW1A 1AA', '#LS6%203AB', '/search/ls6.json'])(
  'hides %s',
  (text) => {
    expect(withoutPostcodes(`Couldn't load ${text} today`)).not.toMatch(/ls6|3ab|sw1|1aa/i);
  }
);

test('leaves everything else in an error alone', () => {
  const text = "Cannot read properties of undefined (reading 'at')";
  expect(withoutPostcodes(text)).toBe(text);
});
