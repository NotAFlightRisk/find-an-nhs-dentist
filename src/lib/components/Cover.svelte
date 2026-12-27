<script lang="ts">
  import type { Snippet } from 'svelte';

  let { large = false, children }: { large?: boolean; children: Snippet } = $props();
</script>

<div class={['cover', { large }]}>
  <div class="inner">{@render children()}</div>
</div>

<style>
  .cover {
    background: var(--panel);
    overflow-x: clip;
  }

  .inner {
    position: relative;
    display: grid;
    gap: var(--space-4);
    align-content: start;
    justify-items: start;
    max-width: var(--page);
    margin: 0 auto;
    padding: var(--space-5) var(--gutter) var(--space-6);

    > :global(p) {
      max-width: var(--measure);
    }
  }

  @media (min-width: 56rem) {
    .cover {
      background: var(--leaflet);
      overflow: clip;
    }

    .large .inner {
      min-height: min(44rem, 100svh - 9rem);
      padding-top: var(--space-6);
    }
  }
</style>
