const MONTHS = [
  'January',
  'February',
  'March',
  'April',
  'May',
  'June',
  'July',
  'August',
  'September',
  'October',
  'November',
  'December'
];

export const number = (value: number) => value.toLocaleString('en-GB');

/** 2026-09 to September 2026 */
export function month(yyyymm: string) {
  const [year, index] = yyyymm.split('-');
  return `${MONTHS[Number(index) - 1]} ${year}`;
}

/** 2026-06-30 to 30 June 2026 */
export const day = (date: string) => `${Number(date.slice(8))} ${month(date.slice(0, 7))}`;

export function addMonths(yyyymm: string, months: number) {
  const [year, index] = yyyymm.split('-').map(Number);
  const total = year * 12 + index - 1 + months;
  return `${Math.floor(total / 12)}-${String((total % 12) + 1).padStart(2, '0')}`;
}

/** 0.0512 to 5.1, and 0.1234 to 12 */
export function percent(change: number) {
  const size = Math.abs(change) * 100;
  return size < 9.95 ? size.toFixed(1).replace('.0', '') : number(Math.round(size));
}

/** "1 practice", "2 practices" */
export const many = (count: number, one: string, more = `${one}s`) =>
  `${number(count)} ${count === 1 ? one : more}`;

const GLUE = '\u{2060}';

/** Stops "56-58" from splitting over two lines */
export const unbroken = (text: string) => text.replace(/(\d)-(\d)/g, `$1${GLUE}-${GLUE}$2`);
/** Lowercase, strip accents, and drop punctuation so search ignores it: "St. Helens" -> "st helens", "King's Lynn" -> "kings lynn". */
export function normaliseSearchText(value: string): string {
  return value
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/['\u2019]/g, '')
    .replace(/[^a-z0-9]+/g, ' ')
    .trim();
}
