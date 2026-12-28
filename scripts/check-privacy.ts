// Searches the built site for a postcode, breaks it, and reads everything that tries to leave
import assert from 'node:assert/strict';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { extname, join } from 'node:path';
import { chromium, type Request } from 'playwright-core';

const SITE = JSON.parse(readFileSync('package.json', 'utf8')).homepage;
const {
  PUBLIC_PLAUSIBLE_SCRIPT: tracker,
  PUBLIC_SENTRY_DSN: dsn,
  CHROME: executablePath
} = process.env;
assert(tracker && dsn, 'Build and run this with PUBLIC_PLAUSIBLE_SCRIPT and PUBLIC_SENTRY_DSN set');

// York Minster, with letters that can't turn up in a random hex id
const POSTCODE = 'YO1 7HH';
const FULL = /yo1\W*7hh|7hh/i;
const PARTIAL = /yo1/i;
const NHS = 'https://www.nhs.uk';

const TYPES: Record<string, string> = {
  '.html': 'text/html',
  '.js': 'text/javascript',
  '.css': 'text/css',
  '.json': 'application/json',
  '.svg': 'image/svg+xml'
};

// Sends the same events as Plausible, with every address just as it is
const TRACKER = `window.plausible = { init({ endpoint, transformRequest }) {
  const send = (n, url) => fetch(endpoint, { method: 'POST', keepalive: true, body: JSON.stringify(
    transformRequest({ n, u: location.href, r: document.referrer, p: { url } })) });
  const push = history.pushState;
  history.pushState = (...args) => { push.apply(history, args); send('pageview'); };
  addEventListener('hashchange', () => send('pageview'));
  addEventListener('submit', () => send('Form: Submission'), true);
  addEventListener('click', ({ target }) => {
    if (target.closest('a')) send('Outbound Link: Click', target.closest('a').href);
  }, true);
  send('pageview');
} };`;

function fromBuild(path: string) {
  const file = [path, `${path}.html`, `${path}/index.html`]
    .map((name) => join('build', decodeURIComponent(name)))
    .find((name) => existsSync(name) && statSync(name).isFile());
  if (!file) return { status: 404, body: '' };
  return { contentType: TYPES[extname(file)], body: readFileSync(file) };
}

const everything = async (request: Request) =>
  [request.url(), ...Object.values(await request.allHeaders()), request.postData()].join('\n');

const browser = await chromium.launch(
  executablePath ? { executablePath, args: ['--no-sandbox'] } : { channel: 'chrome' }
);
const page = await browser.newPage();
const ours: string[] = [];
const stats: string[] = [];
const errors: string[] = [];
const outbound: string[] = [];

// Everybody arrives from another site that puts postcodes in its addresses
await page.addInitScript(
  (value) => Object.defineProperty(document, 'referrer', { value }),
  `https://example.com/near/${POSTCODE}`
);

await page.route('**/*', async (route) => {
  const request = route.request();
  const { origin, pathname } = new URL(request.url());
  if (origin === SITE) {
    ours.push(await everything(request));
    return route.fulfill(fromBuild(pathname));
  }
  if (request.url() === tracker)
    return route.fulfill({ contentType: 'text/javascript', body: TRACKER });
  if (origin === new URL(tracker).origin) stats.push(await everything(request));
  else if (origin === new URL(dsn).origin) errors.push(await everything(request));
  else if (origin === NHS) outbound.push(await everything(request));
  else assert.fail(`Something went to ${origin}`);
  return route.fulfill({
    status: 202,
    headers: { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*' }
  });
});

await page.goto(SITE);
await page.getByRole('textbox').fill(POSTCODE);
await page.getByRole('button', { name: 'Find dentists' }).click();
await page.getByText(`Dentists near ${POSTCODE}`).waitFor();
await page.getByRole('button', { name: 'Show the next 15' }).click();
await page.locator('li h4 a').first().click();
await page.getByRole('link', { name: 'Search near this practice' }).waitFor();
await page.goBack();
await page
  .getByRole('link', { name: /^NHS page/ })
  .first()
  .click();
await page.waitForURL(`${NHS}/**`);
await page.goto(`${SITE}/#YO17HH`);
await page.reload();
await page.getByText(`Dentists near ${POSTCODE}`).waitFor();

const broken = page.waitForRequest((request) => request.url().startsWith(new URL(dsn).origin));
await page.evaluate((postcode) => {
  setTimeout(() => {
    throw new Error(`Fell over looking up ${postcode} and yo1`);
  });
  setTimeout(() => Promise.reject({ postcode, place: 'yo1' }), 50);
  setTimeout(() => Promise.reject(`Nothing at ${postcode}`), 100);
}, POSTCODE);
await broken;
await page.waitForTimeout(500);
await browser.close();

for (const event of ['pageview', 'Form: Submission', 'Outbound Link: Click'])
  assert(
    stats.some((sent) => sent.includes(event)),
    `Plausible never got a "${event}"`
  );
assert(errors.length > 2, `Only ${errors.length} errors went out`);
assert(outbound.length, 'Nobody made it to an NHS page');
for (const sent of ours) assert.doesNotMatch(sent, FULL, 'A full postcode went to our host');
for (const sent of [...stats, ...errors, ...outbound]) {
  assert.doesNotMatch(sent, FULL, 'A full postcode left the browser');
  assert.doesNotMatch(sent, PARTIAL, 'Part of a postcode left the browser');
}
assert(
  ours
    .filter((sent) => PARTIAL.test(sent))
    .every((sent) => sent.startsWith(`${SITE}/search/yo1.json`)),
  'Part of a postcode went somewhere other than its own search file'
);
console.log(
  `${ours.length} requests, ${stats.length} events and ${errors.length} errors, no postcodes`
);
