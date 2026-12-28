import { captureException, init } from '@sentry/browser';
import { withoutPostcodes, withoutSearch } from './outgoing.ts';

// hooks.client.ts catches errors itself, Bugsink has no use for sessions, and crumbs hold urls
const skip = ['GlobalHandlers', 'BrowserApiErrors', 'BrowserSession', 'Breadcrumbs'];

export function start(dsn: string) {
  init({
    dsn,
    sendClientReports: false,
    dataCollection: { userInfo: false },
    maxBreadcrumbs: 0,
    integrations: (all) => all.filter(({ name }) => !skip.includes(name)),
    beforeSend(event) {
      delete event.extra;
      event.message &&= withoutPostcodes(event.message);
      delete event.request?.headers?.Referer;
      if (event.request?.url) event.request.url = withoutSearch(event.request.url);
      for (const exception of event.exception?.values ?? []) {
        exception.value &&= withoutPostcodes(exception.value);
        for (const frame of exception.stacktrace?.frames ?? [])
          frame.filename &&= withoutSearch(frame.filename);
      }
      return event;
    }
  });
  return captureException;
}
