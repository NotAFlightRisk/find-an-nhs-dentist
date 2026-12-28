<script lang="ts">
  import { NAME } from '../site.ts';
  import Tooth from './Tooth.svelte';

  let { path }: { path: string } = $props();

  const links = [
    { href: '/councils', label: 'Councils', on: ['/councils', '/council/'] },
    { href: '/about', label: 'About', on: ['/about', '/checks', '/data'] }
  ];

  // What comes after the # is somebody's postcode, so this leaves it be
  function skip(event: MouseEvent) {
    event.preventDefault();
    document.getElementById('main')!.focus();
  }
</script>

<header>
  <a class="skip" href="#main" onclick={skip}>Skip to main content</a>
  <div class="inner">
    <a class="home" href="/"><Tooth />{NAME}</a>
    <nav>
      {#each links as { href, label, on } (href)}
        <a {href} aria-current={on.some((start) => path.startsWith(start)) ? 'page' : undefined}>
          {label}
        </a>
      {/each}
    </nav>
  </div>
</header>

<style>
  header {
    background: var(--panel);

    @media (min-width: 56rem) {
      background: var(--leaflet);
    }
  }

  .inner {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0 var(--space-4);
    max-width: var(--page);
    margin: 0 auto;
    padding: var(--space-3) var(--gutter);
  }

  a {
    display: inline-flex;
    align-items: center;
    min-height: 2.75rem;
    font-weight: 600;
    text-decoration: none;

    &:hover {
      text-decoration: underline;
      text-decoration-thickness: 3px;
    }
  }

  .home {
    gap: var(--space-2);
    font-size: clamp(1.0625rem, 0.9rem + 0.8vw, 1.25rem);
    font-weight: 800;
    letter-spacing: -0.02em;
  }

  nav {
    display: flex;
    gap: clamp(var(--space-3), 2vw, var(--space-5));

    [aria-current] {
      position: relative;

      &::after {
        content: '';
        position: absolute;
        inset: auto 0 0;
        height: 0.5rem;
        background: var(--paste);
        border: 2px solid var(--text);
        border-radius: 99rem;
      }
    }
  }

  .skip {
    position: absolute;
    left: var(--gutter);
    z-index: 1;
    padding: 0 var(--space-4);
    background: var(--text);
    color: var(--surface);

    &:not(:focus-visible) {
      clip-path: inset(50%);
    }
  }
</style>
