<script lang="ts">
	import check from 'bootstrap-icons/icons/check-lg.svg?raw';
	import clipboard from 'bootstrap-icons/icons/copy.svg?raw';
	import Icon from './Icon.svelte';
	import type { Commands } from './commands.ts';
	import type { Copy } from './copy/index.ts';
	import { picked } from './tools.svelte.ts';

	let { text, words }: { text: Commands; words: Copy['copy'] } = $props();

	const id = $props.id();
	const tools = $derived(typeof text === 'string' ? [] : Object.keys(text));
	/** Commands with the same tools share the choice. */
	const group = $derived(tools.join());
	const tool = $derived(picked[group] ?? tools[0] ?? '');
	const command = $derived(typeof text === 'string' ? text : (text[tool] ?? ''));

	let state = $state<'idle' | 'done' | 'failed'>('idle');
	let timer: ReturnType<typeof setTimeout> | undefined;

	async function copy() {
		clearTimeout(timer);
		try {
			await navigator.clipboard.writeText(command);
			state = 'done';
		} catch {
			state = 'failed';
		}
		timer = setTimeout(() => (state = 'idle'), 2000);
	}
</script>

<div class="command">
	{#if tools.length}
		<fieldset>
			<legend class="visually-hidden">{words.tool}</legend>
			{#each tools as name (name)}
				<label><input type="radio" name={id} value={name} checked={name === tool} onchange={() => (picked[group] = name)} />{name}</label>
			{/each}
		</fieldset>
	{/if}
	<div class="line">
		<!-- svelte-ignore a11y_no_noninteractive_tabindex -->
		<pre tabindex="0"><code>{command}</code></pre>
		<span class="copy">
			<button type="button" aria-label={words.button} onclick={copy}><Icon svg={state === 'done' ? check : clipboard} /></button>
			<span class={['tip', state]} role="status">{state === 'idle' ? '' : words[state]}</span>
		</span>
	</div>
</div>

<style>
	.command {
		border-radius: 14px;
		background: var(--vinyl);
		color: #fff;
	}

	fieldset {
		display: flex;
		gap: 4px;
		min-width: 0;
		margin: 0;
		padding: 10px 10px 0;
		border: 0;
	}

	label {
		position: relative;
		padding: 5px 14px;
		border-radius: 999px;
		color: rgb(255 255 255 / 0.72);
		font-size: 0.9375rem;
		font-weight: 640;
		cursor: pointer;
	}

	label:hover {
		color: #fff;
	}

	label:has(:checked) {
		background: #fff;
		color: #141416;
	}

	label:has(:focus-visible) {
		outline: 3px solid var(--sticker);
		outline-offset: 2px;
	}

	input {
		position: absolute;
		inset: 0;
		margin: 0;
		opacity: 0;
		cursor: pointer;
	}

	.line {
		position: relative;
		display: flex;
		align-items: flex-start;
	}

	pre {
		flex: 1;
		min-width: 0;
		padding: 16px 8px 18px 20px;
		overflow-x: auto;
		line-height: 1.7;
		scrollbar-width: thin;
	}

	code {
		font-size: 0.875rem;
	}

	.copy {
		position: relative;
		padding: 10px;
	}

	button {
		display: grid;
		place-items: center;
		min-width: 40px;
		min-height: 40px;
		border: 0;
		border-radius: 10px;
		background: transparent;
		color: inherit;
		font-size: 1.0625rem;
		cursor: pointer;
	}

	button:hover {
		background: rgb(255 255 255 / 0.14);
	}

	.tip {
		position: absolute;
		right: 10px;
		bottom: calc(100% + 2px);
		padding: 5px 12px;
		border-radius: 999px;
		background: var(--sticker);
		color: var(--sticker-ink);
		font-size: 0.875rem;
		font-weight: 700;
		white-space: nowrap;
		transition: opacity 0.15s;
	}

	.tip.idle {
		opacity: 0;
	}
</style>
