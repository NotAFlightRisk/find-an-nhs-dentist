<script lang="ts">
  import { page } from '$app/state';
  import Cover from '#lib/components/Cover.svelte';
  import { NAME } from '#lib/site.ts';

  const lost = $derived(page.status === 404);
  const title = $derived(lost ? 'Page not found' : 'Something went wrong');
</script>

<svelte:head>
  <title>{title} | {NAME}</title>
  <meta name="robots" content="noindex" />
</svelte:head>

<Cover>
  <h1>{title}</h1>
  <p>{lost ? "That page isn't here." : "This page couldn't load. Try again later."}</p>
  <a class="button" href="/">Back to the search</a>
</Cover>
