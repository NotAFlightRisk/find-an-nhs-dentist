<script lang="ts">
  import Cover from '#lib/components/Cover.svelte';
  import Meta from '#lib/components/Meta.svelte';
  import Stale from '#lib/components/Stale.svelte';
  import { summary } from '#lib/council.ts';
  import { month, number, percent } from '#lib/format.ts';

  let { data } = $props();
  const { name, slug, latest, rows } = $derived(data);
  const path = $derived(`/council/${slug}`);
</script>

<Meta
  title="NHS dentists in {name} | Find an NHS Dentist"
  description="See changes in published NHS patient counts at dental practices in {name}."
  {path}
/>
<svelte:head>
  <link
    rel="alternate"
    type="application/rss+xml"
    title="NHS dentist changes in {name}"
    href="{path}/feed.xml"
  />
</svelte:head>

<Cover>
  <h1>NHS dentists in {name}</h1>
  <p class="summary">
    {#if latest.rose || latest.fell}
      Between {month(data.sixAgo)} and {month(data.month)}, {summary(latest)} The patients may live in
      another area.
    {:else}
      None of the practices has a change figure for these six months.
    {/if}
  </p>
  <a class="button quiet" href="{path}/feed.xml">Subscribe to this council's RSS feed</a>
</Cover>

{#snippet list(title: string, items: typeof rows, none: string)}
  <section>
    <h2>{title}</h2>
    {#if items.length}
      <ol>
        {#each items as { code, name, address, postcode, moved, change } (code)}
          <li>
            <div>
              <a href="/practice/{code}">{name}</a>
              <small>{address}, {postcode}</small>
            </div>
            <span class="numbers">
              <strong>{number(Math.abs(moved))} adults</strong>
              {moved > 0 ? 'up' : 'down'}
              {percent(change!)}%
            </span>
          </li>
        {/each}
      </ol>
    {:else}
      <p>{none}</p>
    {/if}
  </section>
{/snippet}

<article>
  <Stale month={data.month} />
  {#if latest.rose || latest.fell}
    <div class="changes">
      {@render list('Largest increases', data.up, 'No increases to show.')}
      {@render list('Largest decreases', data.down, 'No decreases to show.')}
    </div>
  {/if}

  {#if rows.length}
    <section>
      <h2>Every practice in the monthly file</h2>
      <table class="numbers">
        <thead>
          <tr>
            <th scope="col">Practice</th>
            <th scope="col">Adults seen</th>
            <th scope="col">Change</th>
          </tr>
        </thead>
        <tbody>
          {#each rows as { code, name, address, postcode, adults, change, locations } (code)}
            <tr>
              <th scope="row">
                <a href="/practice/{code}">{name}</a>
                <small>{address}, {postcode}</small>
              </th>
              <td>{number(adults!)}</td>
              <td>
                {#if locations > 1}
                  Covers {locations} locations
                {:else if change === null}
                  No figure
                {:else if percent(change) === '0'}
                  About the same
                {:else}
                  {change < 0 ? 'Down' : 'Up'}&nbsp;{percent(change)}%
                {/if}
              </td>
            </tr>
          {/each}
        </tbody>
      </table>
    </section>
  {/if}

  {#if latest.left}
    <p class="left">
      {#if latest.left === 1}
        One practice was in the file six months ago but not in the latest one. It isn't included in
        these totals. This doesn't mean it's closed.
      {:else}
        {latest.left} practices were in the file six months ago but not in the latest one. They aren't
        included in these totals. This doesn't mean they've closed.
      {/if}
    </p>
  {/if}
</article>

<style>
  article,
  section {
    display: grid;
    align-content: start;
    gap: var(--space-4);
  }

  article {
    gap: var(--space-7);
    padding-block: var(--space-6);
  }

  .summary {
    font-size: var(--step-1);
  }

  .changes {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 24rem), 1fr));
    gap: var(--space-6) var(--space-7);
  }

  li {
    display: flex;
    justify-content: space-between;
    gap: var(--space-4);
    padding-block: var(--space-3);
    border-top: 2px solid var(--rule);

    div {
      flex: 1;
    }

    a {
      font-weight: 700;
    }

    span {
      flex: none;
      text-align: right;
    }

    strong {
      display: block;
    }
  }

  table {
    width: 100%;
    border-collapse: collapse;
  }

  th,
  td {
    padding: var(--space-3) 0 var(--space-3) var(--space-4);
    border-bottom: 2px solid var(--rule);
    text-align: right;
    vertical-align: baseline;

    &:first-child {
      padding-left: 0;
      font-weight: 400;
      text-align: left;
    }
  }

  li a,
  tbody a {
    display: block;
    margin-top: calc(var(--space-3) * -1);
    padding-top: var(--space-3);
  }

  small {
    display: block;
    font-size: var(--step--1);
    color: var(--text-muted);
  }

  thead th {
    border-color: var(--rule-strong);

    &:first-child {
      font-weight: 700;
    }
  }

  .left {
    max-width: var(--measure);
  }
</style>
