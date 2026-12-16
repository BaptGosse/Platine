<script lang="ts">
	import type { Snippet } from 'svelte';
	import Icon from './Icon.svelte';

	let {
		label,
		icon,
		value,
		compact = false,
		children
	}: { label: string; icon: string; value: string; compact?: boolean; children: Snippet } = $props();

	let menu = $state<HTMLDetailsElement>();

	const close = () => menu?.removeAttribute('open');
	function leave(event: Event) {
		if (menu?.open && !menu.contains(event.target as Node)) close();
	}
	function escape(event: KeyboardEvent) {
		if (event.key !== 'Escape' || !menu?.open) return;
		close();
		menu.querySelector('summary')?.focus();
	}
	/** Choosing closes the menu. */
	function pick(event: MouseEvent) {
		if ((event.target as Element).closest('a, button')) close();
	}
</script>

<svelte:document onpointerdown={leave} onfocusin={leave} onkeydown={escape} />

<details bind:this={menu}>
	<summary class={{ short: compact }} aria-label={`${label}: ${value}`} title={compact ? label : undefined}>
		<Icon svg={icon} />{#if !compact}<span>{value}</span>{/if}
	</summary>
	<!-- svelte-ignore a11y_no_noninteractive_element_interactions, a11y_click_events_have_key_events -->
	<ul onclick={pick}>{@render children()}</ul>
</details>

<style>
	details {
		position: relative;
	}

	summary {
		display: flex;
		align-items: center;
		gap: 8px;
		height: 40px;
		padding-inline: 14px;
		border-radius: 999px;
		box-shadow: inset 0 0 0 1.5px var(--ink-faint);
		font-size: 0.9375rem;
		font-weight: 640;
		line-height: 1;
		white-space: nowrap;
		cursor: pointer;
		list-style: none;
	}

	summary::-webkit-details-marker {
		display: none;
	}

	summary:hover,
	[open] summary {
		box-shadow: inset 0 0 0 1.5px var(--ink);
	}

	/* The smallest phones only keep the icon. */
	@media (max-width: 420px) {
		summary {
			width: 40px;
			padding: 0;
			justify-content: center;
		}

		summary span:last-child {
			display: none;
		}
	}

	ul {
		position: absolute;
		top: calc(100% + 8px);
		right: 0;
		z-index: 4;
		min-width: 11rem;
		padding: 8px;
		border-radius: 16px;
		background: var(--vinyl);
		color: #fff;
		box-shadow: 0 20px 50px rgb(20 0 2 / 0.45);
	}

	ul :global(:is(a, button)) {
		display: flex;
		align-items: center;
		gap: 10px;
		width: 100%;
		padding: 8px 14px;
		border-radius: 10px;
		border: 0;
		background: none;
		color: inherit;
		font: inherit;
		font-weight: 560;
		text-align: left;
		text-decoration: none;
		cursor: pointer;
	}

	ul :global(:is(a, button):hover) {
		background: rgb(255 255 255 / 0.14);
	}

	ul :global(:is([aria-current], [aria-pressed='true'])) {
		background: var(--sticker);
		color: var(--sticker-ink);
		font-weight: 740;
	}
	.short {
		width: 40px;
		padding: 0;
		justify-content: center;
	}
</style>
