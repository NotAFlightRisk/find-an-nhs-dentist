<script lang="ts">
  import { onMount } from 'svelte';
  import { addMonths, month as monthName } from '../format.ts';

  let { month }: { month: string } = $props();

  const LATE = 120 * 24 * 60 * 60 * 1000;
  let late = $state(false);

  onMount(() => (late = Date.now() - Date.parse(addMonths(month, 1)) > LATE));
</script>

{#if late}
  <p><strong>NHSBSA hasn't published a newer count than {monthName(month)}.</strong></p>
{/if}
