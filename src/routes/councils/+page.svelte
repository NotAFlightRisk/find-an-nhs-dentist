<script lang="ts">
  import Cover from '#lib/components/Cover.svelte';
  import Meta from '#lib/components/Meta.svelte';
  import { many, normaliseSearchText } from '#lib/format.ts';

  let { data } = $props();
  let filter = $state('');

  const wanted = $derived(normaliseSearchText(filter));
  const letters = $derived(
    data.letters
      .map(({ letter, councils }) => ({
        letter,
        councils: councils.filter(({ name }) => normaliseSearchText(name).includes(wanted))
      }))
      .filter(({ councils }) => councils.length)
  );
</script>

<Meta
  title="NHS dentists by council | Find an NHS Dentist"
  description="See changes in published NHS patient counts at dental practices in each council area in England."
  path="/councils"
/>

<Cover>
  <h1>NHS dentists by council</h1>
  <p>
    Choose a council area to see the practices with the largest changes in rolling adult counts.
  </p>
  <label for="filter">Filter councils</label>
  <input id="filter" type="search" bind:value={filter} autocomplete="off" />
</Cover>

<div class="letters">
  {#each letters as { letter, councils } (letter)}
    <section>
      <h2>{letter}</h2>
      <ul>
        {#each councils as { name, slug, count } (slug)}
          <li>
            <a href="/council/{slug}"><b>{name}</b> <span>{many(count, 'practice')}</span></a>
          </li>
        {/each}
      </ul>
    </section>
  {:else}
    <p role="status">No councils match that search.</p>
  {/each}
</div>

<style>
  label {
    font-weight: 700;
  }

  input {
    width: min(24rem, 100%);
    height: var(--touch);
    margin-top: calc(var(--space-2) * -1);
    padding: 0 var(--space-4);
    background: var(--surface);
    border: 2px solid var(--text);
    border-radius: var(--radius);
  }

  .letters {
    display: grid;
    gap: var(--space-6);
    padding-block: var(--space-6);
  }

  section {
    display: grid;
    gap: var(--space-3);
  }

  ul {
    columns: 18rem auto;
    column-gap: var(--space-6);
  }

  li {
    break-inside: avoid;
  }

  a {
    display: block;
    padding-block: var(--space-3);
    text-decoration: none;

    &:hover b {
      text-decoration-thickness: 3px;
    }
  }

  b {
    text-decoration: underline 1px;
  }

  span {
    display: inline-block;
    color: var(--text-muted);
    font-size: var(--step--1);
  }

  @media (min-width: 56rem) {
    section {
      grid-template-columns: 5rem minmax(0, 1fr);
    }
  }
</style>
