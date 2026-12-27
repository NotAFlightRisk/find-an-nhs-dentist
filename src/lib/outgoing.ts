/** What's searched for never leaves the browser, so it's taken out of anything that does */
const POSTCODE = /\b[a-z]{1,2}\d[a-z\d]?((%20|\W)*\d[a-z]{2})?\b/gi;

export const withoutSearch = (address: string) => address.split(/[?#]/)[0];

export const withoutPostcodes = (text: string) => text.replace(POSTCODE, '[postcode]');
