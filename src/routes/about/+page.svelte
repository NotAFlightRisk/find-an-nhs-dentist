<script lang="ts">
  import Cover from '#lib/components/Cover.svelte';
  import Meta from '#lib/components/Meta.svelte';
  import { month, number } from '#lib/format.ts';
  import { EMAIL, REPO } from '#lib/site.ts';

  let { data } = $props();

  const counted = Boolean(import.meta.env.PUBLIC_PLAUSIBLE_SCRIPT);
  const caught = Boolean(import.meta.env.PUBLIC_SENTRY_DSN);
  const NHSBSA = 'https://opendata.nhsbsa.net/dataset';
</script>

<Meta
  title="About Find an NHS Dentist"
  description="How Find an NHS Dentist uses NHSBSA patient counts, how its order works, and what it can and can't tell you."
  path="/about"
/>

<Cover>
  <h1>About the data</h1>
  <p>
    Find an NHS Dentist turns published NHSBSA data into practice pages and postcode searches. It
    isn't an official NHS service.
  </p>
</Cover>

<article class="prose">
  <section id="counts">
    <h2>What these counts are</h2>
    <p>
      The monthly figures come from NHSBSA's general dental activity file. The adult figure counts
      adults seen at least once in the 24 months ending on the date shown. The child figure counts
      children seen in the 12 months ending on that date.
    </p>
    <p>
      NHSBSA usually publishes each month's file about 11 weeks after the month ends, so the figures
      are already close to three months old when they appear here.
    </p>
  </section>

  <section id="limits">
    <h2>What these counts can't tell you</h2>
    <p>
      A rising, flat or falling count doesn't show whether a practice is accepting new NHS patients.
      A flat or falling count doesn't mean a practice is full.
    </p>
    <p>
      Each practice sets its own availability on the NHS website, and nothing here checks it. Use
      the NHS page linked on each practice for its phone number.
    </p>
  </section>

  <section id="order">
    <h2>How the order works</h2>
    <p>
      We take the 15 nearest practices with an NHS page, and put them in order of how much their
      adult count changed over six months, as a percentage. If two are level, the nearer one goes
      first. Practices without a general dental contract in NHSBSA's file, such as orthodontists,
      aren't included.
    </p>
    <p>
      Up to three practices go under "Ring these first", and only if their count rose by 5% or more.
      If none of the 15 did, that heading isn't there.
    </p>
    <p>
      Distances are in a straight line, and that's how we pick the nearest 15 too. So a search on
      the Isle of Wight can include practices across the water on the mainland.
    </p>
    <p>
      The count is every adult on the practice's own contracts. We check that against everything
      NHSBSA lists at its postcode, and if the postcode comes out lower, we don't rank the practice.
    </p>
  </section>

  <section id="unranked">
    <h2>Why some practices aren't ranked</h2>
    <p>
      We don't rank a practice if it had fewer than 400 adults, if NHSBSA gives it one count with
      other practices, or if a large contract started or stopped appearing in the file. The same
      goes if its contract moved in the last six months, if most of its treatment was urgent, or if
      it's run by an NHS trust or community service, since those often need a referral.
    </p>
    <p>
      They still appear underneath with the reason. It doesn't say anything about whether they're
      accepting patients.
    </p>
  </section>

  <section id="under-2s">
    <h2>The under-2s order</h2>
    <p>
      This puts the same nearby practices in order of how many under-2s they saw in the latest
      yearly release. NHSBSA hides small counts to protect privacy, so some figures say "at least"
      and some say "a handful".
    </p>
  </section>

  <section id="test">
    <h2>What the backtest found</h2>
    <p>
      We ran {number(data.searches)} searches on old figures, spread over every month from
      {month(data.first)} to {month(data.last)}. For each one, we picked up to three practices whose
      adult count was up by 5% or more. Of those, {data.top}% had a count that grew by 3% or more in
      the six months after those figures came out. Of the three nearest, {data.nearest}% did.
    </p>
    <p>This tests later patient count growth, not whether a practice accepted callers.</p>
    {#if !data.ringFirst}
      <p>
        Those aren't beating the nearest three by enough at the moment, so we've taken the "Ring
        these first" heading off.
      </p>
    {/if}
  </section>

  <section id="ring-rounds">
    <h2>Published ring-rounds</h2>
    <p>
      We checked three published ring-rounds that name their practices: Sandwell in February 2022,
      Barnsley in September 2023 and Norfolk in February 2024. Too few growing practices were rung
      to prove anything either way. In Norfolk, none of the practices was taking new NHS patients.
    </p>
  </section>

  <section id="wrong">
    <h2>If a figure looks wrong</h2>
    <p>
      Email <a href="mailto:{EMAIL}">{EMAIL}</a> or
      <a href="{REPO}/issues">open an issue on GitHub</a>, and we'll check it against NHSBSA's file.
      If it matches the file, NHSBSA would need to correct it.
    </p>
  </section>

  <section id="privacy">
    <h2>Privacy</h2>
    <p>
      The postcode search runs in your browser. It fetches one small file named after the first half
      of your postcode, so our host can see that much, like any request. The second half never
      leaves your browser. The full postcode goes after a # in the address bar, so a link you share
      includes it. There are no accounts or cookies.
    </p>
    {#if counted}
      <p>
        Visitor counts use our own Plausible analytics, with no cookies. Any part of a postcode is
        stripped out before anything is sent.
      </p>
    {/if}
    {#if caught}
      <p>
        If a page breaks, an error report may be sent to our own server, with any part of a postcode
        stripped out.
      </p>
    {/if}
  </section>

  <section id="sources">
    <h2>Sources</h2>
    <ul>
      <li>
        <a href="{NHSBSA}/english-contractor-monthly-general-dental-activity">
          NHSBSA's monthly contractor activity
        </a>, for rolling adult and child counts and contracted NHS work.
      </li>
      <li>
        <a href="{NHSBSA}/dental-official-statistics">NHSBSA's official dental statistics</a>, for
        the yearly under-2 figures and checks.
      </li>
      <li>
        <a href="https://www.odsdatasearchandexport.nhs.uk/">
          The NHS directory of dental practices
        </a>, for practice names and addresses.
      </li>
      <li>
        <a href="https://www.nhs.uk/service-search/find-a-dentist">The NHS website</a>, for links to
        practice pages and phone numbers.
      </li>
      <li>
        <a href="https://www.ordnancesurvey.co.uk/products/code-point-open">OS Code-Point Open</a>,
        for postcode locations and council areas.
      </li>
    </ul>
    <p>
      AI helped analyse the data and write this site. NHSBSA hasn't reviewed or approved the
      analysis.
    </p>
  </section>
</article>

<style>
  ul {
    display: grid;
    gap: var(--space-3);
  }
</style>
