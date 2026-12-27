<script lang="ts">
  import { day, number } from '../format.ts';
  import type { Under2s } from '../types.ts';

  let { seen, date }: { seen: Under2s | null; date: string } = $props();
  const when = $derived(`in the year ending ${day(date)}`);
</script>

{#if !seen}
  No under-2 figure in the latest yearly release
{:else if seen.count && seen.hidden}
  At least {number(seen.count)} under-2s seen {when}
{:else if seen.hidden}
  A handful of under-2s seen {when}
{:else if seen.count}
  {number(seen.count)} under-2s seen {when}
{:else}
  No under-2s recorded {when}
{/if}
