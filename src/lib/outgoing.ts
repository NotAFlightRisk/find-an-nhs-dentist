/** What's searched for never leaves the browser, so it's taken out of anything that does */
const POSTCODE = /\b[a-z]{1,2}\d[a-z\d]?((%20|\W)*\d[a-z]{2})?\b/gi;

export const withoutSearch = (address: string) => address.split(/[?#]/)[0];

export const withoutPostcodes = (text: string) => text.replace(POSTCODE, '[postcode]');

/** Both of those, on every bit of text in an event */
export const clean = <Event>(event: Event): Event =>
  JSON.parse(JSON.stringify(event), (_, value) =>
    typeof value === 'string' ? withoutPostcodes(withoutSearch(value)) : value
  );
