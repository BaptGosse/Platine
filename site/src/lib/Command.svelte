<script lang="ts">
	import check from 'bootstrap-icons/icons/check-lg.svg?raw';
	import clipboard from 'bootstrap-icons/icons/copy.svg?raw';
	import Icon from './Icon.svelte';
	import type { Copy } from './copy/index.ts';

	let { text, words }: { text: string; words: Copy['copy'] } = $props();

	let state = $state<'idle' | 'done' | 'failed'>('idle');
	let timer: ReturnType<typeof setTimeout> | undefined;

	async function copy() {
		clearTimeout(timer);
		try {
			await navigator.clipboard.writeText(text);
			state = 'done';
		} catch {
			state = 'failed';
		}
		timer = setTimeout(() => (state = 'idle'), 2000);
	}
</script>

<div class="command">
	<!-- svelte-ignore a11y_no_noninteractive_tabindex -->
	<pre tabindex="0"><code>{text}</code></pre>
	<span class="copy">
		<button type="button" aria-label={words.button} onclick={copy}><Icon svg={state === 'done' ? check : clipboard} /></button>
		<span class={['tip', state]} role="status">{state === 'idle' ? '' : words[state]}</span>
	</span>
</div>

<style>
	.command {
		position: relative;
		display: flex;
		align-items: flex-start;
		border-radius: 14px;
		background: var(--vinyl);
		color: #fff;
	}

	pre {
		flex: 1;
		min-width: 0;
		padding: 18px 8px 18px 20px;
		overflow-x: auto;
		line-height: 1.7;
		scrollbar-width: thin;
	}

	code {
		font-size: 0.9375rem;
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
