<script lang="ts">
  import Cover from '#lib/components/Cover.svelte';
  import Help from '#lib/components/Help.svelte';
  import LineChart from '#lib/components/LineChart.svelte';
  import Meta from '#lib/components/Meta.svelte';
  import Stale from '#lib/components/Stale.svelte';
  import Under2s from '#lib/components/Under2s.svelte';
  import { addMonths, month, number, percent, unbroken } from '#lib/format.ts';
  import { FULL } from '#lib/reasons.ts';
  import { NHS_CONTACT } from '#lib/site.ts';

  let { data } = $props();
  const { practice, others, since } = $derived(data);
  const { name, town, reason, council, page, adults, children, adultsThen, change } =
    $derived(practice);
  const everywhere = $derived(`all ${others.length + 1} locations`);
  const now = $derived(month(data.month));
  const then = $derived(month(data.sixAgo));
  const rows = $derived(
    practice.adultsBy
      .map((count, index) => ({
        when: month(addMonths(since, index)),
        adults: count,
        children: practice.childrenBy[index]
      }))
      .reverse()
  );
  const lastAdults = $derived(rows.find((row) => row.adults !== null));
  const lastChildren = $derived(rows.find((row) => row.children !== null));
</script>

<Meta
  title="{name}, {town} | Find an NHS Dentist"
  description={adults === null
    ? `See past NHS patient counts for ${name} in ${town}.`
    : `See published NHS patient counts for ${name} in ${town}: ${number(adults)} adults seen in the 24 months ending ${now}.`}
  path="/practice/{practice.code}"
/>

<Cover>
  <h1>{unbroken(name)}</h1>
  <p class="address">{practice.address}, {practice.postcode}</p>
  {#if page}
    <a class="button" href="{page}{NHS_CONTACT}">Open NHS page for phone number</a>
  {:else}
    <p>There isn't an NHS page for this practice.</p>
  {/if}
  <p>
    These figures don't show whether the practice is accepting new NHS patients, so you'll need to
    ring them.
  </p>
</Cover>

<article>
  {#if reason && reason !== 'nopage'}
    <section class="why">
      <h2>Why this practice isn't ranked</h2>
      <p>{FULL[reason]({ count: others.length + 1, month: practice.lastSeen })}</p>
      {#if others.length}
        <p>Other locations with this combined count:</p>
        <ul>
          {#each others as other (other.code)}
            <li><a href="/practice/{other.code}">{other.name}</a>, {other.address}</li>
          {/each}
        </ul>
      {/if}
    </section>
  {/if}

  {#if lastAdults && reason !== 'hidden'}
    <div class="counts">
      <section>
        <h2>Adults</h2>
        {#if adults === null}
          <p class="figure">
            The last count was {number(lastAdults.adults!)} adults in the 24 months ending
            {lastAdults.when}.
          </p>
        {:else}
          <p class="figure">
            <strong>{number(adults)} adults</strong> seen in the 24 months ending {now}{#if others.length},
              across {everywhere}{/if}.
          </p>
        {/if}
        {#if change !== null && adults !== null && adultsThen !== null}
          <p>
            {#if percent(change) === '0'}
              The rolling adult count was about the same, {number(adultsThen)} in {then} and
              {number(adults)} in {now}.
            {:else}
              The rolling adult count {change > 0 ? 'rose' : 'fell'} from {number(adultsThen)} in
              {then} to {number(adults)} in {now}, {change > 0 ? 'an increase' : 'a decrease'} of
              {percent(change)}%.
            {/if}
          </p>
        {/if}
        <LineChart
          what="Adults seen in the previous 24 months"
          {since}
          values={practice.adultsBy}
        />
      </section>
      {#if children !== null || practice.childrenBy.some((count) => count)}
        <section>
          <h2>Children</h2>
          {#if children !== null}
            <p class="figure">
              <strong>{number(children)} children</strong> seen in the 12 months ending {now}{#if others.length},
                across {everywhere}{/if}.
            </p>
          {:else if lastChildren}
            <p class="figure">
              The last count was {number(lastChildren.children!)} children in the 12 months ending
              {lastChildren.when}.
            </p>
          {/if}
          <LineChart
            what="Children seen in the previous 12 months"
            {since}
            values={practice.childrenBy}
          />
        </section>
      {/if}
    </div>
    <Stale month={data.month} />
    <details>
      <summary>Show these figures as a table</summary>
      <table class="numbers">
        <thead>
          <tr>
            <th scope="col">Month</th><th scope="col">Adults</th><th scope="col">Children</th>
          </tr>
        </thead>
        <tbody>
          {#each rows as row (row.when)}
            <tr>
              <th scope="row">{row.when}</th>
              <td>{row.adults === null ? '' : number(row.adults)}</td>
              <td>{row.children === null ? '' : number(row.children)}</td>
            </tr>
          {/each}
        </tbody>
      </table>
    </details>

    <div class="counts">
      <section>
        <h2>Under-2s</h2>
        <p>
          <Under2s seen={practice.under2s} date={data.released} />{#if others.length}, across
            {everywhere}{/if}.
        </p>
      </section>
      {#if practice.work !== null}
        <section>
          <h2>Contracted NHS work</h2>
          <p>
            {number(practice.work)}% of this year's contracted NHS work was delivered between
            {month(data.april)} and {now}{#if others.length}, across {everywhere}{/if}.
          </p>
        </section>
      {/if}
    </div>
  {/if}

  <Help />

  <ul class="links">
    <li><a href="/#{practice.postcode.replace(' ', '')}">Search near this practice</a></li>
    {#if council}
      <li><a href="/council/{council.slug}">See practices in {council.name}</a></li>
    {/if}
  </ul>
</article>

<style>
  article {
    display: grid;
    gap: var(--space-6);
    padding-block: var(--space-6);
  }

  .address {
    font-size: var(--step-1);
  }

  section {
    display: grid;
    align-content: start;
    gap: var(--space-4);

    > p,
    > ul {
      max-width: var(--measure);
    }
  }

  h2 {
    font-size: var(--step-2);
  }

  .why {
    padding: var(--space-5);
    background: var(--surface-sunk);
    border-radius: var(--radius-panel);

    ul {
      display: grid;
      gap: var(--space-3);
    }
  }

  .counts section {
    display: flex;
    flex-direction: column;

    > :global(.chart) {
      margin-top: auto;
    }
  }

  .counts {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 24rem), 1fr));
    gap: var(--space-6);
  }

  .figure {
    font-size: var(--step-1);

    strong {
      display: block;
      font-size: var(--step-3);
      font-weight: 800;
      line-height: 1.1;
      letter-spacing: -0.02em;
    }
  }

  summary {
    width: fit-content;
    padding-block: var(--space-3);
    font-weight: 700;
    cursor: pointer;
  }

  table {
    border-collapse: collapse;
  }

  th,
  td {
    padding: var(--space-2) var(--space-5) var(--space-2) 0;
    border-bottom: 1px solid var(--rule);
    text-align: right;

    &:first-child {
      font-weight: 400;
      text-align: left;
    }
  }

  thead th {
    font-weight: 700;
  }

  .links {
    display: grid;
    gap: var(--space-2);

    a {
      display: inline-flex;
      align-items: center;
      min-height: 2.75rem;
      font-weight: 700;
    }
  }
</style>
