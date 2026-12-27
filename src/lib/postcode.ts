/** "ls6 3ab" to ["LS6", "3AB"], and "ls6" to ["LS6", ""] */
export function parsePostcode(text: string): [outcode: string, inward: string] | null {
  const plain = text
    .toUpperCase()
    .replace(/%20|[^A-Z0-9]+/g, ' ')
    .trim();
  const match = /^([A-Z]{1,2}\d[A-Z\d]?) ?(\d[A-Z]{2})?$/.exec(plain);
  return match && [match[1], match[2] ?? ''];
}
