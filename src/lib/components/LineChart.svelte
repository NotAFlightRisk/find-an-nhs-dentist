<script lang="ts">
  import { addMonths, month, number } from '../format.ts';

  type Props = { what: string; since: string; values: (number | null)[] };
  let { what, since, values }: Props = $props();

  /** The next round number up, so the line has headroom and the axis reads nicely */
  function ceiling(value: number) {
    const size = 10 ** Math.floor(Math.log10(value));
    return [1, 1.5, 2, 3, 4, 5, 6, 8, 10].map((step) => step * size).find((step) => step >= value)!;
  }

  const seen = $derived(
    values.flatMap((value, index) => (value === null ? [] : [{ value, index }]))
  );
  const top = $derived(ceiling(Math.max(...seen.map(({ value }) => value), 4)));
  const x = (index: number) => (index / (values.length - 1)) * 100;
  const y = (value: number) => 100 - (value / top) * 100;
  const line = $derived(
    seen
      .map(({ value, index }, at) => {
        const move = seen[at - 1]?.index === index - 1 ? 'L' : 'M';
        return `${move}${x(index).toFixed(2)} ${y(value).toFixed(2)}`;
      })
      .join('')
  );
  const summary = $derived(
    [seen[0], seen.at(-1)!].map(({ value, index }) => ({
      when: month(addMonths(since, index)),
      count: number(value)
    }))
  );

  let pointed: { value: number; index: number } | null = $state(null);
  const marked = $derived(pointed ?? seen.at(-1)!);

  function point(event: PointerEvent) {
    const { left, width } = (event.currentTarget as HTMLElement).getBoundingClientRect();
    const index = ((event.clientX - left) / width) * (values.length - 1);
    pointed = seen.reduce((near, one) =>
      Math.abs(one.index - index) < Math.abs(near.index - index) ? one : near
    );
  }
</script>

<div
  class="chart"
  role="img"
  aria-label="{what}, from {summary[0].when} ({summary[0].count}) to {summary[1].when} ({summary[1]
    .count})"
>
  <div class="scale numbers">
    {#each [top, top / 2, 0] as tick (tick)}<span>{number(tick)}</span>{/each}
  </div>
  <div
    class="plot"
    role="presentation"
    onpointermove={point}
    onpointerdown={point}
    onpointerleave={() => (pointed = null)}
  >
    <svg viewBox="0 0 100 100" preserveAspectRatio="none">
      <path class="grid" d="M0 0H100M0 50H100" />
      <path class="base" d="M0 100H100" />
      <path class="line" d={line} />
    </svg>
    <span class="dot" style="left: {x(marked.index)}%; top: {y(marked.value)}%"></span>
    {#if pointed}
      <span
        class={['readout numbers', { left: pointed.index > values.length / 2 }]}
        style="left: {x(pointed.index)}%"
      >
        <b>{number(pointed.value)}</b>
        {month(addMonths(since, pointed.index))}
      </span>
    {/if}
  </div>
  <div class="ends">
    <span>{month(since)}</span>
    <span>{month(addMonths(since, values.length - 1))}</span>
  </div>
</div>

<style>
  .chart {
    display: grid;
    grid-template-columns: auto minmax(0, 1fr);
    gap: var(--space-2) var(--space-3);
    max-width: 34rem;
    padding-top: var(--space-4);
    font-size: var(--step--1);
    color: var(--text-muted);
  }

  .scale {
    display: grid;
    align-content: space-between;
    justify-items: end;
    margin-block: -0.7em;
  }

  .plot {
    position: relative;
    height: 10rem;
    touch-action: pan-y;
  }

  svg {
    display: block;
    width: 100%;
    height: 100%;
    overflow: visible;
    fill: none;

    path {
      vector-effect: non-scaling-stroke;
    }
  }

  .grid {
    stroke: var(--rule);
  }

  .base {
    stroke: var(--text-muted);
  }

  .line {
    stroke: var(--text);
    stroke-width: 2.5;
    stroke-linecap: round;
    stroke-linejoin: round;
  }

  .dot {
    position: absolute;
    width: 0.9rem;
    height: 0.9rem;
    background: var(--accent);
    border: 2.5px solid var(--text);
    border-radius: 50%;
    translate: -50% -50%;
  }

  .readout {
    position: absolute;
    bottom: calc(100% + 0.25rem);
    margin-left: -0.5rem;
    padding: 0 var(--space-2);
    background: var(--surface);
    white-space: nowrap;
    pointer-events: none;

    &.left {
      margin-left: 0.5rem;
      translate: -100%;
    }

    b {
      color: var(--text);
    }
  }

  .ends {
    display: flex;
    grid-column: 2;
    justify-content: space-between;
    gap: var(--space-4);
  }
</style>
