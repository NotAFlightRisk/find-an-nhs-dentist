<script lang="ts">
  import Cover from '#lib/components/Cover.svelte';
  import Meta from '#lib/components/Meta.svelte';
  import { day, month, number } from '#lib/format.ts';

  let { data } = $props();
  const { parts, total, official, reissues } = $derived(data);
  const now = $derived(month(data.month));
  const then = $derived(month(official.month));
  const ours = $derived(parts.practices + parts.combined + parts.unplaced);
</script>

<Meta
  title="Checks | Find an NHS Dentist"
  description="See how Find an NHS Dentist checks its published NHS patient counts against NHSBSA's own totals."
  path="/checks"
/>

<Cover>
  <h1>Checks</h1>
  <p>These compare our figures with the NHSBSA files they come from.</p>
</Cover>

<article class="prose">
  <section>
    <h2>Does the latest file add up?</h2>
    <p>
      Every adult in NHSBSA's file for {now} is either at a practice, in a combined count, or couldn't
      be placed.
    </p>
    <table class="numbers">
      <tbody>
        <tr><th scope="row">At practices</th><td>{number(parts.practices)}</td></tr>
        <tr><th scope="row">In combined counts</th><td>{number(parts.combined)}</td></tr>
        <tr><th scope="row">Couldn't be placed</th><td>{number(parts.unplaced)}</td></tr>
      </tbody>
      <tfoot>
        <tr><th scope="row">Our total</th><td>{number(ours)}</td></tr>
        <tr><th scope="row">NHSBSA's total</th><td>{number(total)}</td></tr>
      </tfoot>
    </table>
  </section>

  <section>
    <h2>Against the official statistics</h2>
    <p>
      NHSBSA also publishes official statistics once a year. For {then}, the monthly file is about
      {Math.round(official.lower)}% lower than those, because it leaves out contracts with no
      general dentistry money.
    </p>
    <p>
      {official.within}% of contracts with 100 or more adults are within 5% of the official figure
      for
      {then}. Our totals are within 0.5% of NHSBSA's own figures in {official.councils}% of
      councils.
    </p>
    <table class="numbers">
      <caption>Every contract in the official statistics for {then}, added up</caption>
      <thead>
        <tr><td></td><th scope="col">Our total</th><th scope="col">NHSBSA's total</th></tr>
      </thead>
      <tbody>
        {#each [{ who: 'Adults', totals: official.adults }, { who: 'Children', totals: official.children }] as { who, totals } (who)}
          <tr>
            <th scope="row">{who}</th>
            <td>{number(totals[0])}</td>
            <td>{number(totals[1])}</td>
          </tr>
        {/each}
      </tbody>
    </table>
  </section>

  <section>
    <h2>Reissued files</h2>
    {#each reissues as { month: reissued, noticed, moved } (reissued + noticed)}
      <p>
        NHSBSA published a new version of {month(reissued)}, which moved {number(Number(moved))} adults.
        We noticed it on {day(noticed)}.
      </p>
    {:else}
      <p>We haven't seen NHSBSA replace a month's file since this site started.</p>
    {/each}
  </section>
</article>

<style>
  table {
    width: 100%;
    border-collapse: collapse;
  }

  caption {
    padding-bottom: var(--space-2);
    text-align: left;
  }

  th,
  td {
    padding: var(--space-3) 0 var(--space-3) var(--space-4);
    border-bottom: 2px solid var(--rule);
    text-align: right;

    &:first-child {
      padding-left: 0;
      text-align: left;
    }
  }

  tbody th {
    font-weight: 400;
  }

  tfoot td {
    font-weight: 700;
  }

  tfoot tr:first-child :is(th, td) {
    border-top: 3px solid var(--rule-strong);
  }
</style>
