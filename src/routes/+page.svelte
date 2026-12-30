<script lang="ts">
  import { tick, untrack } from 'svelte';
  import type { Snapshot } from '@sveltejs/kit';
  import { page } from '$app/state';
  import Cover from '#lib/components/Cover.svelte';
  import Meta from '#lib/components/Meta.svelte';
  import PostcodeForm from '#lib/components/PostcodeForm.svelte';
  import Results from '#lib/components/Results.svelte';
  import Toothbrush from '#lib/components/Toothbrush.svelte';
  import { parsePostcode } from '#lib/postcode.ts';
  import { search, type Found, type Sort } from '#lib/search.ts';

  let { data } = $props();

  let typed = $state('');
  let place = $state('');
  let found: Found[] | null = $state(null);
  let problem = $state('');

  type View = { sort: Sort; bands: number; top: number };
  let view: View = $state({ sort: 'change', bands: 1, top: 0 });

  /** Puts somebody who's come back from a practice where they were */
  async function settle() {
    await tick();
    if (found && view.top) scrollTo(0, view.top);
  }

  export const snapshot: Snapshot<View> = {
    capture: () => ({ ...view, top: scrollY }),
    restore: (left) => {
      view = left;
      settle();
    }
  };

  async function run(hash: string) {
    const postcode = parsePostcode(hash);
    if (hash && !postcode) return;
    const mine = postcode ? postcode.join(' ').trim() : '';
    if (!mine && !untrack(() => place)) return;
    typed = place = mine;
    found = null;
    problem = '';
    view = { sort: 'change', bands: 1, top: 0 };
    if (!postcode) return;

    try {
      const practices = await search(...postcode);
      if (mine !== place) return;
      found = practices;
      if (!found) problem = `We couldn't find ${place} in England. Try just the first half.`;
      settle();
    } catch {
      if (mine === place) problem = "The practice files didn't load. Try again.";
    }
  }

  $effect(() => void run(page.url.hash));
</script>

<Meta
  title="Find an NHS Dentist near you"
  description="Find NHS dentists near you in England and see how their adult patient counts have changed over six months."
  path="/"
/>

<Cover large={!found}>
  <h1 class={{ 'visually-hidden': found }}>Find an NHS dentist</h1>
  {#if !found}
    <p class="intro">
      Enter a postcode to see nearby NHS dental practices and their published patient counts. This
      can't tell you who's accepting new NHS patients.
    </p>
  {/if}
  <PostcodeForm bind:value={typed} {problem} />
  <p role="status">{place && !found && !problem ? 'Finding nearby practices...' : ''}</p>
  {#if !found}<div class="brush"><Toothbrush /></div>{/if}
</Cover>

{#if found}
  {#key place}
    <Results {found} {place} {...data} bind:sort={view.sort} bind:bands={view.bands} />
  {/key}
{/if}

<style>
  h1 {
    max-width: 9ch;
    font-size: var(--step-5);
    line-height: 0.95;
    letter-spacing: -0.04em;
  }

  .intro {
    max-width: 34rem;
    margin-block: var(--space-2);
    font-size: var(--step-1);
  }

  [role='status']:empty {
    display: none;
  }

  .brush {
    width: calc(100% + var(--gutter));
    margin-block: var(--space-5) calc((var(--space-6) + 2.25rem) * -1);

    @media (min-width: 56rem) {
      position: absolute;
      top: 4rem;
      left: calc(100% - 11rem);
      width: 62rem;
      margin: 0;
      transform: rotate(90deg) scaleY(-1);
      transform-origin: top left;
    }
  }
</style>
