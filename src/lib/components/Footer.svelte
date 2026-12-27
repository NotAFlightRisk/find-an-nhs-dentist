<script lang="ts">
  import { EMAIL, REPO } from '../site.ts';

  const OGL = 'https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/';
  const year = new Date().getFullYear();
</script>

<footer>
  <div class="inner">
    <p class="official">This isn't an NHS site and isn't endorsed by the NHS or NHSBSA.</p>
    <ul>
      <li><a href="/councils">Councils</a></li>
      <li><a href="/about">About</a></li>
      <li><a href="/checks">Checks</a></li>
      <li><a href="/data">Data</a></li>
      <li><a href="mailto:{EMAIL}">Report a wrong figure</a></li>
      <li><a href={REPO}>View the source code</a></li>
    </ul>
    <p class="credit">
      NHSBSA Copyright 2023-2026. These figures are NHSBSA's under the
      <a href={OGL}>Open Government Licence v3.0</a>. Contains OS data © Crown copyright and
      database right {year}. Contains Royal Mail data © Royal Mail copyright and database right {year}.
      Contains National Statistics data © Crown copyright and database right {year}.
    </p>
  </div>
</footer>

<style>
  footer {
    margin-top: var(--space-7);
    background: var(--surface-sunk);
  }

  .inner {
    display: grid;
    gap: var(--space-5);
    max-width: var(--page);
    margin: 0 auto;
    padding: var(--space-6) var(--gutter);
  }

  .official {
    font-size: var(--step-1);
    font-weight: 700;
  }

  ul {
    display: flex;
    flex-wrap: wrap;
    gap: 0 var(--space-5);
  }

  li a {
    display: inline-flex;
    align-items: center;
    min-height: 2.75rem;
  }

  .credit {
    max-width: 52rem;
    font-size: var(--step--1);
  }
</style>
