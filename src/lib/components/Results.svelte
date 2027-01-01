<script lang="ts">
  import { day, month as monthName } from '../format.ts';
  import { arrange, BAND, type Found, type Group, type Sort } from '../search.ts';
  import Help from './Help.svelte';
  import Result from './Result.svelte';
  import Stale from './Stale.svelte';

  type Props = {
    found: Found[];
    place: string;
    ringFirst: boolean;
    month: string;
    sixAgo: string;
    released: string;
    sort: Sort;
    /** How many lots of 15 are showing */
    bands: number;
  };
  let {
    found,
    place,
    ringFirst,
    sort = $bindable(),
    bands = $bindable(),
    ...dates
  }: Props = $props();

  const SORTS: { value: Sort; label: string }[] = [
    { value: 'change', label: 'Count change' },
    { value: 'distance', label: 'Distance' },
    { value: 'under2s', label: 'Under-2s' }
  ];
  const HEADINGS: Record<Group, string> = {
    first: 'Ring these first',
    rest: 'Other ranked practices',
    all: 'Ranked practices',
    unranked: 'Not ranked',
    distance: 'Nearest first',
    under2s: 'Most under-2s seen',
    unknown: 'No under-2 figure of their own'
  };

  const shown = $derived(
    Array.from({ length: bands }, (_, band) => {
      const practices = found.slice(band * BAND, (band + 1) * BAND);
      return {
        groups: arrange(practices, sort, ringFirst && band === 0),
        from: practices[0].miles.toFixed(1),
        to: practices.at(-1)!.miles.toFixed(1)
      };
    })
  );

  const focus = (heading: HTMLElement) => heading.focus({ preventScroll: true });
</script>

<section class="results">
  <header>
    <h2 tabindex="-1" {@attach focus}>Dentists near {place}</h2>
    <p>
      {#if sort === 'under2s'}
        This shows how many under-2s each practice saw in the year to {day(dates.released)}. It
        doesn't show whether they have places now.
      {:else}
        Counts published for {monthName(dates.month)}. The order uses changes in adult patient
        counts. It doesn't show who's accepting new NHS patients.
      {/if}
      Distances are in a straight line, so your journey may be longer.
      <a href="/about#order">How this works</a>
    </p>
    <Stale month={dates.month} />
    <fieldset>
      <legend>Sort by</legend>
      {#each SORTS as { value, label } (value)}
        <label><input type="radio" name="sort" {value} bind:group={sort} />{label}</label>
      {/each}
    </fieldset>
  </header>

  {#each shown as { groups, from, to }, band (band)}
    <div class="band">
      {#if band}
        <h2 tabindex="-1" {@attach focus}>Practices {from} to {to} miles away</h2>
      {/if}
      {#each groups as { group, practices } (group)}
        <section class={group}>
          <h3>{HEADINGS[group]}</h3>
          <svelte:element this={group === 'first' ? 'ol' : 'ul'}>
            {#each practices as practice, index (practice)}
              <Result {practice} {sort} {...dates} place={group === 'first' ? index + 1 : 0} />
            {/each}
          </svelte:element>
        </section>
      {/each}
    </div>
  {/each}

  {#if bands * BAND < found.length}
    <button class="button quiet" onclick={() => bands++}>Show the next {BAND}</button>
  {/if}
  <Help />
</section>

<style>
  .results,
  .band {
    display: grid;
    gap: var(--space-6);
  }

  .results {
    padding-block: var(--space-6);

    @media (prefers-reduced-motion: no-preference) {
      animation: open 200ms ease-out;
    }
  }

  @keyframes open {
    from {
      opacity: 0;
      translate: 0 calc(var(--space-5) * -1);
    }
  }

  header {
    display: grid;
    gap: var(--space-4);

    p {
      max-width: 46rem;
    }
  }

  h2:focus {
    outline: none;
  }

  h3 {
    padding-bottom: var(--space-4);
    font-size: var(--step-2);
    font-weight: 800;
  }

  fieldset {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-2);
    margin: 0;
    padding: 0;
    border: 0;
  }

  legend {
    padding: 0;
    font-weight: 700;
    line-height: 3rem;

    @media (min-width: 36rem) {
      float: left;
      margin-right: var(--space-2);
    }
  }

  label {
    display: inline-flex;
    align-items: center;
    min-height: 3rem;
    padding: 0 var(--space-3);
    border: 2px solid var(--text);
    border-radius: 99rem;
    font-weight: 600;
    cursor: pointer;

    &:hover {
      background: var(--surface-sunk);
    }

    &:has(:checked) {
      background: var(--text);
      color: var(--surface);
    }

    &:has(:focus-visible) {
      outline: 3px solid var(--text);
      outline-offset: 3px;
    }

    input {
      position: absolute;
      opacity: 0;
    }
  }

  .first {
    --row-rule: var(--panel-rule);
    --label: var(--surface);

    margin-inline: calc(var(--gutter) * -1);
    padding: var(--space-5) var(--gutter) 0;
    background: var(--panel);

    h3 {
      font-size: var(--step-3);
    }
  }

  .button {
    justify-self: center;
  }

  @media (min-width: 73rem) {
    .first {
      border-radius: var(--radius-panel);
    }
  }
</style>
