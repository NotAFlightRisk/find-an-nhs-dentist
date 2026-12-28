<script lang="ts">
  import Cover from '#lib/components/Cover.svelte';
  import Meta from '#lib/components/Meta.svelte';
  import { month } from '#lib/format.ts';
  import { COPYRIGHT, REPO } from '#lib/site.ts';

  let { data } = $props();

  const COLUMNS = {
    code: 'The practice code.',
    name: 'The practice name.',
    address: 'The practice address.',
    postcode: 'The practice postcode.',
    council: 'The council area at the practice postcode.',
    nhs_page: 'The NHS website page for the practice, if there is one.',
    month: 'The month of the NHSBSA monthly file.',
    adults: 'Adults seen in the 24 months ending that month.',
    adults_six_months_ago: 'Adults seen in the 24 months ending six months earlier.',
    change_percent:
      "The percentage change between those two adult counts, or blank if they can't be compared fairly.",
    children: 'Children seen in the 12 months ending that month.',
    under_2s: 'Under-2s seen in the latest yearly release, where known.',
    under_2s_at_least: 'Whether the under-2s figure is a minimum because one age was hidden.',
    contracted_uda:
      "The year's contracted UDA target. A UDA, or unit of dental activity, is how NHS dental work is counted and paid for.",
    delivered_uda: 'UDA delivered since April.',
    combined_with:
      "Codes of the other practices in the same combined count, if there are any. The figures repeat on each of their rows, so don't add them up twice.",
    not_ranked_because: "Why the practice wasn't ranked, if it wasn't."
  };
</script>

<Meta
  title="Download the NHS dentist data | Find an NHS Dentist"
  description="Download the practice-level NHS patient counts behind Find an NHS Dentist as a CSV."
  path="/data"
/>

<Cover>
  <h1>Download the data</h1>
  <p>
    This CSV has one row per practice and is updated when NHSBSA publishes a new monthly file, most
    recently {month(data.month)}.
  </p>
  <a class="button" href="/nhs-dentists.csv" download>
    Download CSV ({(data.bytes / 1e6).toFixed(1)} MB)
  </a>
</Cover>

<article class="prose">
  <section>
    <p>
      Each month's file goes on the <a href="{REPO}/releases">GitHub releases page</a>. You can
      reuse this data under the
      <a href="https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/">
        Open Government Licence
      </a>
      if you credit NHSBSA. {COPYRIGHT}.
    </p>
  </section>
  <section>
    <h2>Column descriptions</h2>
    <dl>
      {#each Object.entries(COLUMNS) as [column, description] (column)}
        <div>
          <dt><code>{column}</code></dt>
          <dd>{description}</dd>
        </div>
      {/each}
    </dl>
  </section>
</article>

<style>
  dl div {
    padding-block: var(--space-3);
    border-top: 2px solid var(--rule);
  }

  code {
    font: inherit;
    font-weight: 700;
  }
</style>
