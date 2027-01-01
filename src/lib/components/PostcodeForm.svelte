<script lang="ts">
  import { goto } from '$app/navigation';
  import { parsePostcode } from '../postcode.ts';
  import { loadPractices } from '../search.ts';

  let { value = $bindable(''), problem = '' }: { value?: string; problem?: string } = $props();
  let invalid = $state(false);
  let input: HTMLInputElement;

  const error = $derived(
    invalid ? 'Enter a postcode or its first half, such as LS6 3AB or LS6.' : problem
  );

  $effect(() => {
    if (problem) input.focus();
  });

  function submit(event: SubmitEvent) {
    event.preventDefault();
    const postcode = parsePostcode(value);
    invalid = !postcode;
    if (postcode) goto(`/#${postcode.join('')}`);
    else input.focus();
  }
</script>

<form onsubmit={submit} novalidate>
  <label for="postcode">Your postcode, or the first half</label>
  <div class="field">
    <input
      id="postcode"
      type="text"
      bind:this={input}
      bind:value
      onfocus={() => loadPractices().catch(() => {})}
      oninput={() => (invalid = false)}
      autocomplete="postal-code"
      autocapitalize="characters"
      spellcheck="false"
      enterkeyhint="search"
      maxlength="10"
      placeholder="LS6 3AB"
      aria-invalid={Boolean(error)}
      aria-describedby="postcode-hint postcode-error"
    />
    <button class="button">Find dentists</button>
  </div>
  <p id="postcode-error" class="error" aria-live="polite">{error}</p>
  <p id="postcode-hint" class="hint">Your full postcode stays in your browser.</p>
</form>

<style>
  form {
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: var(--space-2);
    width: min(36rem, 100%);
  }

  label {
    font-size: var(--step-1);
    font-weight: 700;
  }

  .field {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-2);
  }

  input {
    flex: 1 1 9rem;
    min-width: 0;
    height: 4rem;
    padding: 0 var(--space-4);
    background: var(--surface);
    border: 2px solid var(--text);
    border-radius: var(--radius);
    font-size: var(--step-2);
    font-weight: 700;

    &::placeholder {
      color: var(--text-muted);
      font-weight: 400;
      opacity: 1;
    }
  }

  .button {
    flex: 1 0 auto;
    min-height: 4rem;
    font-size: var(--step-1);
  }

  .error {
    font-weight: 700;

    &:empty {
      display: none;
    }
  }

  .hint {
    font-size: var(--step--1);
  }
</style>
