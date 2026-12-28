import { clean } from './outgoing.ts';

type Options = { endpoint: string; transformRequest: typeof clean };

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
      transformRequest: clean
    });
  document.head.append(script);
}
