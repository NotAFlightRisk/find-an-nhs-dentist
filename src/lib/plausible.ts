import { withoutSearch } from './outgoing.ts';

type Payload = { u: string };
type Options = { endpoint: string; transformRequest: (payload: Payload) => Payload };

declare global {
  interface Window {
    plausible: { init(options: Options): void };
  }
}

export function loadPlausible(src: string = import.meta.env.PUBLIC_PLAUSIBLE_SCRIPT) {
  if (!src) return;
  const script = Object.assign(document.createElement('script'), { src, async: true });
  script.onload = () =>
    window.plausible.init({
      endpoint: new URL('/api/event', src).href,
      transformRequest: (payload) => ({ ...payload, u: withoutSearch(payload.u) })
    });
  document.head.append(script);
}
