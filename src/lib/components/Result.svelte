<script lang="ts">
  import { month as monthName, number, percent, unbroken } from '../format.ts';
  import { SHORT } from '../reasons.ts';
  import { RISING, type Found, type Sort } from '../search.ts';
  import Under2s from './Under2s.svelte';

  type Props = {
    practice: Found;
    sort: Sort;
    month: string;
    sixAgo: string;
    released: string;
    /** Its number in the "Ring these first" list, or 0 anywhere else */
    place: number;
  };
  let { practice, sort, month, sixAgo, released, place }: Props = $props();
  const { code, name, address, page, miles, adults, change, reason, count, under2s } =
    $derived(practice);
</script>

<li class={{ numbered: place }}>
  {#if place}<span class="place" aria-hidden="true">{place}</span>{/if}
  <div class="who">
    <h4>
      <a href="/practice/{code}">
        {unbroken(name)}<span class="visually-hidden">, patient counts</span>
      </a>
    </h4>
    <p>{address}</p>
    <p class="miles">
      {miles < 0.1 ? 'Less than 0.1 miles away' : `${miles.toFixed(1)} miles away`}
    </p>
  </div>
  <div class="figures">
    {#if sort === 'under2s' && reason === 'shared'}
      <p>{SHORT.shared}</p>
    {:else if sort === 'under2s'}
      <p><Under2s seen={under2s} date={released} /></p>
    {:else}
      {#if reason}
        <p class="lead">{SHORT[reason]}</p>
      {:else if change !== null && change >= RISING}
        <p>
          <b class="label">Adult patient count up {percent(change)}%</b>
          <span class="since">since {monthName(sixAgo)}</span>
        </p>
      {:else if change !== null}
        <p class="lead">
          Adult count
          {#if Math.abs(change) < 0.005}
            about the same
          {:else}
            {change > 0 ? 'up' : 'down'} {percent(change)}%
          {/if}
          since {monthName(sixAgo)}
        </p>
      {/if}
      {#if adults}
        <p>
          {number(adults)} adults seen in the 24 months ending {monthName(month)}{#if count}, across
            {count} locations{/if}
        </p>
      {/if}
    {/if}
  </div>
  <a class="button" href={page}>
    NHS page and phone number<span class="visually-hidden"> for {name}</span>
  </a>
</li>

<style>
  li {
    display: grid;
    gap: var(--space-3) var(--space-5);
    padding: var(--space-5) 0;
    border-top: 2px solid var(--row-rule, var(--rule));
  }

  .numbered {
    grid-template-columns: auto minmax(0, 1fr);
    column-gap: var(--space-4);

    .figures {
      grid-column: 2;
    }

    .button {
      grid-column: 1 / -1;
    }
  }

  .place {
    min-width: 0.7em;
    margin-block: var(--space-1);
    font-size: var(--step-2);
    font-weight: 800;
    line-height: 1.1;
  }

  .miles {
    font-size: var(--step--1);
    font-weight: 600;
  }

  h4 {
    margin-block: var(--space-1);
    font-size: var(--step-2);
    font-weight: 800;

    a {
      text-decoration-color: var(--accent);
      text-decoration-thickness: 3px;

      &:hover {
        text-decoration-color: currentColor;
      }
    }
  }

  .figures {
    display: grid;
    align-content: start;
    justify-items: start;
    gap: var(--space-2);
  }

  .label {
    display: inline-block;
    margin-right: var(--space-1);
    padding: var(--space-1) var(--space-3);
    background: var(--label, var(--panel));
    border-radius: 99rem;
    font-weight: 700;
  }

  .since {
    white-space: nowrap;
  }

  .lead {
    font-weight: 600;
  }

  @media (min-width: 56rem) {
    li {
      grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr) auto;
      align-items: start;
    }

    .numbered {
      grid-template-columns: auto minmax(0, 1.15fr) minmax(0, 1fr) auto;

      .figures,
      .button {
        grid-column: auto;
      }
    }

    .button {
      align-self: center;
      max-width: 13rem;
    }
  }
</style>
