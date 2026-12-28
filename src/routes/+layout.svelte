<script lang="ts">
  import '@fontsource-variable/atkinson-hyperlegible-next';
  import '../app.css';
  import { page } from '$app/state';
  import Footer from '#lib/components/Footer.svelte';
  import Masthead from '#lib/components/Masthead.svelte';

  let { children } = $props();
</script>

<Masthead path={page.url.pathname} />
<main id="main" tabindex="-1">
  {@render children()}
</main>
<Footer />

<style>
  main {
    flex: 1;

    &:focus {
      outline: none;
    }

    > :global(:not(.cover)) {
      max-width: var(--page);
      margin-inline: auto;
      padding-inline: var(--gutter);
    }
  }
</style>
