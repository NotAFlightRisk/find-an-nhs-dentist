<svg viewBox="0 0 760 170" aria-hidden="true">
  <path
    class="handle"
    d="M30 96h236c40 0 60 10 100 10h394v34H366c-40 0-60-10-100-10H30a17 17 0 0 1 0-34Z"
  />
  <path class="bristles" d="M40 50h192v48H40z" />
  <path class="gaps" d="M64 50v48M88 50v48M112 50v48M136 50v48M160 50v48M184 50v48M208 50v48" />
  <path class="paste" d="M50 38c14-20 30-20 44 0s30 20 44 0 30-20 44 0 28 18 42 2" />
  <path class="stripe" d="M50 34c14-20 30-20 44 0s30 20 44 0 30-20 44 0 28 18 42 2" />
</svg>

<style>
  svg {
    display: block;
    width: 100%;
    fill: none;
  }

  .handle {
    fill: var(--text);
  }

  .bristles {
    fill: var(--surface);
  }

  .gaps {
    stroke: var(--rule);
    stroke-width: 3;
  }

  .paste,
  .stripe {
    stroke: var(--accent);
    stroke-width: 34;
    stroke-linecap: round;
  }

  .stripe {
    stroke: var(--surface);
    stroke-width: 9;
  }
</style>
